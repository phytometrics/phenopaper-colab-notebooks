#!/usr/bin/env python3
"""Prepare checked Colab publication PRs locally on DGX or via the Mac."""
from __future__ import annotations

import argparse
from contextlib import closing
import fcntl
import json
from pathlib import Path
import re
import shlex
import sqlite3
import subprocess
import sys
import os
import time
from tempfile import TemporaryDirectory
from uuid import uuid4

import quality_review as quality
import review_records as records


REPO = "phytometrics/phenopaper-colab-notebooks"
BRANCH_PREFIX = "codex/colab-review-export-"
BRANCH = re.compile(re.escape(BRANCH_PREFIX) + r"[a-f0-9]{16}\Z")
RELEASE_PREFIX = "codex/colab-release-export-"
RELEASE_BRANCH = re.compile(re.escape(RELEASE_PREFIX) + r"[a-f0-9]{16}\Z")
RECORD = re.compile(r"reviews/records/(p-[a-f0-9]{32})/[a-f0-9]{64}-[a-f0-9]{64}\.json\Z")
GENERATED = re.compile(r"(?:README\.md|publication\.json|reviews/index\.md|catalog/(?:README|page-[0-9]+)\.md)\Z")
FETCH_MAIN = ("fetch", "--no-tags", "origin", "refs/heads/main:refs/remotes/origin/main")


def run(*argv, cwd=quality.REPO, timeout=90):
    return subprocess.check_output(argv, cwd=cwd, timeout=timeout, text=True).strip()


def git(*argv, cwd=quality.REPO, timeout=90):
    return run("git", *argv, cwd=cwd, timeout=timeout)


def require_origin():
    if git("remote", "get-url", "origin") != quality.ORIGIN:
        raise ValueError("Unexpected public notebook repository origin")


def change_paths(diff):
    paths = []
    for row in diff.splitlines():
        operation, _, path = row.partition("\t")
        if operation == "A" and RECORD.fullmatch(path):
            paths.append(path)
        elif operation not in {"A", "M"} or not GENERATED.fullmatch(path):
            raise ValueError("Unexpected file in first-review export")
    return paths


def stage(base, branch, state, limit):
    require_origin()
    git("-c", "credential.helper=", *FETCH_MAIN, timeout=120)
    if git("rev-parse", "origin/main") != base:
        raise ValueError("GitHub main moved. Retry from the new publication tip.")
    with TemporaryDirectory(prefix="colab-review-export-") as scratch:
        worktree = Path(scratch)/"checkout"
        git("worktree", "add", "-b", branch, str(worktree), base, timeout=360)
        committed = False
        try:
            result = json.loads(run(sys.executable, "tools/quality_review.py", "stage-reviews",
                                    "--queue-state", str(state), "--limit", str(limit), cwd=worktree, timeout=360))
            count = result["staged_reviews"]
            if count:
                run(sys.executable, "tools/publication.py", "render", "--metadata-only", "--check", cwd=worktree, timeout=180)
                git("add", "--", "reviews/", "publication.json", "README.md", "catalog/", cwd=worktree)
                paths = change_paths(git("diff", "--cached", "--name-status", "--no-renames", cwd=worktree))
                if len(paths) != count:
                    raise ValueError("Review export count and staged files differ")
                git("diff", "--cached", "--check", cwd=worktree)
                git("commit", "-qm", "Publish checked Colab first-review records", cwd=worktree)
                result["commit"] = git("rev-parse", "HEAD", cwd=worktree)
                committed = True
            return result
        finally:
            if not committed:
                git("reset", "--hard", base, cwd=worktree)
                git("clean", "-fd", "--", "reviews/", cwd=worktree)
            git("worktree", "remove", str(worktree))
            if not committed:
                git("update-ref", "-d", "refs/heads/" + branch, base)


def verify(base, commit, count):
    if git("rev-list", "--parents", "-n", "1", commit) != f"{commit} {base}":
        raise ValueError("Expected one export commit at the pinned GitHub base")
    paths = change_paths(git("diff", "--name-status", "--no-renames", base, commit))
    if len(paths) != count:
        raise ValueError("Unexpected number of public review records")
    git("diff", "--check", base, commit)
    before, after = (json.loads(quality.blob(rev, "publication.json")) for rev in (base, commit))
    by_id = {entry["public_id"]: entry for entry in after["notebooks"]}
    added = {}
    with TemporaryDirectory(prefix="colab-review-inspect-") as scratch:
        for path in paths:
            target = Path(scratch)/"review.json"
            target.write_bytes(quality.blob(commit, path))
            review = quality.checked_public_review(target, base)
            pid = review["public_id"]
            if pid in added or records.record_path(quality.REPO, review).relative_to(quality.REPO).as_posix() != path:
                raise ValueError("Invalid public review path or duplicate paper")
            added[pid] = {"status": review["result"]["decision"], "record_path": path,
                          "notebook_sha256": review["notebook_sha256"], "preview_sha256": review["preview_sha256"]}
    if before.keys() != after.keys() or before["schema_version"] != after["schema_version"]:
        raise ValueError("Unexpected publication schema change")
    for entry in before["notebooks"]:
        pid = entry["public_id"]
        if pid in added:
            if entry.get("review") is not None or entry.get("notebook_version") != 1:
                raise ValueError("Export cannot overwrite an existing public review")
            entry["review"] = added[pid]
        if by_id.get(pid) != entry:
            raise ValueError("First-review export changed other publication metadata")
    if before != after:
        raise ValueError("First-review export changed notebook membership or order")


def stage_release(base, branch, state):
    from quality_worker import candidate_path
    from revision_release import checked_bundle, checked_clearance, load
    from colab_validation import RuntimeProblem

    require_origin()
    git("-c", "credential.helper=", *FETCH_MAIN, timeout=120)
    if git("rev-parse", "origin/main") != base:
        raise ValueError("GitHub main moved. Retry from the new publication tip.")
    state = state.resolve(strict=True)
    with closing(sqlite3.connect((state/"queue.sqlite3").as_uri()+"?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        ready = db.execute("SELECT * FROM versions WHERE active=1 AND revision='release_ready' ORDER BY pid").fetchall()
    result = {"public_id": None, "awaiting_clearance": [], "clearance_attention": [],
              "source_changed": [], "release_attention": []}
    dossier_errors = (OSError, ValueError, RuntimeProblem, KeyError, AttributeError, TypeError, subprocess.SubprocessError)
    policy = state/"allow-repository-screen"
    screening = (policy.is_file() and not policy.is_symlink() and policy.stat().st_uid==os.getuid()
                 and not policy.stat().st_mode & 0o077 and policy.read_bytes()==b"pinned-repository-examples-v1\n")
    for row in ready:
        pid = row["pid"]
        folder = candidate_path(state,row).parent/"release"
        if not (folder/"release.json").is_file():
            result["release_attention"].append(pid)
            continue
        if not ((folder/"clearance.json").is_file() or (folder.parent/"validated-assets-clearance.json").is_file()):
            if screening and not (folder.parent/"repository-screen.json").exists():
                import reuse_screen
                try:
                    reuse_screen.screen(folder)
                    screening=False
                except dossier_errors as exc:
                    print("Repository screen held",pid,type(exc).__name__,str(exc)[:100] if isinstance(exc,ValueError) else "",file=sys.stderr)
            if not (folder/"clearance.json").is_file():
                result["awaiting_clearance"].append(pid)
                continue
        try:
            checked_clearance(folder)
            dossier = load(folder/"release.json")
            parent = load(folder/"before.json")
            notebook_sha = parent["notebook_sha256"]
            preview_sha = parent["preview_sha256"]
            if dossier["public_id"] != pid:
                raise ValueError("Release dossier belongs to a different paper")
        except dossier_errors:
            result["clearance_attention"].append(pid)
            continue
        try:
            _, old, preview = quality.source(base,pid,published=False)
        except dossier_errors:
            result["release_attention"].append(pid)
            continue
        if notebook_sha != records.digest(old) or preview_sha != (records.digest(preview) if preview is not None else None):
            result["source_changed"].append(pid)
            continue
        try:
            checked_bundle(folder)
        except dossier_errors:
            result["release_attention"].append(pid)
            continue
        with TemporaryDirectory(prefix="colab-release-export-") as scratch:
            worktree = Path(scratch)/"checkout"
            run_dir = Path(scratch)/"run"
            run_dir.mkdir(mode=0o700)
            git("worktree", "add", "-b", branch, str(worktree), base, timeout=360)
            committed = False
            try:
                run(sys.executable, "tools/revision_release.py", "--bundle", str(folder),
                    "--run-dir", str(run_dir), "--use-clearance", cwd=worktree, timeout=360)
                run(sys.executable, "tools/publication.py", "render", "--metadata-only", "--check", cwd=worktree, timeout=180)
                commit = git("rev-parse", "HEAD", cwd=worktree)
                verify_release(base,commit,pid)
            except (ValueError, subprocess.CalledProcessError):
                result["release_attention"].append(pid)
            else:
                committed = True
                return {**result, "public_id": pid, "commit": commit}
            finally:
                if not committed:
                    git("reset", "--hard", base, cwd=worktree)
                    git("clean", "-fd", cwd=worktree)
                git("worktree", "remove", str(worktree))
                if not committed:
                    git("update-ref", "-d", "refs/heads/"+branch, base)
    return result


def verify_release(base, commit, pid):
    if not records.ID.fullmatch(pid) or git("rev-list", "--parents", "-n", "1", commit) != f"{commit} {base}":
        raise ValueError("Expected one reviewed release commit at the pinned GitHub base")
    archive = f"archive/{pid}/"
    restored = {archive+name for name in ("initial.ipynb", "initial-preview.png", "original.json")}
    files = {f"notebooks/{pid}.ipynb", f"assets/previews/{pid}.png", archive+"README.md",
             "archive/README.md", "assets/notebook-montage.png", "assets/notebook-summary.svg"}
    paths = {}
    for line in git("diff", "--name-status", "--no-renames",base,commit).splitlines():
        status, _, path = line.partition("\t")
        if status not in {"A","M"} or (path not in files and path not in restored and not GENERATED.fullmatch(path)
                and not (status == "A" and RECORD.fullmatch(path) and path.startswith(f"reviews/records/{pid}/"))):
            raise ValueError("Unexpected file in reviewed release export")
        if path in restored and status != "A":
            raise ValueError("A reviewed release cannot edit an existing initial archive")
        paths[path] = status
    if paths.get(f"notebooks/{pid}.ipynb") != "M" or paths.get("publication.json") != "M":
        raise ValueError("The notebook and publication manifest must change together")
    git("diff", "--check",base,commit)
    previous, old, old_preview = quality.source(base,pid,published=False)
    current, notebook, preview = quality.source(commit,pid,published=False)
    before, after = (json.loads(quality.blob(ref,"publication.json")) for ref in (base,commit))
    for doc in (before,after):
        doc["notebooks"] = [entry for entry in doc["notebooks"] if entry["public_id"] != pid]
    if before != after:
        raise ValueError("Reviewed release changed another manifest entry")
    allowed_updates = {"validated_on","demonstration","preview","notebook_version","review"}
    if {k:v for k,v in current.items() if k not in allowed_updates} != {
            k:v for k,v in previous.items() if k not in allowed_updates}:
        raise ValueError("Reviewed release changed paper metadata or compute requirements")
    review = current["review"]
    sha = records.digest(notebook)
    if (current["notebook_version"] != previous["notebook_version"] + 1 or review["status"] not in {"revised","limited"}
            or preview is None or review["notebook_sha256"] != sha or review["preview_sha256"] != records.digest(preview)
            or current["generation"] != previous["generation"] or current["compute"] != previous["compute"]
            or review["initial_notebook_path"] != archive+"initial.ipynb"
            or review["revision_notes"] != archive+"README.md#revision-"+sha[:12]):
        raise ValueError("Notebook version, preview, and revision links must agree")
    path = review["record_path"]
    if not RECORD.fullmatch(path) or not path.startswith(f"reviews/records/{pid}/") or path not in paths:
        raise ValueError("The independent pass must be a new public review record for this paper")
    with TemporaryDirectory(prefix="colab-release-inspect-") as scratch:
        target = Path(scratch)/"review.json"
        target.write_bytes(quality.blob(commit,path))
        checked = records.load_record(target,pid,notebook)
    limited = review["status"] == "limited"
    if limited:
        before = json.loads(quality.blob(base,previous["review"]["record_path"]))
        if (not checked.get("executed_sha256") or checked["executed_sha256"] != review.get("executed_sha256")
                or before["notebook_sha256"] != records.digest(old)
                or not records.improved(before,checked)):
            raise ValueError("Missing demonstrated improvement or execution receipt")
    if (path != records.record_path(quality.REPO,checked).relative_to(quality.REPO).as_posix()
            or checked["result"]["decision"] != ("revise" if limited else "pass") or checked["parent_sha256"] != records.digest(old)
            or checked["preview_sha256"] != review["preview_sha256"] or checked["images_inspected"] < 1):
        raise ValueError("Current notebook and preview do not match an independent re-review pass")
    _, pinned, pinned_preview = quality.source(checked["source_commit"],pid)
    if pinned != old or pinned_preview != old_preview:
        raise ValueError("The independent review was not for the pinned base assets")
    for name, expected in (("initial.ipynb",old),("initial-preview.png",old_preview)):
        if previous["notebook_version"] > 1:
            expected = quality.blob(base,archive+name,optional=True)
        if quality.blob(commit,archive+name,optional=True) != expected:
            raise ValueError("Initial archive bytes do not match the previous publication")
    if previous["notebook_version"] == 1 and archive+"original.json" not in paths:
        raise ValueError("Reviewed release omitted the initial archive receipt")
    history = quality.blob(commit,archive+"README.md").decode("utf-8")
    if f"## Revision `{sha[:12]}`" not in history or f"](../../{path})" not in history:
        raise ValueError("Revision notes are missing the passed re-review link")


def receipt_ref(branch):
    if not (BRANCH.fullmatch(branch) or RELEASE_BRANCH.fullmatch(branch)):
        raise ValueError("Not a generated publication branch")
    return "refs/phenopaper/verified/" + branch


def merge_verified(branch, expected):
    """Only resume a verified local export, never trust a GitHub branch name alone."""
    ref = receipt_ref(branch)
    if not records.SHA.fullmatch(expected) or git("for-each-ref", "--format=%(refname) %(objectname)", ref) != f"{ref} {expected}":
        print("No matching local verification for", branch)
        return
    fields = ("state,number,baseRefName,headRefName,headRefOid,isDraft,"
              "isCrossRepository,mergeStateStatus,reviewDecision")
    for delay in (0, 2, 5):
        if delay:
            time.sleep(delay)
        pr = json.loads(run("gh", "pr", "view", branch, "--repo", REPO, "--json", fields))
        if pr["mergeStateStatus"] != "UNKNOWN":
            break
    if (pr["state"] != "OPEN" or pr["baseRefName"] != "main" or pr["headRefName"] != branch
            or pr["headRefOid"] != expected or pr["isDraft"] or pr["isCrossRepository"]
            or pr["reviewDecision"] not in ("", None, "APPROVED")):
        print("Publication requires inspection", branch)
        return
    git(*FETCH_MAIN, timeout=120)
    base = git("rev-parse", "origin/main")
    # Ubuntu gh 2.45 does not expose baseRefOid in pr view.
    if "baseRefOid" not in pr:
        current = json.loads(run("gh","api",f"repos/{REPO}/pulls/{int(pr['number'])}"))
        if (current["head"]["sha"] != expected or current["base"]["ref"] != "main"
                or current["state"] != "open" or current["draft"]):
            return
        pr["baseRefOid"] = current["base"]["sha"]
    if pr["baseRefOid"] != base:
        print("GitHub base changed while checking", branch)
        return
    number = str(pr["number"])
    if git("rev-list", "--parents", "-n", "1", expected) != f"{expected} {base}":
        # Rebuild from current public bytes instead of merging an outdated catalog.
        run("gh", "pr", "close", number, "--repo", REPO)
        git("update-ref", "-d", ref, expected)
        print("Closed outdated verified export for restaging", number)
        return
    if pr["mergeStateStatus"] != "CLEAN":
        print("Waiting for GitHub checks", number, pr["mergeStateStatus"])
        return
    run("gh", "pr", "merge", number, "--repo", REPO, "--merge", "--match-head-commit", expected)
    merged = json.loads(run("gh", "pr", "view", number, "--repo", REPO, "--json", "state,headRefOid"))
    if merged != {"state": "MERGED", "headRefOid": expected}:
        raise ValueError("GitHub did not confirm the verified publication merge")
    git("update-ref", "-d", ref, expected)
    print("Merged verified publication", number, expected, flush=True)


def handoff(args):
    require_origin()
    reviewed = args.reviewed_releases
    stale_review = None
    if not args.prepare_only:
        prs = json.loads(run("gh", "pr", "list", "--repo", REPO, "--base", "main",
                             "--state", "open", "--limit", "100", "--json",
                             "headRefName,headRefOid,number,url,mergeable,isCrossRepository"))
        exports = [pr for pr in prs if BRANCH.fullmatch(pr["headRefName"])
                   or RELEASE_BRANCH.fullmatch(pr["headRefName"])]
        if args.merge_verified and len(exports) == 1 and not exports[0]["isCrossRepository"]:
            existing = exports[0]
            merge_verified(existing["headRefName"], existing["headRefOid"])
            return True
        if len(exports) == 1 and BRANCH.fullmatch(exports[0]["headRefName"]) and (
                exports[0]["mergeable"] == "CONFLICTING" and not exports[0]["isCrossRepository"]):
            if reviewed:
                return False
            stale_review = exports[0]
            # Verify the exact earlier generated export before superseding it.
            git("fetch", "--no-tags", "origin", "refs/heads/"+stale_review["headRefName"], timeout=120)
            head = git("rev-parse", "FETCH_HEAD")
            if head != stale_review["headRefOid"]:
                raise ValueError("Stale review export changed during verification")
            parent = git("rev-parse", head+"^")
            added = change_paths(git("diff", "--name-status", "--no-renames", parent, head))
            verify(parent, head, len(added))
        elif exports:
            existing = exports[0]
            print("A Colab publication export already awaits approval", existing["url"])
            return True
    git(*FETCH_MAIN, timeout=120)
    base = git("rev-parse", "origin/main")
    branch = (RELEASE_PREFIX if reviewed else BRANCH_PREFIX) + uuid4().hex[:16]
    local = getattr(args, "on_dgx", False)
    if local and Path(args.dgx_checkout).resolve() != quality.REPO.resolve():
        raise ValueError("Local staging must use the running checkout")
    def remote(*command, timeout=90):
        if local:
            return run(*command, timeout=timeout)
        return run("ssh", "-oBatchMode=yes", "-oConnectTimeout=15", args.host, shlex.join(command), timeout=timeout)
    script = str(Path(args.dgx_checkout)/"tools/review_handoff.py")
    command = "stage-release" if reviewed else "stage"
    options = [] if reviewed else ["--limit",str(args.limit)]
    result = json.loads(remote(args.dgx_python, script, command, "--state", args.dgx_state, "--base", base,
                               "--branch", branch, *options, timeout=980))
    print(json.dumps(result), flush=True)
    if not result.get("public_id" if reviewed else "staged_reviews"):
        return False
    commit = result["commit"]
    if not records.SHA.fullmatch(commit):
        raise ValueError("Invalid export commit")
    ref = "refs/heads/" + branch
    if not local:
        git("fetch", "--no-tags", f"{args.host}:{args.dgx_checkout}", f"{ref}:{ref}", timeout=260)
    if git("rev-parse", ref) != commit:
        raise ValueError("Export branch changed before Mac verification")
    if reviewed:
        pid = result["public_id"]
        verify_release(base,commit,pid)
        title = f"Publish independently reviewed Colab revision {pid}"
        body = "Colab execution verified. See the independent decision and remaining limitations in the revision notes. The release includes versioned metadata and the initial archive."
    else:
        verify(base,commit,result["staged_reviews"])
        title = f"Publish {result['staged_reviews']} checked Colab first reviews"
        body = "Each exported review matches the current notebook and thumbnail at the pinned base. The generated catalog and publication manifest are updated together."
    if not local:
        remote(args.dgx_python, script, "drop", "--branch", branch, "--base", commit)
    if args.prepare_only:
        print("Verified only", branch)
        return True
    git(*FETCH_MAIN, timeout=120)
    if git("rev-parse", "origin/main") != base:
        raise ValueError("GitHub main moved. Retry from the new publication tip.")
    git("push", "origin", f"{ref}:{ref}", timeout=180)
    if args.merge_verified:
        # Written only after staging and verification validated the same immutable commit.
        git("update-ref", receipt_ref(branch), commit, "0"*40)
    print(run("gh", "pr", "create", "--repo", REPO, "--base", "main", "--head", branch,
              "--title", title, "--body", body))
    if args.merge_verified:
        merge_verified(branch, commit)
    if stale_review:
        current = json.loads(run("gh", "pr", "view", str(stale_review["number"]), "--repo", REPO,
                                 "--json", "headRefOid,state,mergeable"))
        if (current["headRefOid"] == stale_review["headRefOid"] and current["state"] == "OPEN"
                and current["mergeable"] == "CONFLICTING"):
            run("gh", "pr", "close", str(stale_review["number"]), "--repo", REPO)
            print("Superseded conflicting first-review export", stale_review["number"])
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    local = commands.add_parser("handoff")
    local.add_argument("--on-dgx", action="store_true")
    local.add_argument("--host", default="dgx_spark")
    local.add_argument("--dgx-checkout", required=True)
    local.add_argument("--dgx-state", required=True)
    local.add_argument("--dgx-python", default="/usr/bin/python3")
    local.add_argument("--limit", type=int, default=100)
    publication = local.add_mutually_exclusive_group()
    publication.add_argument("--prepare-only", action="store_true")
    publication.add_argument("--merge-verified", action="store_true",
                             help="Merge only locally verified publications against their exact base")
    modes = local.add_mutually_exclusive_group()
    modes.add_argument("--reviewed-releases", action="store_true", help="Offer reviewed replacements with recorded redistribution clearance")
    modes.add_argument("--include-reviewed-releases", action="store_true", help="Offer a cleared replacement before exporting first reviews")
    for command in ("stage", "stage-release", "drop"):
        options = commands.add_parser(command)
        options.add_argument("--base", required=True)
        options.add_argument("--branch", required=True)
        if command != "drop":
            options.add_argument("--state", required=True, type=Path)
        if command == "stage":
            options.add_argument("--limit", required=True, type=int)
    args = parser.parse_args()
    if args.command == "handoff":
        if not re.fullmatch(r"[A-Za-z0-9_.][A-Za-z0-9_.-]*", args.host):
            parser.error("Use a trusted SSH alias")
        if not re.fullmatch(r"/[A-Za-z0-9_./-]+", args.dgx_checkout):
            parser.error("Use an absolute DGX checkout path")
        with (Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))/"review-handoff.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if args.include_reviewed_releases:
                args.reviewed_releases = True
                if handoff(args):
                    return
                args.reviewed_releases = False
            handoff(args)
        return
    accepted = (BRANCH.fullmatch(args.branch) and args.command != "stage-release"
                or RELEASE_BRANCH.fullmatch(args.branch) and args.command != "stage")
    if not accepted or not records.SHA.fullmatch(args.base):
        parser.error("Use a handoff branch and full commit ID")
    if args.command == "stage":
        print(json.dumps(stage(args.base, args.branch, args.state, args.limit)))
    elif args.command == "stage-release":
        print(json.dumps(stage_release(args.base,args.branch,args.state)))
    else:
        git("update-ref", "-d", "refs/heads/" + args.branch, args.base)


if __name__ == "__main__":
    main()

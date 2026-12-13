#!/usr/bin/env python3
"""Prepare checked first-review PRs on the Mac with read-only GitHub access on DGX."""
from __future__ import annotations

import argparse
import fcntl
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

import quality_review as quality
import review_records as records


REPO = "phytometrics/phenopaper-colab-notebooks"
BRANCH_PREFIX = "codex/colab-review-export-"
BRANCH = re.compile(re.escape(BRANCH_PREFIX) + r"[a-f0-9]{16}\Z")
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
            raw = quality.blob(commit, path)
            if re.search(rb"(?:/(?:home|Users)/|/tmp/phenopaper|\.local/state/phenopaper)", raw):
                raise ValueError("Review export includes a private host path")
            target.write_bytes(raw)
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


def handoff(args):
    require_origin()
    if not args.prepare_only:
        prs = json.loads(run("gh", "pr", "list", "--repo", REPO, "--base", "main",
                             "--state", "open", "--limit", "100", "--json", "headRefName,url"))
        existing = next((pr for pr in prs if BRANCH.fullmatch(pr["headRefName"])), None)
        if existing:
            print("Review export already awaiting approval", existing["url"])
            return
    git(*FETCH_MAIN, timeout=120)
    base = git("rev-parse", "origin/main")
    branch = BRANCH_PREFIX + uuid4().hex[:16]
    def remote(*command, timeout=90):
        return run("ssh", "-oBatchMode=yes", "-oConnectTimeout=15", args.host, shlex.join(command), timeout=timeout)
    script = str(Path(args.dgx_checkout)/"tools/review_handoff.py")
    result = json.loads(remote(args.dgx_python, script, "stage", "--state", args.dgx_state, "--base", base,
                               "--branch", branch, "--limit", str(args.limit), timeout=780))
    print(json.dumps(result), flush=True)
    if not result["staged_reviews"]:
        return
    commit = result["commit"]
    if not records.SHA.fullmatch(commit):
        raise ValueError("Invalid export commit")
    ref = "refs/heads/" + branch
    git("fetch", "--no-tags", f"{args.host}:{args.dgx_checkout}", f"{ref}:{ref}", timeout=260)
    if git("rev-parse", ref) != commit:
        raise ValueError("Export branch changed before Mac verification")
    verify(base, commit, result["staged_reviews"])
    remote(args.dgx_python, script, "drop", "--branch", branch, "--base", commit)
    if args.prepare_only:
        print("Verified only", branch)
        return
    git(*FETCH_MAIN, timeout=120)
    if git("rev-parse", "origin/main") != base:
        raise ValueError("GitHub main moved. Retry from the new publication tip.")
    git("push", "origin", f"{ref}:{ref}", timeout=180)
    count = result["staged_reviews"]
    print(run("gh", "pr", "create", "--repo", REPO, "--base", "main", "--head", branch,
              "--title", f"Publish {count} checked Colab first reviews",
              "--body", "Each exported review matches the current notebook and thumbnail at the pinned base. "
                        "The generated catalog and publication manifest are updated together."))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    local = commands.add_parser("handoff")
    local.add_argument("--host", default="dgx_spark")
    local.add_argument("--dgx-checkout", required=True)
    local.add_argument("--dgx-state", required=True)
    local.add_argument("--dgx-python", default="/usr/bin/python3")
    local.add_argument("--limit", type=int, default=100)
    local.add_argument("--prepare-only", action="store_true")
    for command in ("stage", "drop"):
        options = commands.add_parser(command)
        options.add_argument("--base", required=True)
        options.add_argument("--branch", required=True)
        if command == "stage":
            options.add_argument("--state", required=True, type=Path)
            options.add_argument("--limit", required=True, type=int)
    args = parser.parse_args()
    if args.command == "handoff":
        if not re.fullmatch(r"[A-Za-z0-9_.][A-Za-z0-9_.-]*", args.host):
            parser.error("Use a trusted SSH alias")
        if not re.fullmatch(r"/[A-Za-z0-9_./-]+", args.dgx_checkout):
            parser.error("Use an absolute DGX checkout path")
        with (Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))/"review-handoff.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            handoff(args)
        return
    if not BRANCH.fullmatch(args.branch) or not records.SHA.fullmatch(args.base):
        parser.error("Use a handoff branch and full commit ID")
    if args.command == "stage":
        print(json.dumps(stage(args.base, args.branch, args.state, args.limit)))
    else:
        git("update-ref", "-d", "refs/heads/" + args.branch, args.base)


if __name__ == "__main__":
    main()

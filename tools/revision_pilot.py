"""Select and requeue a bounded OpenCode agent pilot from verified failed versions."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import time

import quality_worker as worker
import quality_review as quality
import review_records as records
import revision_release as release
import colab_validation as validation


def eligible(root, row):
    target = worker.candidate_path(root, row)
    state = row["revision"]
    if state == "attention":
        if target.exists() or not (row["message"] or "").startswith("GLM patch rejected"):
            return None
        next_state = "queued"
    elif state == "repair_attention":
        # Explicit enrollment only. A screened repair has no saved edits yet.
        folder = target.parent / "repair"
        progress = folder / "local-progress.json"
        if (row["message"] != "GLM patch rejected after 2 attempts: GLM patch introduces invalid Python syntax"
                or not target.is_file() or folder.is_symlink() or not folder.is_dir()
                or set(folder.iterdir()) != {progress} or progress.is_symlink()
                or release.load(progress).get("data") != {"screened": True}
                or len(target.parent.relative_to(root/"candidates"/row["pid"]/row["id"]).parts) >= 2):
            return None
        next_state = "repair_queued"
    elif state == "rereview_attention":
        if (not target.is_file() or (target.parent/"repair").exists()
                or row["message"] != "Independent review did not pass; retain existing publication"):
            return None
        base = root/"candidates"/row["pid"]/row["id"]
        if len(target.parent.relative_to(base).parts) >= 2:
            return None
        next_state = "repair_queued"
    else:
        return None

    before_path = Path(row["record"])
    review = json.loads(before_path.read_bytes())
    entry, original, preview = quality.source(review["source_commit"], row["pid"])
    before = records.load_record(before_path, row["pid"], original)
    if before["result"]["decision"] != "revise":
        return None
    if state in ("rereview_attention","repair_attention"):
        report = release.load(target.parent/"validation.json")
        draft = validation.read(target, quality.MAX_NOTEBOOK)
        if (report.get("version") != row["id"] or report.get("draft_sha256") != validation.sha(draft)
                or report.get("status") != "validation_passed"
                or not worker.prior_candidate_findings(target.parent,row["pid"],entry,original,preview,before)):
            return None
    return next_state


def candidates(db, root, limit):
    selected = []
    for state, quota in (("attention", (limit+1)//2), ("rereview_attention", limit//2)):
        rows = db.execute("""SELECT * FROM versions WHERE active=1 AND review='revise'
            AND record IS NOT NULL AND revision=?
            AND NOT EXISTS(SELECT 1 FROM meta WHERE key='agent-revision:'||versions.id)
            ORDER BY revision_rank DESC, pid""", (state,)).fetchall()
        count = 0
        for row in rows:
            if count >= quota:
                break
            try:
                next_state = eligible(root,row)
            except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
                continue
            if next_state:
                selected.append({"id": row["id"], "public_id": row["pid"],
                                 "previous": state, "next": next_state})
                count += 1
    return selected


def enqueue(db, root, ids):
    if not 1 <= len(ids) <= 20 or len(set(ids)) != len(ids) or not all(re.fullmatch(r"[a-f0-9]{64}", x) for x in ids):
        raise ValueError("Choose 1–20 distinct exact version IDs")
    planned = []
    for version in ids:
        row = db.execute("SELECT * FROM versions WHERE active=1 AND review='revise' AND id=?", (version,)).fetchone()
        if not row or worker.agent_selected(db, row):
            raise ValueError("Pilot version is absent or already enrolled")
        next_state = eligible(root, row)
        if not next_state:
            raise ValueError("Pilot version is no longer eligible")
        planned.append((row, next_state))
    with db:
        db.execute("BEGIN IMMEDIATE")
        existing = db.execute("SELECT COUNT(*) FROM meta WHERE key LIKE 'agent-revision:%'").fetchone()[0]
        if existing + len(planned) > 20:
            raise ValueError("Pilot cohort is limited to twenty exact versions")
        for row, next_state in planned:
            result = db.execute("""UPDATE versions SET revision=?,defer_until=0,message=?
                WHERE id=? AND active=1 AND review='revise' AND revision=? AND record=? AND message IS ?""",
                (next_state,"Enrolled in the bounded OpenCode agent revision pilot",row["id"],row["revision"],
                 row["record"],row["message"]))
            if result.rowcount != 1:
                raise ValueError("Pilot version changed during enrollment")
            db.execute("INSERT INTO meta VALUES(?,?)",("agent-revision:"+row["id"],
                json.dumps({"previous":row["revision"],"enrolled_at":int(time.time())})))
    return len(planned)


def retry_output_evidence(db,root,version):
    """Re-review the exact already executed pilot candidate with the new output excerpts."""
    if not re.fullmatch(r"[a-f0-9]{64}",version):
        raise ValueError("Choose an exact pilot version")
    row = db.execute("""SELECT * FROM versions WHERE id=? AND active=1 AND review='revise'
        AND revision='rereview_attention' AND record IS NOT NULL""",(version,)).fetchone()
    if not row or not worker.agent_selected(db,row):
        raise ValueError("No eligible pilot re-review failure")
    folder = worker.candidate_path(root,row).parent
    previous = release.load(folder/"rereview-cache.json")["directory"]
    before_path = Path(row["record"])
    commit = json.loads(before_path.read_text())["source_commit"]
    entry,original,preview = quality.source(commit,row["pid"])
    before = records.load_record(before_path,row["pid"],original)
    # This revalidates the exact Colab execution, output and prior review.
    if not worker.prior_candidate_findings(folder,row["pid"],entry,original,preview,before):
        raise ValueError("No complete prior re-review evidence")
    current = worker.rereview_cache(folder,worker.publication_evidence(root,row,entry,original)).name
    key = f"review-output-retry:{version}:{current}"
    if previous == current or (folder/current).exists():
        raise ValueError("The updated evidence packet has already been attempted")
    with db:
        db.execute("BEGIN IMMEDIATE")
        changed = db.execute("""UPDATE versions SET revision='validation_passed',defer_until=0,
            message='Re-review exact executed candidate with complete bounded output excerpts'
            WHERE id=? AND active=1 AND revision='rereview_attention' AND record=? AND message IS ?""",
            (version,row["record"],row["message"]))
        if changed.rowcount != 1:
            raise ValueError("Pilot candidate changed before re-review enrollment")
        db.execute("INSERT INTO meta VALUES(?,?)",(key,json.dumps({"previous":previous,"at":int(time.time())})))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, default=worker.DEFAULT_STATE)
    parser.add_argument("--limit", type=int, default=10)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--enqueue", nargs="+", metavar="VERSION")
    mode.add_argument("--retry-output-evidence", metavar="VERSION")
    mode.add_argument("--status", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.limit <= 20:
        parser.error("Choose a cohort of 1–20 versions")
    path = args.state/"queue.sqlite3"
    with sqlite3.connect(path.as_uri()+"?mode="+("rw" if args.enqueue or args.retry_output_evidence else "ro"), uri=True, timeout=15) as db:
        db.row_factory = sqlite3.Row
        if args.enqueue:
            print(json.dumps({"enrolled": enqueue(db, args.state, args.enqueue)}))
        elif args.retry_output_evidence:
            retry_output_evidence(db,args.state,args.retry_output_evidence)
            print(json.dumps({"requeued_for_rereview":args.retry_output_evidence}))
        elif args.status:
            rows = db.execute("""SELECT v.pid,v.id,v.active,v.revision,v.message,m.value FROM versions v
                JOIN meta m ON m.key='agent-revision:'||v.id ORDER BY v.pid""")
            print(json.dumps([dict(row) for row in rows], ensure_ascii=False, indent=2))
        else:
            print(json.dumps(candidates(db,args.state,args.limit), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

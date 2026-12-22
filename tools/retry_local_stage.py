"""Preview and explicitly retry only known pre-Colab response format failures."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sqlite3
import time

import quality_worker as w

OLD_ERRORS = ("Invalid or potentially private public review text", "Expected demonstration and finding checks")


def eligible(db, root, row):
    if (not row["active"] or row["review"] != "revise" or row["message"] not in OLD_ERRORS
            or not row["record"] or row["revision"] not in ("attention","repair_attention")
            or db.execute("SELECT 1 FROM meta WHERE key=?", ("format-retry:"+row["id"],)).fetchone()):
        return None
    target = w.candidate_path(root,row)
    repair = row["revision"] == "repair_attention"
    if repair:
        if not target.is_file() or not w.repair_available(db, root, row, target.parent):
            return None
        report = w.release.load(target.parent/"validation.json")
        if (report.get("version") != row["id"] or report.get("draft_sha256") != w.validation.sha(
                w.validation.read(target,w.quality.MAX_NOTEBOOK)) or report.get("status") not in
                ("repair_queued","validation_passed")):
            return None
        target = target.parent/"repair"/"draft.ipynb"
    if target.exists() or (target.parent/"revision.json").exists() or (target.parent/"local-progress.json").exists():
        return None
    return "repair_queued" if repair else "queued"


def enqueue(db, root, ids):
    if not 1 <= len(ids) <= 5 or len(set(ids)) != len(ids):
        raise ValueError("Select 1 to 5 distinct verified versions")
    with db:
        db.execute("BEGIN IMMEDIATE")
        for version in ids:
            row = db.execute("SELECT * FROM versions WHERE id=?", (version,)).fetchone()
            state = eligible(db, root, row) if row else None
            if not state:
                raise ValueError("Version no longer eligible")
            review_path = Path(row["record"])
            original = w.quality.source(w.release.load(review_path)["source_commit"],row["pid"])[1]
            before = w.records.load_record(review_path,row["pid"],original)
            if before["result"]["decision"] != "revise":
                raise ValueError("Expected an actionable source review")
            db.execute("INSERT INTO meta VALUES(?,?)",("format-retry:"+version,
                json.dumps({"previous":row["revision"],"reason":row["message"],"at":int(time.time())})))
            db.execute("UPDATE versions SET revision=?,defer_until=0,message=NULL WHERE id=?", (state,version))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enqueue",nargs="+")
    args = parser.parse_args()
    root = w.DEFAULT_STATE
    with sqlite3.connect((root/"queue.sqlite3").as_uri()+"?mode="+("rw" if args.enqueue else "ro"),
                         timeout=15,uri=True) as db:
        db.row_factory=sqlite3.Row
        if args.enqueue:
            enqueue(db,root,args.enqueue)
            print("Requeued",len(args.enqueue))
        else:
            for row in db.execute("SELECT * FROM versions WHERE active=1 ORDER BY revision_rank DESC,pid"):
                state = eligible(db,root,row)
                if state:
                    print(row["pid"],row["id"],state)

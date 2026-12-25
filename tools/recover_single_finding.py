"""One-time recovery for prior single-issue rejections with remaining repair allowance."""
import argparse
import json
from pathlib import Path
import sqlite3
import subprocess
import time

import quality_worker as w


def eligible(db,root,row):
    if (not row["active"] or row["review"]!="revise" or row["revision"]!="rereview_attention"
            or row["message"]!="Independent review did not pass; retain existing publication"
            or row["defer_until"]>time.time() or not row["record"]):
        return None
    target=w.candidate_path(root,row).parent
    if (not w.repair_available(db,root,row,target) or (target/"repair").exists()
            or (target/"release").exists()):
        return None
    if db.execute("SELECT 1 FROM meta WHERE key=?",("single-finding:"+row["id"],)).fetchone():
        return None
    path=Path(row["record"])
    entry,original,preview=w.quality.source(w.release.load(path)["source_commit"],row["pid"])
    before=w.records.load_record(path,row["pid"],original)
    if w.release.load(target/"validation.json").get("version")!=row["id"]:
        return None
    findings=w.prior_candidate_findings(target,row["pid"],entry,original,preview,before)
    if len(findings)!=1 or findings[0]["priority"]=="critical":
        return None
    w.quality.stages.mandatory_input(findings,w.publication_evidence(root,row,entry,original))
    return findings[0]


def enqueue(db,root,ids):
    if not 1<=len(ids)<=10 or len(set(ids))!=len(ids):
        raise ValueError("Choose one to ten distinct version IDs")
    plans=[]
    for version in ids:
        row=db.execute("SELECT * FROM versions WHERE id=?",(version,)).fetchone()
        if not row or not eligible(db,root,row):
            raise ValueError("Ineligible version")
        plans.append(row)
    with db:
        db.execute("BEGIN IMMEDIATE")
        for row in plans:
            change=db.execute("""UPDATE versions SET revision='repair_queued',message=NULL
                WHERE id=? AND active=1 AND revision='rereview_attention' AND review='revise'
                AND record=? AND message=? AND defer_until=?""",
                (row["id"],row["record"],row["message"],row["defer_until"]))
            if change.rowcount!=1:
                raise ValueError("Queue changed")
            db.execute("INSERT INTO meta VALUES(?,?)",("single-finding:"+row["id"],
                json.dumps(dict(at=int(time.time()),previous=row["message"]))))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enqueue",nargs="+")
    args=parser.parse_args()
    root=w.DEFAULT_STATE
    with sqlite3.connect((root/"queue.sqlite3").as_uri()+"?mode="+("rw" if args.enqueue else "ro"),
                         uri=True,timeout=15) as db:
        db.row_factory=sqlite3.Row
        if args.enqueue:
            enqueue(db,root,args.enqueue)
            print("Queued",len(args.enqueue))
        else:
            for row in db.execute("SELECT * FROM versions WHERE active=1 AND revision='rereview_attention'"):
                try:
                    issue=eligible(db,root,row)
                except (ValueError,KeyError,OSError,subprocess.SubprocessError):
                    continue
                if issue:
                    print(row["pid"],row["id"],issue["axis"])

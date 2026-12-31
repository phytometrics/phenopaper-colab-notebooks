"""Reconsider existing, executed rejections without invoking a model. Drain workers first."""
import argparse
from contextlib import ExitStack
import fcntl
import os
import re
from pathlib import Path

import quality_worker as w


def reconsider(db, root, row, apply):
    if w.paid_rereviews(db, row) < 2:
        return
    folder = w.candidate_path(root,row).parent
    marker = folder/"rereview-cache.json"
    if not marker.is_file() or (folder/"release").exists():
        return
    cache = w.release.load(marker)["directory"]
    if not re.fullmatch(r"rereview-v2(?:-[a-f0-9]{64})?", cache):
        raise ValueError("Unexpected review cache")
    pid = row["pid"]
    paths = list((folder/cache/"reviews"/"records"/pid).glob("*.json"))
    if len(paths) != 1:
        return
    before_path = Path(row["record"])
    after = w.release.load(paths[0])
    if not w.records.improved(w.release.load(before_path),after):
        return
    prior = w.prior_rejection(root,row,after)
    if not prior:
        return
    metadata = w.release.load(folder/"revision.json")
    commit = metadata["source_commit"]
    entry, original, preview = w.quality.source(commit,pid)
    before = w.records.load_record(before_path,pid,original)
    draft, report, hw, runs, output, index, image, cell = w.release.gather(
        folder,pid,entry,original,preview,before,commit)
    w.records.load_record(paths[0],pid,output)
    if report["version"] != row["id"] or metadata["draft_sha256"] != w.val_digest(draft):
        raise ValueError("Stale candidate")
    print(pid, "limited candidate")
    if apply:
        dest = folder/"release"
        w.release.bundle(dest,pid=pid,entry=entry,draft=draft,report=report,hardware=hw,
            runs=runs,output=output,index=index,preview=image,cell=cell,before_path=before_path,
            after_path=paths[0],reviewed_scope=metadata.get("scope_proposal"),prior=prior)
        w.release.checked_bundle(dest)
        w.validation_terminal(db,row["id"],"release_ready","Limited release awaiting clearance")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply",action="store_true")
    args = parser.parse_args()
    root = w.DEFAULT_STATE
    os.umask(0o077)
    with ExitStack() as stack:
        if args.apply:
            for role in ("review","revision","validation"):
                lock = stack.enter_context((root/(role+".lock")).open("a"))
                fcntl.flock(lock,fcntl.LOCK_EX | fcntl.LOCK_NB)
        db = w.connect(root)
        for row in db.execute("""SELECT * FROM versions WHERE active AND review='revise'
                AND revision IN ('repair_attention','rereview_attention') AND record IS NOT NULL""").fetchall():
            reconsider(db,root,row,args.apply)


if __name__ == "__main__":
    main()

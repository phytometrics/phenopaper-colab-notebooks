"""Preview or enqueue exact unexecuted native drafts blocked solely by legacy advisory checks."""
import argparse
import json
import re
import sqlite3
from pathlib import Path

import quality_worker as w


def advisory_only(message, count, data):
    match = re.fullmatch(r"(?:No local progress on findings (\[.*\]); stop before Colab|Local revision incomplete after [34] rounds; pending findings (\[.*\]))", message or "")
    if not match or not count or data.get("meta", {}).get("editor") != "opencode-native-v1":
        return False
    pending = json.loads(match[1] or match[2])
    total = count + len(data.get("narrative", [])) + len(data.get("draft_audit", {}).get("checks", []))
    return (isinstance(pending,list) and bool(pending) and data.get("screened") is True
            and not data.get("native") and all(type(i) is int and count <= i < total for i in pending))


def inspect(root, row):
    if not row["active"] or row["revision"] != "attention" or row["review"] != "revise":
        return None
    target = w.candidate_path(root,row)
    folder = target.parent
    if (folder.name != row["id"] or not (folder/"local-progress.json").is_file()
            or any((folder/name).exists() for name in ("draft.ipynb","revision.json","validation.json","repair","release"))
            or any(folder.glob("colab-*"))):
        return None
    commit = json.loads(Path(row["record"]).read_bytes())["source_commit"]
    entry, original, preview = w.quality.source(commit,row["pid"])
    before = w.records.load_record(Path(row["record"]), row["pid"], original)
    if before["result"]["decision"] != "revise" or before["preview_sha256"] != (w.val_digest(preview) if preview else None):
        return None
    findings = before["result"]["findings"]
    paper = w.publication_evidence(root,row,entry,original)
    data = w.quality.stages.Progress(target,original,original,entry["demonstration"],findings,paper).data
    if not advisory_only(row["message"],len(findings),data):
        return None
    w.quality.stages.mandatory_input(findings,paper)
    w.quality.revision_loop.scope_text(data["description"])
    doc = data["doc"]
    w.verify_revision_draft(original,doc)
    changed = w.validation.eligible(original,json.dumps(doc).encode())
    if any(set(changed).isdisjoint(item["cells"]) for item in findings):
        return None
    return w.val_digest(json.dumps(doc,sort_keys=True).encode())


def enqueue(db,row,digest):
    with db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("""UPDATE versions SET revision='queued',defer_until=0,
            message='Recheck saved native draft before fresh Colab validation'
            WHERE id=? AND active=1 AND review='revise' AND revision='attention'
            AND message=? AND record=?""",(row["id"],row["message"],row["record"])).rowcount != 1:
            raise ValueError("Version changed")
        db.execute("INSERT INTO meta VALUES(?,?)",("early-draft:"+row["id"],digest))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enqueue",nargs="+",metavar="VERSION")
    args=parser.parse_args()
    root=w.DEFAULT_STATE
    db=sqlite3.connect((root/"queue.sqlite3").as_uri()+("?mode=rw" if args.enqueue else "?mode=ro"),uri=True)
    db.row_factory=sqlite3.Row
    rows=db.execute("""SELECT * FROM versions WHERE active=1 AND revision='attention'
        AND (message LIKE 'No local progress on findings %' OR message LIKE 'Local revision incomplete after %')""").fetchall()
    todo=set(args.enqueue or [])
    if len(todo)>4:
        raise SystemExit("At most four inspected versions per batch")
    for row in rows:
        if args.enqueue and row["id"] not in todo:
            continue
        try:
            digest=inspect(root,row)
        except (OSError,ValueError,KeyError,TypeError):
            continue
        if digest:
            if args.enqueue:
                enqueue(db,row,digest)
                todo.remove(row["id"])
            print(row["pid"],row["id"],"queued" if args.enqueue else "eligible")
    if todo:
        raise SystemExit("Unmatched or ineligible version")

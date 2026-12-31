#!/usr/bin/env python3
"""DGX quality workers. GitHub reads and local candidates only."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import signal
import sqlite3
import subprocess
import sys
import threading
import time
from types import SimpleNamespace
from urllib.parse import urlsplit
import uuid

import colab_validation as validation
import quality_review as quality
import review_records as records
import revision_release as release

REVIEW_TURNS = ("rereview", "fresh", "rereview", "backfill")
BASELINE = "b7c3df9cd581e66b2266c1fa4be1a0fcf6f17bc8"
DEFAULT_STATE = Path.home()/".local/state/phenopaper-colab-quality"
REVISION_GATE_SECONDS = 600
VALIDATION_WAIT_SECONDS = 1800
MAX_VALIDATION_PROVIDER_REFUSALS = 3
LEGACY_ALLOCATION_FAILURE = "Colab runtime creation failed; see new.log"
OPERATOR_503_BACKFILL = "operator-colab-503-backfill-1797186771"
STOP = threading.Event()
SCHEMA = """
CREATE TABLE IF NOT EXISTS versions(
 id TEXT PRIMARY KEY, pid TEXT NOT NULL, commit_sha TEXT NOT NULL,
 notebook_blob TEXT NOT NULL, preview_blob TEXT, active INTEGER NOT NULL,
 fresh INTEGER NOT NULL, seen INTEGER NOT NULL, validation_date TEXT NOT NULL,
 review TEXT NOT NULL DEFAULT 'queued', revision TEXT NOT NULL DEFAULT 'none',
 record TEXT, defer_until INTEGER NOT NULL DEFAULT 0, revision_rank INTEGER NOT NULL DEFAULT 0, message TEXT);
CREATE INDEX IF NOT EXISTS quality_current ON versions(active,fresh,seen);
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS reservations(
 id INTEGER PRIMARY KEY, at INTEGER NOT NULL, version TEXT NOT NULL,
 backfill INTEGER NOT NULL, micros INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS reservations_time ON reservations(at);
"""


def connect(root):
    # Both persistent services can start at the same time after a boot. SQLite
    # does not reliably wait when two connections try to change journal mode.
    with (root/"database-init.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        db = sqlite3.connect(root/"queue.sqlite3", timeout=20)
        db.row_factory = sqlite3.Row
        try:
            if not db.execute("PRAGMA user_version").fetchone()[0]:
                db.execute("PRAGMA journal_mode=WAL")
                db.executescript(SCHEMA+"PRAGMA user_version=1;")
            return db
        except BaseException:
            db.close()
            raise


def inventory(commit):
    manifest = json.loads(quality.blob(commit, "publication.json"))
    if manifest.get("schema_version") != 1:
        raise ValueError("Unexpected publication manifest revision")
    files = {}
    review_paths = defaultdict(list)
    tree = quality.git("ls-tree", "-r", "-z", commit, "--", "notebooks", "assets/previews", "reviews/records")
    for raw in tree.decode().split("\0"):
        if not raw:
            continue
        header, path = raw.split("\t", 1)
        mode, kind, oid = header.split()
        if mode not in ("100644", "100755") or kind != "blob" or not records.SHA.fullmatch(oid):
            continue
        if re.fullmatch(r"reviews/records/p-[0-9a-f]{32}/[0-9a-f]{64}-[0-9a-f]{64}\.json", path):
            review_paths[path.split("/")[2]].append(path)
        else:
            files[path] = oid
    versions = {}
    for entry in manifest["notebooks"]:
        pid = entry["public_id"]
        if not records.ID.fullmatch(pid):
            continue
        n, p = files.get(f"notebooks/{pid}.ipynb"), files.get(f"assets/previews/{pid}.png")
        if n is None:
            raise ValueError(f"Published notebook missing: {pid}")
        if pid in versions:
            raise ValueError("Duplicate notebook manifest identity")
        versions[pid] = (n, p, entry["validated_on"])
    return versions, review_paths


def key(pid, notebook_blob, preview_blob):
    return records.digest(f"{pid}:{notebook_blob}:{preview_blob}:{records.RUBRIC}:{quality.CONSOLE_MODEL}".encode())


def sync(db, versions, commit, now, baseline=None):
    with db:
        current = {row["pid"]: (row["notebook_blob"],row["preview_blob"]) for row in
                   db.execute("SELECT pid,notebook_blob,preview_blob FROM versions WHERE active=1")}
        known = baseline if baseline is not None else current
        db.execute("UPDATE versions SET active=0 WHERE active=1")
        for pid, (n, p, day) in versions.items():
            fresh = int(pid not in known or known[pid][:2] != (n,p))
            db.execute("""INSERT INTO versions(id,pid,commit_sha,notebook_blob,preview_blob,active,fresh,seen,validation_date)
                          VALUES(?,?,?,?,?,1,?,?,?)
                          ON CONFLICT(id) DO UPDATE SET active=1""",
                       (key(pid,n,p),pid,commit,n,p,fresh,now,day))
        db.execute("INSERT OR REPLACE INTO meta VALUES('queue-source',?)",(commit,))


def import_reviews(db, root, commit, paths):
    for pid, candidates in paths.items():
        row = db.execute("SELECT * FROM versions WHERE pid=? AND active=1 AND review='queued'", (pid,)).fetchone()
        if not row:
            continue
        n = quality.blob(commit, f"notebooks/{pid}.ipynb")
        digest = records.digest(n)
        p = quality.blob(commit, f"assets/previews/{pid}.png", optional=True)
        for ref in reversed(sorted(x for x in candidates if x.split("/")[-1].startswith(digest+"-"))):
            record_path = root/"imported"/ref.split("/")[-1]
            record_path.parent.mkdir(exist_ok=True)
            record_path.write_bytes(quality.blob(commit, ref))
            try:
                record = records.load_record(record_path, pid, n)
                if record["preview_sha256"] != (records.digest(p) if p is not None else None):
                    continue
                source = record["source_commit"]
                source_blob = quality.git("rev-parse", f"{source}:notebooks/{pid}.ipynb").decode().strip()
                if source_blob != row["notebook_blob"]:
                    # A released replacement's record is pinned to the old
                    # version. Confirm its parent and the tracked revision archive.
                    if ((record["result"]["decision"] != "pass" and "executed_sha256" not in record) or not record.get("parent_sha256")
                            or records.digest(quality.blob(source,f"notebooks/{pid}.ipynb")) != record["parent_sha256"]
                            or not quality.blob(commit,f"archive/{pid}/README.md",optional=True)):
                        continue
                if "executed_sha256" in record:
                    with db:
                        db.execute("""UPDATE versions SET review='revise',revision='published',record=?,
                            message='Published with limitations' WHERE id=?""",(str(record_path),row["id"]))
                    break
                finish_review(db,row,record_path,record)
                if record.get("parent_sha256") and record["result"]["decision"]=="pass":
                    validation_terminal(db,row["id"],"published","Published notebook matches the independently reviewed revision")
                break
            except (ValueError, KeyError, subprocess.SubprocessError):
                continue


def fetch_main():
    if quality.git("remote","get-url","origin").decode().strip() != quality.ORIGIN:
        raise ValueError("Unexpected source origin")
    subprocess.run(["git","-C",str(quality.REPO),"-c","credential.helper=","fetch","--no-tags","--quiet",
                    "origin","refs/heads/main:refs/remotes/origin/main"],timeout=60,check=True,
                    env={**os.environ,"GIT_TERMINAL_PROMPT":"0"})


def source_is_published(commit):
    return subprocess.run(["git","-C",str(quality.REPO),"merge-base","--is-ancestor",commit,"origin/main"],
                          stderr=subprocess.DEVNULL,timeout=30).returncode == 0


def queue_source(db):
    return db.execute("SELECT value FROM meta WHERE key IN ('queue-source','commit') ORDER BY key DESC LIMIT 1").fetchone()


def follow_queue_source(db, last):
    row = queue_source(db)
    if not row or row[0] == last:
        return last
    commit = row[0]
    if not records.SHA.fullmatch(commit):
        raise ValueError("Invalid published queue commit")
    if not source_is_published(commit):
        fetch_main()
        if not source_is_published(commit):
            raise ValueError("Published queue commit is unavailable from origin/main")
    return commit


def refresh(db, root):
    # One read-only Git fetch per polling interval. No D1 or registry polling.
    fetch_main()
    commit = quality.git("rev-parse","origin/main").decode().strip()
    current = db.execute("SELECT value FROM meta WHERE key='commit'").fetchone()
    if current and current[0] == commit:
        return
    versions, paths = inventory(commit)
    old = inventory(BASELINE)[0] if current is None else None
    sync(db, versions, commit, int(time.time()), old)
    import_reviews(db, root, commit, paths)
    with db:
        db.execute("INSERT OR REPLACE INTO meta VALUES('commit',?)",(commit,))


def utc_periods(now):
    d = datetime.fromtimestamp(now, timezone.utc)
    day = d.replace(hour=0,minute=0,second=0,microsecond=0)
    month = day.replace(day=1)
    return int(day.timestamp()), int(month.timestamp())


MAX_REREVIEWS = 2


def paid_rereviews(db, row):
    # Existing initial reviews recorded locally consumed one reservation.
    # Imported reviews consumed none. Count uncertain charges conservatively.
    count = db.execute("""SELECT count(*) FROM reservations WHERE version=?
        AND id NOT IN (SELECT CAST(value AS INTEGER) FROM meta WHERE key LIKE 'draft-audit:%')""",
        (row["id"],)).fetchone()[0]
    local = "review-runs" in Path(row["record"] or "").parts
    return max(0, count - int(local))


def reserve(db, row, amount, cap, month_cap, backfill_cap, now, *, audit_key=None, rereview=False):
    day, month = utc_periods(now)
    with db:
        db.execute("BEGIN IMMEDIATE")
        if rereview and paid_rereviews(db,row) >= MAX_REREVIEWS:
            raise ValueError("Paid re-review limit reached")
        total, daily, backfill = db.execute(
            """SELECT COALESCE(SUM(micros),0), COALESCE(SUM(CASE WHEN at>=? THEN micros END),0),
                      COALESCE(SUM(CASE WHEN at>=? AND backfill=1 THEN micros END),0)
               FROM reservations WHERE at>=?""",(day,day,month)).fetchone()
        if total+amount > month_cap:
            next_month = datetime.fromtimestamp(month,timezone.utc) + timedelta(days=32)
            raise ValueError("review-budget:all:" + str(int(next_month.replace(day=1).timestamp())))
        if daily+amount > cap:
            raise ValueError("review-budget:all:" + str(day+86400))
        if not row["fresh"] and backfill+amount > backfill_cap:
            raise ValueError("review-budget:backfill:" + str(day+86400))
        if audit_key:
            if db.execute("SELECT 1 FROM meta WHERE key=?", (audit_key,)).fetchone():
                raise ValueError("Draft check previously reserved")
            hold = db.execute("SELECT value FROM meta WHERE key='review-hold-until'").fetchone()
            if hold and int(hold[0])>now:
                raise ValueError("Review hold active")
            # Preserve room for formal reviews. The advisory uses the SAME ledger.
            spent, today = db.execute("""SELECT coalesce(sum(micros),0),
                coalesce(sum(case when at>=? then micros end),0) FROM reservations
                WHERE at>=? AND id IN (SELECT CAST(value AS INTEGER) FROM meta
                WHERE key LIKE 'draft-audit:%')""",(day,month)).fetchone()
            if (spent+amount>month_cap//4 or today+amount>cap//3
                    or total+amount+300000>month_cap or daily+amount+300000>cap):
                raise ValueError("Draft audit allocation exhausted")
        inserted = db.execute("INSERT INTO reservations(at,version,backfill,micros) VALUES(?,?,?,?)",
                              (now,row["id"],1-row["fresh"],amount))
        if audit_key:
            db.execute("INSERT INTO meta VALUES(?,?)",(audit_key,str(inserted.lastrowid)))
        if "review_turn" in row.keys():
            next_turn = (row["review_turn"] + 1) % len(REVIEW_TURNS)
            db.execute("INSERT OR REPLACE INTO meta VALUES('next-review-turn',?)", (str(next_turn),))
        return inserted.lastrowid


def reconcile_charge(db,ticket,reserved,used,model,input_tokens,output_tokens):
    rates = next((pair for name, pair in quality.review_model.CONSOLE_RATES.items()
                  if model == name or model.startswith(name + "-")), None)
    if (not rates or not 0 < used <= reserved or
            any(type(n) is not int or n < 0 for n in (input_tokens, output_tokens)) or
            input_tokens*rates[0] + output_tokens*rates[1] != used):
        raise ValueError("Console settlement does not match configured rates")
    with db:
        db.execute("BEGIN IMMEDIATE")
        key = f"console-metering:{ticket}"
        if db.execute("SELECT 1 FROM meta WHERE key=?",(key,)).fetchone():
            return False
        result = db.execute("UPDATE reservations SET micros=? WHERE id=? AND micros=?",(used,ticket,reserved))
        if result.rowcount!=1:
            raise ValueError("Console reservation changed before settlement")
        db.execute("INSERT INTO meta VALUES(?,?)",(key,json.dumps({"model":model,"reserved":reserved,
            "settled":used,"input_tokens":input_tokens,"output_tokens":output_tokens})))
        return True


def settle_for(root):
    def settle(*args):
        try:
            db = connect(root)
            try:
                reconcile_charge(db,*args)
            finally:
                db.close()
        except (ValueError,sqlite3.Error):
            # Keep the conservative reservation. Don't discard a good
            # independent review or resend a billed request over reconciliation.
            print("Console token receipt could not be reconciled; reservation retained",flush=True)
    return settle


def provider_incident(exc):
    return isinstance(exc, quality.review_model.ConsoleCredentialError) or bool(
        re.search(r"Model gateway HTTP (401|403|429|5\d\d)\b", str(exc)))


def claim_review(db, now):
    saved_turn = db.execute("SELECT value FROM meta WHERE key='next-review-turn'").fetchone()
    start = int(saved_turn[0]) if saved_turn else 0
    backfill_hold = db.execute("SELECT value FROM meta WHERE key='review-backfill-hold-until'").fetchone()
    for offset in range(len(REVIEW_TURNS)):
        turn = (start + offset) % len(REVIEW_TURNS)
        queue = REVIEW_TURNS[turn]
        if queue == "rereview":
            row = db.execute("""SELECT *, ? AS review_turn FROM versions WHERE active=1 AND review='revise'
                AND revision='validation_passed' AND defer_until<=?
                ORDER BY EXISTS(SELECT 1 FROM meta WHERE key='agent-revision:'||versions.id) DESC,
                revision_rank DESC,fresh DESC,seen DESC,pid LIMIT 1""", (turn,now)).fetchone()
            if row:
                db.execute("UPDATE versions SET revision='rereview_running',message=NULL WHERE id=?", (row["id"],))
                return row
        else:
            if queue == "backfill" and backfill_hold and int(backfill_hold[0]) > now:
                continue
            row = db.execute("""SELECT *, ? AS review_turn FROM versions WHERE active=1 AND review='queued'
                AND fresh=? AND defer_until<=? ORDER BY validation_date DESC,seen DESC,pid LIMIT 1""",
                (turn,int(queue=="fresh"),now)).fetchone()
            if row:
                db.execute("UPDATE versions SET review='running',message=NULL WHERE id=?", (row["id"],))
                return row
    return None


def claim(db, role, now, *, queue_commit=None):
    with db:
        db.execute("BEGIN IMMEDIATE")
        if role != "review" and queue_commit is not None:
            current = queue_source(db)
            if not current or current[0] != queue_commit:
                return None
        hold = db.execute("SELECT value FROM meta WHERE key=?", (role+"-hold-until",)).fetchone()
        if hold and int(hold[0]) > now:
            return None
        if role == "review":
            return claim_review(db, now)
        if role == "revision":
            row = db.execute("""SELECT * FROM versions WHERE active=1 AND review='revise'
                AND revision='repair_queued' AND defer_until<=?
                ORDER BY EXISTS(SELECT 1 FROM meta WHERE key='single-finding:'||versions.id) DESC,
                EXISTS(SELECT 1 FROM meta WHERE key='agent-revision:'||versions.id) DESC,
                revision_rank DESC,fresh DESC,seen DESC,pid LIMIT 1""",
                (now,)).fetchone()
            if row:
                db.execute("UPDATE versions SET revision='repair_running',message=NULL WHERE id=?",(row["id"],))
                return row
        if role == "validation":
            if db.execute("SELECT 1 FROM meta WHERE key='validation-cleanup-hold'").fetchone():
                return None
            row = db.execute("""SELECT * FROM versions WHERE active=1 AND review='revise'
                AND revision='awaiting_validation' AND defer_until<=?
                ORDER BY EXISTS(SELECT 1 FROM meta WHERE key='agent-revision:'||versions.id) DESC,
                revision_rank DESC,fresh DESC,validation_date DESC,seen DESC,pid LIMIT 1""",(now,)).fetchone()
            if row:
                db.execute("UPDATE versions SET revision='validation_running',message=NULL WHERE id=?",(row["id"],))
            return row
        row = db.execute("""SELECT * FROM versions WHERE active=1 AND revision='queued'
            AND review='revise' AND record IS NOT NULL AND defer_until<=?
            ORDER BY EXISTS(SELECT 1 FROM meta WHERE key='early-draft:'||versions.id) DESC,
            EXISTS(SELECT 1 FROM meta WHERE key='agent-revision:'||versions.id) DESC,
            (revision_rank>=30) DESC, fresh DESC,
            EXISTS(SELECT 1 FROM meta WHERE key='focused-edit:'||versions.id) DESC,
            revision_rank DESC,validation_date DESC,seen DESC,pid LIMIT 1""", (now,)).fetchone()
        if row:
            db.execute("UPDATE versions SET revision='running',message=NULL WHERE id=?",(row["id"],))
        return row


def candidate_path(root, row):
    parent = root/"candidates"/row["pid"]/row["id"]
    for _ in range(5):
        if not (parent/"repair"/"revision.json").is_file():
            break
        parent /= "repair"
    return parent/"draft.ipynb"


def agent_selected(db, row):
    return db.execute("SELECT 1 FROM meta WHERE key=?", ("agent-revision:"+row["id"],)).fetchone() is not None


def actionable_final(issues):
    """A distinct strategy for an executed draft with a concrete local correction."""
    if not 1 <= len(issues) <= 2:
        return False
    for item in issues:
        change = item["change"]
        # A conditional request for sources only applies if the corresponding
        # unsupported claim is kept. Preserve the complete finding for GLM/Sol.
        local = re.split(r"(?<=[.!?])\s+if (?:retaining|keeping)\b",change,maxsplit=1,flags=re.I)[0]
        if local != change and re.search(r"\b(?:remove|drop|omit)\b[^.]*\bunsupported\b",local,re.I):
            change = local
        if item["priority"] == "critical" or not re.search(
                r"\b(?:align|describe|correct|distinguish|simplify|clarify|label|remove|narrow|limit|"
                r"show (?:each |the )?computed|state|report|display|parse|summarize|rename|separate|adaptation|translation)\b",
                change,re.I):
            return False
        if (re.search(r"\b(?:attach|supply|provide|obtain|download|retrieve)\b",change,re.I)
                and not re.search(r"\bor (?:else |consistently )?(?:remove|label|describe|limit|narrow|drop|state)",change,re.I)):
            return False
    return True


def new_issue(issues, previous):
    if not previous or not actionable_final(issues):
        return False
    earlier={i for f in previous for i in f["cells"]}
    return bool(earlier) and all(f["cells"] and earlier.isdisjoint(f["cells"]) for f in issues)


def failure_hint(doc,detail):
    """Return a constrained symbol diagnostic, never external error text."""
    for i,cell in enumerate(doc["cells"]):
        for out in cell.get("outputs",[]):
            if out.get("output_type")!="error":
                continue
            if i!=detail["cell"] or out.get("ename")!=detail["type"]:
                return None
            patterns={
                "AttributeError":r"'(\w{1,60})' object has no attribute '(\w{1,60})'",
                "NameError":r"name '(\w{1,60})' is not defined",
                "KeyError":r"'([A-Za-z_][A-Za-z0-9_]{0,50})'",
                "TypeError":r"([.\w]{1,80})\(\) got an unexpected keyword argument '(\w{1,60})'",
            }
            text=str(out.get("evalue",""))
            if (detail["type"] in patterns and re.fullmatch(patterns[detail["type"]],text,re.ASCII)
                    and not quality.CREDENTIAL.search(text)):
                return text
            return None


def regression_hint(path,row):
    folder=path.parent
    report=release.load(folder/"validation.json")
    detail=report["notebook_error"]
    draft=validation.read(path,quality.MAX_NOTEBOOK)
    if (report["version"]!=row["id"] or report["status"]!="validation_failed"
            or report["draft_sha256"]!=val_digest(draft) or folder.name!="repair"
            or detail["cell"] not in release.load(folder/"revision.json")["edited_cells"]):
        return None
    old=release.load(folder.parent/"validation.json")
    prior=validation.read(folder.parent/"draft.ipynb",quality.MAX_NOTEBOOK)
    if (old["status"]!="validation_passed" or old["version"]!=row["id"]
            or old["draft_sha256"]!=val_digest(prior)):
        return None
    cells=validation.cells(validation.notebook(draft))
    if cells[detail["cell"]]==validation.cells(validation.notebook(prior))[detail["cell"]]:
        return None
    attempts=sorted(folder.glob("colab-*/attempt.json"),key=lambda p:p.stat().st_mtime)
    if not attempts:
        return None
    last=release.load(attempts[-1])
    if (last.get("phase")!="finished" or last.get("failure")!="BadExecution"
            or last.get("draft_sha256")!=report["draft_sha256"]):
        return None
    doc=validation.notebook(validation.read(attempts[-1].parent/"candidate_output.ipynb"))
    return failure_hint(doc,detail) if validation.cells(doc)==cells else None


def recover_regression(db,root,now,checked):
    rows=db.execute("""SELECT * FROM versions WHERE active=1 AND review='revise'
        AND revision='validation_failed' AND defer_until<=? AND record IS NOT NULL
        AND NOT EXISTS(SELECT 1 FROM meta WHERE key='regression:'||versions.id)
        ORDER BY seen DESC,pid""",(now,)).fetchall()
    for row in rows:
        if paid_rereviews(db,row) >= MAX_REREVIEWS:
            continue
        path=candidate_path(root,row)
        if path in checked or not re.fullmatch(r"Notebook cell \d+: (AttributeError|NameError|KeyError|TypeError)",row["message"] or ""):
            continue
        checked.add(path)
        depth=len(path.parent.relative_to(root/"candidates"/row["pid"]/row["id"]).parts)
        if depth not in (2,3,4) or (path.parent/"repair").exists() or (path.parent/"release").exists():
            continue
        try:
            if not regression_hint(path,row):
                continue
        except (KeyError,IndexError,ValueError,OSError,TypeError,validation.RuntimeProblem):
            continue
        with db:
            changed=db.execute("""UPDATE versions SET revision='repair_queued',message=NULL
                WHERE active=1 AND id=? AND review='revise' AND revision='validation_failed'
                AND message=? AND defer_until<=?""",(row["id"],row["message"],now))
            if changed.rowcount:
                db.execute("INSERT INTO meta VALUES(?,?)",("regression:"+row["id"],str(depth)))
                print("Regression repair queued",row["pid"],flush=True)
                return True
    return False


def focused_retry(db, root, now, checked):
    """Use spare capacity for a single bounded, verified repair. Never reset attempts."""
    if db.execute("""SELECT 1 FROM versions WHERE active=1 AND revision IN
            ('queued','running','repair_queued','repair_running','awaiting_validation',
             'validation_passed')""").fetchone():
        return False
    if db.execute("""SELECT 1 FROM meta WHERE
            (key IN ('review-hold-until','revision-hold-until','validation-hold-until') AND CAST(value AS INTEGER)>?)
            OR key='validation-cleanup-hold'""",(now,)).fetchone():
        return False
    if recover_regression(db,root,now,checked):
        return True
    rows=db.execute("""SELECT * FROM versions WHERE active=1 AND review='revise'
        AND revision='rereview_attention' AND defer_until<=? AND record IS NOT NULL
        AND message='Independent review did not pass; retain existing publication'
        ORDER BY seen DESC,revision_rank DESC,pid""",(now,)).fetchall()
    # A newly supplied packet can resolve a review without a new edit or runtime.
    rows.sort(key=lambda r: (not (root/"paper-evidence"/r["pid"]/(r["id"]+".json")).is_file(),
                             not (root/"candidates"/r["pid"]/r["id"]/"repair"/"repair"/"repair"/"revision.json").is_file()))
    scanned = 0
    for row in rows:
        if scanned >= 5 or STOP.is_set():
            break
        if paid_rereviews(db,row) >= MAX_REREVIEWS:
            continue
        folder=candidate_path(root,row).parent
        proof=root/"paper-evidence"/row["pid"]/(row["id"]+".json")
        token=(row["id"],folder,proof.exists())
        if token in checked:
            continue
        depth=len(folder.relative_to(root/"candidates"/row["pid"]/row["id"]).parts)
        final=depth>=2
        spent=depth>=4 or bool(db.execute("SELECT 1 FROM meta WHERE key=?",("regression:"+row["id"],)).fetchone())
        marker=("new-issue:" if depth>=3 else "evidence-edit:" if final else "focused-retry:")+row["id"]
        spent=spent or bool(db.execute("SELECT 1 FROM meta WHERE key=?",(marker,)).fetchone())
        if ((folder/"repair").exists() or (folder/"release").exists() or (spent and not proof.exists())):
            checked.add(token)
            continue
        scanned += 1
        try:
            report=release.load(folder/"validation.json")
            if report.get("version")!=row["id"] or report.get("status")!="validation_passed":
                checked.add(token)
                continue
            path=Path(row["record"])
            entry,original,preview=quality.source(release.load(path)["source_commit"],row["pid"])
            before=records.load_record(path,row["pid"],original)
            paper=publication_evidence(root,row,entry,original)
            if paper and not db.execute("SELECT 1 FROM meta WHERE key=?",("evidence-review:"+row["id"],)).fetchone():
                last=prior_candidate_findings(folder,row["pid"],entry,original,preview,before,record_only=True)
                if isinstance(last,dict) and last.get("evidence_sha256") is None:
                    with db:
                        change=db.execute("""UPDATE versions SET revision='validation_passed',message=NULL
                            WHERE id=? AND active=1 AND revision='rereview_attention' AND review='revise'
                            AND record=? AND message=? AND defer_until<=?""",
                            (row["id"],row["record"],row["message"],now))
                        if change.rowcount:
                            db.execute("INSERT INTO meta VALUES(?,?)",("evidence-review:"+row["id"],val_digest(paper.encode())))
                            print("New primary evidence queued",row["pid"],flush=True)
                            return True
                    continue
            if spent:
                checked.add(token)
                continue
            issues=prior_candidate_findings(folder,row["pid"],entry,original,preview,before)
            if not 1<=len(issues)<=2 or any(i["priority"]=="critical" for i in issues):
                checked.add(token)
                continue
            if final and not actionable_final(issues):
                checked.add(token)
                continue
            if depth==3:
                previous=prior_candidate_findings(folder.parent,row["pid"],entry,original,preview,before)
                if not new_issue(issues,previous):
                    checked.add(token)
                    continue
            quality.stages.mandatory_input(issues,paper)
        except (ValueError,OSError,KeyError,TypeError,subprocess.SubprocessError) as exc:
            print("Focused retry skipped",row["pid"],type(exc).__name__,flush=True)
            checked.add(token)
            continue
        with db:
            changed=db.execute("""UPDATE versions SET revision='repair_queued',message=NULL
                WHERE id=? AND active=1 AND revision='rereview_attention' AND review='revise'
                AND record=? AND message=? AND defer_until<=?""",
                (row["id"],row["record"],row["message"],now))
            if changed.rowcount:
                db.execute("INSERT INTO meta VALUES(?,?)",(marker,str(now)))
                print(marker.split(":")[0],"queued",row["pid"],len(issues),flush=True)
                return True
    return False


def repair_available(db, root, row, folder):
    base = root/"candidates"/row["pid"]/row["id"]
    attempt = len(folder.relative_to(base).parts)
    if attempt < 2:
        return True
    if db is None or attempt >= 5:
        return False
    mark=db.execute("SELECT value FROM meta WHERE key=?",("regression:"+row["id"],)).fetchone()
    if mark:
        return str(attempt)==str(mark[0])
    if attempt==4:
        return False
    marker = "new-issue:" if attempt == 3 else "evidence-edit:"
    return db.execute("SELECT 1 FROM meta WHERE key=?",(marker+row["id"],)).fetchone() is not None


def defer_disconnected_revision(db, row, reason, now):
    pending = row["revision"]
    running = "repair_running" if pending == "repair_queued" else "running"
    with db:
        db.execute("""INSERT INTO meta VALUES('revision-hold-until',?)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value
            WHERE CAST(meta.value AS INTEGER)<CAST(excluded.value AS INTEGER)""",
            (str(now+REVISION_GATE_SECONDS),))
        db.execute("""UPDATE versions SET revision=?, message=?
            WHERE id=? AND active=1 AND review='revise' AND revision=?""",
            (pending, reason, row["id"], running))


def recover(db, root, role):
    # A crash does not implicitly authorize a second charged request. Preserve
    # any durable candidate and require reconciliation for uncertain attempts.
    with db:
        if role in ("review","revision"):
            state = "rereview_running" if role=="review" else "repair_running"
            for row in db.execute("SELECT * FROM versions WHERE revision=?",(state,)).fetchall():
                parent = candidate_path(root,row).parent
                if role=="review" and (parent/"release"/"release.json").is_file():
                    outcome = "release_ready"
                elif role=="revision" and parent.name=="repair" and not (parent/"validation.json").exists():
                    outcome = "awaiting_validation"
                else:
                    outcome = "rereview_attention" if role=="review" else "repair_attention"
                db.execute("UPDATE versions SET revision=?,message=? WHERE id=?",
                           (outcome,"Interrupted; inspect stored revision evidence",row["id"]))
        for row in db.execute(f"SELECT * FROM versions WHERE {role}='running'").fetchall():
            state = "awaiting_validation" if role=="revision" and candidate_path(root,row).is_file() else "attention"
            db.execute(f"UPDATE versions SET {role}=?,message='Interrupted; inspect existing artifacts' WHERE id=?",(state,row["id"]))


def stage_failure(db, row, exc, now):
    """One delayed, local-only retry for a known format error, never a paid retry."""
    repair = row["revision"] == "repair_queued"
    state = "needs_evidence"
    until = 0
    with db:
        db.execute("BEGIN IMMEDIATE")
        if isinstance(exc, quality.stages.StageFailure):
            key = f"local-stage-retry:{row['id']}:{int(repair)}"
            inserted = db.execute("INSERT OR IGNORE INTO meta VALUES(?,?)", (key,str(now)))
            if inserted.rowcount:
                state, until = ("repair_queued" if repair else "queued"), now+300
            else:
                state = "repair_attention" if repair else "attention"
        db.execute("UPDATE versions SET revision=?,defer_until=?,message=? WHERE id=?",
                   (state,until,str(exc)[:240],row["id"]))
    return state


def validation_terminal(db, row_id, status, reason):
    with db:
        db.execute("UPDATE versions SET revision=?,defer_until=0,message=? WHERE id=?",
                   (status,reason,row_id))


def recover_validation(db, root, cli):
    """Release exact owned sessions and never rerun an interrupted execution."""
    hold = False
    for row in db.execute("SELECT * FROM versions WHERE revision IN ('validation_running','validation_attention')").fetchall():
        parent = candidate_path(root,row).parent
        for path in parent.glob("colab-*/attempt.json"):
            attempt = json.loads(validation.read(path,16_000))
            if attempt.get("phase") in {"allocation_requested","executing","cleanup_unconfirmed"}:
                try:
                    validation.stop_owned(cli,attempt["session"],path.parent,validation.environment(path.parent))
                except (validation.RuntimeProblem,OSError):
                    hold = True
                    continue
                attempt.update(phase="finished",failure="Interrupted",finished_at=validation.stamp())
                validation.durable_json(path,attempt)
        if row["revision"] == "validation_running":
            summary = parent/"validation.json"
            if summary.is_file():
                final = json.loads(validation.read(summary,64000))
                if final.get("status") in {"validation_passed","validation_failed","validation_attention","validation_blocked","repair_queued"}:
                    validation_terminal(db,row["id"],final["status"],final.get("reason"))
                    continue
            validation_terminal(db,row["id"],"validation_attention","Interrupted Colab validation; inspect owned run before retrying")
    with db:
        if hold:
            db.execute("INSERT OR REPLACE INTO meta VALUES('validation-cleanup-hold','1')")
        else:
            db.execute("DELETE FROM meta WHERE key='validation-cleanup-hold'")


def reserve_validation(db, daily_limit, hardware, now):
    from colab_allocation import AllocationWait
    if not daily_limit:
        return
    day = utc_periods(now)[0]
    with db:
        db.execute("BEGIN IMMEDIATE")
        settings = dict(db.execute("SELECT key,value FROM meta WHERE key LIKE 'validation-perday-%'"))
        if int(settings.get("validation-perday-date","0")) != day:
            settings = {}
        count = int(settings.get("validation-perday-count","0"))
        t4 = int(settings.get("validation-perday-t4","0"))
        if count >= daily_limit:
            raise AllocationWait("Daily Colab allocation limit reached")
        if hardware == "T4" and t4 >= max(1,daily_limit//2):
            raise AllocationWait("Daily T4 allocation limit reached")
        db.executemany("INSERT OR REPLACE INTO meta VALUES(?,?)",(
            ("validation-perday-date",str(day)),("validation-perday-count",str(count+1)),
            ("validation-perday-t4",str(t4+(hardware=="T4")))))


def pause_validation(db, row_id, reason, now):
    # Capacity wait did not submit any code. A definite provider refusal may
    # defer the draft, but hours of refusal cannot create an endless retry loop.
    daily = reason in {"Daily Colab allocation limit reached","Daily T4 allocation limit reached"}
    full = reason in {"The two Colab runtime slots are occupied","Another Colab runtime allocation is in progress",
                      "Colab CLI session output was not recognized"}
    hold_until = utc_periods(now)[0]+86400 if daily else now+(60 if full else VALIDATION_WAIT_SECONDS)
    with db:
        db.execute("""UPDATE versions SET revision='awaiting_validation',defer_until=?,message=?
                     WHERE id=?""",(hold_until,reason,row_id))
        if reason != "Daily T4 allocation limit reached":
            db.execute("INSERT OR REPLACE INTO meta VALUES('validation-hold-until',?)",(str(hold_until),))


def remove_legacy_validation_gate(db):
    """Only clear holds imposed by our former optional daily defaults."""
    with db:
        old = db.execute("""SELECT MAX(defer_until) FROM versions WHERE revision='awaiting_validation'
            AND message='Daily Colab allocation limit reached'""").fetchone()[0]
        if old:
            db.execute("DELETE FROM meta WHERE key='validation-hold-until' AND value=?",(str(old),))
        db.execute("""UPDATE versions SET defer_until=0,message=NULL WHERE revision='awaiting_validation'
            AND message IN ('Daily Colab allocation limit reached','Daily T4 allocation limit reached')""")


def legacy_unavailable_attempts(folder, row):
    report = release.load(folder/"validation.json")
    digest = validation.sha(validation.read(folder/"draft.ipynb", quality.MAX_NOTEBOOK))
    if (report.get("version") != row["id"] or report.get("public_id") != row["pid"]
            or report.get("draft_sha256") != digest or report.get("status") != "validation_attention"
            or report.get("reason") != LEGACY_ALLOCATION_FAILURE):
        return 0
    attempts = []
    for path in folder.glob("colab-*/attempt.json"):
        attempt = release.load(path, 16_000)
        if attempt.get("draft_sha256") == digest:
            attempts.append((path.parent, attempt))
    if not attempts:
        return 0
    attempts.sort(key=lambda pair: pair[1]["started_at"])
    if (attempts[-1][1]["finished_at"] > report["finished_at"]
            or any(attempt.get("phase") != "finished" for _, attempt in attempts)):
        return 0

    unavailable = []
    for path, attempt in attempts:
        session = attempt.get("session", "")
        unavailable.append(
            attempt.get("failure") == "RuntimeProblem"
            and attempt.get("runtime") in report["required_runtimes"]
            and validation.SAFE_SESSION.fullmatch(session) is not None
            and "cli_exit_code" not in attempt
            and not any((path/name).exists() for name in
                        ("status.log", "exec.log", "history.log", "cells.jsonl", "candidate_output.ipynb"))
            and validation.provider_unavailable(validation.read(path/"new.log", 64_000).decode(errors="replace"))
            and validation.stop_confirmed(validation.read(path/"stop.log", 64_000).decode(errors="replace"), session)
        )
    return sum(unavailable) if unavailable[-1] else 0


def recover_legacy_unavailable_allocations(db, root):
    rows = db.execute("""SELECT * FROM versions WHERE active=1 AND review='revise'
                     AND revision='validation_attention' AND message=?""", (LEGACY_ALLOCATION_FAILURE,)).fetchall()
    for row in rows:
        marker = "validation-legacy-unavailable-recovered:"+row["id"]
        key = "validation-provider-refusals:"+row["id"]
        try:
            count = legacy_unavailable_attempts(candidate_path(root, row).parent, row)
        except (validation.RuntimeProblem, OSError, ValueError, KeyError, TypeError, AttributeError):
            continue
        if not count:
            continue
        with db:
            db.execute("BEGIN IMMEDIATE")
            recovered = db.execute("SELECT value FROM meta WHERE key=?", (marker,)).fetchone()
            if recovered and recovered[0] != OPERATOR_503_BACKFILL:
                continue
            carried = db.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
            previous = int(carried[0]) if carried else 0
            if recovered:
                # This backfill populated the ledger from these same saved
                # attempts. Recover only when a subsequent 503 adds evidence.
                if not carried or count <= previous:
                    continue
            else:
                count += previous
            if count >= MAX_VALIDATION_PROVIDER_REFUSALS:
                continue
            changed = db.execute("""UPDATE versions SET revision='awaiting_validation',defer_until=0,message=?
                WHERE id=? AND active=1 AND review='revise' AND revision='validation_attention' AND message=?""",
                (validation.PROVIDER_UNAVAILABLE, row["id"], LEGACY_ALLOCATION_FAILURE)).rowcount
            if changed:
                db.execute("INSERT OR REPLACE INTO meta VALUES(?,?)", (key, str(count)))
                if not recovered:
                    db.execute("INSERT INTO meta VALUES(?,?)", (marker, "1"))


def recover_known_file_failure(db,root):
    # Backfill one proven legacy failure using the original error output.
    pid = "p-6cd66ecb2c73a2bb32cdaff64b1a74d5"
    row = db.execute("""SELECT * FROM versions WHERE active=1 AND pid=?
        AND revision='validation_failed' AND message='Notebook cell 23: FileNotFoundError'""",(pid,)).fetchone()
    if not row:
        return
    target = candidate_path(root,row)
    if target.parent.name=="repair" or (target.parent/"repair").exists():
        return
    path = target.parent/"validation.json"
    report = release.load(path)
    if report.get("status")!="validation_failed" or report.get("draft_sha256")!=val_digest(target.read_bytes()):
        return
    for stored in target.parent.glob("colab-*/candidate_output.ipynb"):
        try:
            validation.output_counts(validation.notebook(validation.read(stored)))
        except validation.BadExecution as exc:
            if (exc.cell,exc.error,exc.evidence) != (23,"FileNotFoundError","family_archetype_proportions.png"):
                continue
            report["notebook_error"] = {"cell":exc.cell,"type":exc.error,"file":exc.evidence}
            validation.durable_json(path,report)
            validation_terminal(db,row["id"],"repair_queued","Confirmed figure is read before its generating cell")
            return


def recover_rscript_failures(db, root):
    """Recover the one repair allowance for confirmed legacy nobs failures."""
    rows = db.execute("""SELECT * FROM versions
        WHERE active=1 AND review='revise' AND record IS NOT NULL
        AND revision='validation_failed' AND message LIKE 'Notebook cell %: RuntimeError'""").fetchall()
    for row in rows:
        target = candidate_path(root, row)
        if target.parent.name == "repair" or (target.parent/"repair").exists():
            continue
        try:
            path = target.parent/"validation.json"
            report = release.load(path)
            draft = validation.read(target, quality.MAX_NOTEBOOK)
            if (not isinstance(report, dict) or report.get("version") != row["id"] or report.get("public_id") != row["pid"]
                    or report.get("status") != "validation_failed" or report.get("draft_sha256") != val_digest(draft)):
                continue
            recorded = report.get("notebook_error")
            if not isinstance(recorded, dict):
                continue
            for evidence in target.parent.glob("colab-*/attempt.json"):
                try:
                    attempt = release.load(evidence)
                    if (not isinstance(attempt, dict) or attempt.get("phase") != "finished" or attempt.get("failure") != "BadExecution"
                            or attempt.get("draft_sha256") != report["draft_sha256"]
                            or not report["started_at"] <= attempt["finished_at"] <= report["finished_at"]
                            or attempt.get("runtime") not in {"CPU", "T4"}
                            or type(attempt.get("cli_exit_code")) is not int):
                        continue
                    output = validation.read(evidence.parent/"candidate_output.ipynb")
                    history = validation.read(evidence.parent/"cells.jsonl")
                    validation.verify_output(draft, output, history, attempt["runtime"], attempt["cli_exit_code"])
                except validation.BadExecution as exc:
                    if (exc.diagnostic != validation.R_NOBS_DIAGNOSTIC
                            or recorded.get("cell") != exc.cell or recorded.get("type") != exc.error):
                        continue
                    report["notebook_error"] = exc.record()
                    validation.durable_json(path, report)
                    with db:
                        db.execute("""UPDATE versions SET revision='repair_queued', defer_until=0, message=?
                            WHERE id=? AND active=1 AND revision='validation_failed'""", (exc.diagnostic, row["id"]))
                    break
                except (OSError, ValueError, KeyError, TypeError, validation.RuntimeProblem):
                    continue
        except (OSError, ValueError, TypeError, validation.RuntimeProblem):
            continue


def temporary_http_error(doc, index):
    for i,cell in enumerate(doc["cells"]):
        for output in cell.get("outputs",[]):
            if output.get("output_type")=="error":
                return (i==index and output.get("ename")=="HTTPError" and bool(re.match(
                    r"^(?:HTTP Error (?:503|504):|(?:503|504) Server Error:)",str(output.get("evalue","")))))
    return False


def retry_temporary_http(db,root,now,seen):
    """Idle validation only. A confirmed server error may use one fresh runtime."""
    if db.execute("""SELECT 1 FROM meta WHERE key='validation-cleanup-hold'
            OR (key IN ('validation-hold-until','review-hold-until') AND CAST(value AS INTEGER)>?)
            OR (key LIKE 'retry-http5xx:%' AND CAST(value AS INTEGER)>?)""",(now,now-900)).fetchone():
        return False
    if db.execute("""SELECT 1 FROM versions WHERE active AND revision IN
            ('awaiting_validation','validation_running','validation_passed')""").fetchone():
        return False
    rows=db.execute("""SELECT * FROM versions WHERE active=1 AND review='revise'
        AND revision='validation_failed' AND message LIKE 'Notebook cell %: HTTPError'
        AND defer_until<=? AND NOT EXISTS(SELECT 1 FROM meta WHERE key='retry-http5xx:'||versions.id)
        ORDER BY seen DESC,revision_rank DESC,pid""",(now,)).fetchall()
    for row in rows:
        if STOP.is_set():
            break
        path=candidate_path(root,row)
        if path in seen:
            continue
        try:
            report=release.load(path.parent/"validation.json")
            if datetime.fromisoformat(report["finished_at"]).timestamp()>now-900:
                continue
            seen.add(path)
            draft=validation.read(path,quality.MAX_NOTEBOOK)
            detail=report["notebook_error"]
            if (report["version"]!=row["id"] or report["status"]!="validation_failed"
                    or report["draft_sha256"]!=val_digest(draft) or detail["type"]!="HTTPError"):
                continue
            attempts=sorted(path.parent.glob("colab-*/attempt.json"),key=lambda p:p.stat().st_mtime)
            if not attempts:
                continue
            last=release.load(attempts[-1])
            if (last.get("phase")!="finished" or last.get("failure")!="BadExecution"
                    or last.get("draft_sha256")!=report["draft_sha256"]):
                continue
            output=validation.notebook(validation.read(attempts[-1].parent/"candidate_output.ipynb"))
            if (validation.cells(output)!=validation.cells(validation.notebook(draft))
                    or not temporary_http_error(output,detail["cell"])):
                continue
        except (KeyError,TypeError,ValueError,OSError,validation.RuntimeProblem,validation.ManualValidation):
            seen.add(path)
            continue
        with db:
            changed=db.execute("""UPDATE versions SET revision='awaiting_validation',message=NULL
                WHERE id=? AND active=1 AND review='revise' AND revision='validation_failed'
                AND message=? AND defer_until<=?""",(row["id"],row["message"],now))
            if changed.rowcount:
                db.execute("INSERT INTO meta VALUES(?,?)",("retry-http5xx:"+row["id"],str(now)))
                print("Transient download retry",row["pid"],flush=True)
                return True
    return False


def validation_one(db, root, row, args):
    from colab_allocation import AllocationUncertain, AllocationWait, admission
    target = candidate_path(root,row)
    report = {"version":row["id"],"public_id":row["pid"],"runtimes":{},"started_at":validation.stamp()}
    def current():
        active = db.execute("SELECT active FROM versions WHERE id=?",(row["id"],)).fetchone()
        if not active or not active[0]:
            return False
        notebook = f"notebooks/{row['pid']}.ipynb"
        preview = f"assets/previews/{row['pid']}.png"
        entries = {}
        for line in quality.git("ls-tree","origin/main","--",notebook,preview).decode().splitlines():
            info,path = line.split("\t",1)
            entries[path] = info.split()[2]
        return entries.get(notebook) == row["notebook_blob"] and entries.get(preview) == row["preview_blob"]
    try:
        meta = json.loads(validation.read(target.parent/"revision.json",64000))
        draft = validation.read(target,quality.MAX_NOTEBOOK)
        if (meta.get("public_id") != row["pid"] or meta.get("draft_sha256") != validation.sha(draft)
                or meta.get("review_record") != row["record"]):
            raise validation.ManualValidation("Draft identity does not match its queued review")
        entry,original,_ = quality.source(meta["source_commit"],row["pid"])
        before = records.load_record(Path(row["record"]),row["pid"],original)
        if (meta.get("original_sha256") != validation.sha(original)
                or before["source_commit"] != meta["source_commit"] or before["result"]["decision"] != "revise"
                or not current()):
            raise validation.ManualValidation("Draft source is no longer the active reviewed notebook")
        runtimes = validation.RUNTIMES.get(entry.get("compute"))
        if not runtimes:
            raise validation.ManualValidation("Original validation hardware is unknown")
        report.update(draft_sha256=validation.sha(draft),source_commit=meta["source_commit"],
                      review_record=row["record"],required_runtimes=runtimes,
                      changed_cells=validation.eligible(original,draft),unresolved_findings=meta.get("unresolved_findings"),
                      original_outputs=validation.output_counts(validation.notebook(original)))
        if meta.get("unresolved_findings") and not any(target.parent.glob("colab-*/attempt.json")):
            if not repair_available(db,root,row,target.parent):
                raise validation.ManualValidation("Local findings still open after the final repair")
            reason = "Legacy draft needs local repair before Colab allocation"
            report.update(status="repair_queued",preflight_only=True,reason=reason,finished_at=validation.stamp())
            validation.durable_json(target.parent/"validation.json",report)
            validation_terminal(db,row["id"],"repair_queued",reason)
            return "repair_queued"
        for hardware in runtimes:
            if STOP.is_set():
                raise AllocationWait("Validation stopped safely before starting the next runtime")
            # If CPU passed and the T4 allocation was deferred, reuse only
            # saved evidence matching these exact draft bytes and hardware.
            previous = None
            for attempt_path in sorted(target.parent.glob("colab-*/attempt.json"),reverse=True):
                saved = json.loads(validation.read(attempt_path,16000))
                if (saved.get("phase") == "finished" and saved.get("runtime") == hardware and saved.get("failure") is None
                        and saved.get("draft_sha256") == report["draft_sha256"] and "executed_sha256" in saved):
                    out = validation.read(attempt_path.parent/"candidate_output.ipynb")
                    if validation.sha(out) != saved["executed_sha256"]:
                        raise validation.RuntimeProblem("Previous Colab output failed its digest check")
                    previous = {k:saved[k] for k in ("executed_code_cells","outputs","executed_sha256")}
                    previous["attempt"] = attempt_path.parent.name
                    break
            if previous:
                report["runtimes"][hardware] = previous
                continue
            if hardware == "T4" and not args.validation_t4:
                raise validation.ManualValidation("T4 execution is not enabled on this worker")
            key = "validation-provider-refusals:"+row["id"]
            rejected = db.execute("SELECT value FROM meta WHERE key=?",(key,)).fetchone()
            if rejected and int(rejected[0]) >= MAX_VALIDATION_PROVIDER_REFUSALS:
                raise validation.RuntimeProblem("Colab could not allocate a runtime for this draft after three attempts; evidence retained")
            folder = target.parent/("colab-"+uuid.uuid4().hex[:24])
            folder.mkdir(mode=0o700)
            try:
                result = validation.run_runtime(args.colab,hardware,draft,folder,admission,
                    lambda hw: reserve_validation(db,args.validation_daily,hw,int(time.time())),current)
            except AllocationWait as exc:
                if str(exc) in (validation.PROVIDER_REFUSED, validation.PROVIDER_UNAVAILABLE):
                    with db:
                        db.execute("INSERT OR REPLACE INTO meta VALUES(?,?)",(key,str(1+(int(rejected[0]) if rejected else 0))))
                # A capacity/budget wait leaves no evidence to inspect if no
                # new call was sent. Retain actual allocation refusal logs.
                if not (folder/"new.log").exists():
                    shutil.rmtree(folder)
                raise
            report["runtimes"][hardware] = {**result,"attempt":folder.name}
        state, reason = "validation_passed", "All required Colab runtimes executed; scientific review still required"
        if any(report["original_outputs"][k] and not result["outputs"][k]
               for result in report["runtimes"].values() for k in ("images","tables")):
            state, reason = "validation_attention", "Execution completed, but a previously saved image or table output is missing"
    except AllocationWait as exc:
        reason = str(exc)
        if reason == "Validation stopped safely before starting the next runtime":
            with db:
                db.execute("UPDATE versions SET revision='awaiting_validation' WHERE id=?",(row["id"],))
        else:
            pause_validation(db,row["id"],reason,int(time.time()))
        return "awaiting_validation"
    except validation.ManualValidation as exc:
        state,reason = "validation_blocked",str(exc)
    except validation.BadExecution as exc:
        report["notebook_error"] = exc.record()
        repairable = exc.cell is not None and (exc.diagnostic == validation.R_NOBS_DIAGNOSTIC or exc.error in {
            "FileNotFoundError","NameError","KeyError","TypeError","AttributeError","ValueError","IndexError",
            "AssertionError","UnboundLocalError","ZeroDivisionError"})
        state,reason = ("repair_queued" if repair_available(db,root,row,target.parent) and repairable else "validation_failed"),str(exc)
    except (validation.RuntimeProblem,AllocationUncertain) as exc:
        state,reason = "validation_attention",str(exc)
        if "cleanup is unconfirmed" in reason:
            with db:
                db.execute("INSERT OR REPLACE INTO meta VALUES('validation-cleanup-hold','1')")
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as exc:
        state,reason = "validation_attention",f"Colab validation input or evidence unavailable ({type(exc).__name__})"
    report.update(status=state,reason=reason,finished_at=validation.stamp())
    if target.parent.is_dir():
        validation.durable_json(target.parent/"validation.json",report)
    validation_terminal(db,row["id"],state,reason)
    print("validation",row["pid"],state,reason,flush=True)
    return state


def prior_candidate_findings(folder, pid, entry, original, old_preview, before, *, record_only=False):
    report = release.load(folder/"validation.json")
    if report.get("preflight_only") and folder.name == "repair":
        return prior_candidate_findings(folder.parent,pid,entry,original,old_preview,before)
    if report.get("status") != "validation_passed":
        return []
    commit = before["source_commit"]
    _,_,_,_,output,_,_,_ = release.gather(folder,pid,entry,original,old_preview,before,commit)
    identity = {"public_id":pid,"notebook_sha256":val_digest(output)}
    cache_marker = folder/"rereview-cache.json"
    cache_name = release.load(cache_marker)["directory"] if cache_marker.is_file() else "rereview-v2"
    if not re.fullmatch(r"rereview-v2(?:-[a-f0-9]{64})?", cache_name):
        raise ValueError("Unexpected independent review cache")
    path = records.record_path(folder/cache_name,identity,cache=True)
    if not path.is_file() and not cache_marker.is_file():
        path = records.record_path(folder/"rereview",identity,cache=True)
    prior = records.load_record(path,pid,output)
    if (prior["source_commit"] != commit or prior["parent_sha256"] != val_digest(original)
            or prior["model"] != before["model"] or prior["result"]["decision"] not in ({"revise","insufficient_evidence"} if record_only else {"revise"})):
        raise ValueError("Prior re-review does not match the source of this repair")
    return prior if record_only else prior["result"]["findings"]


def publication_evidence(root, row, entry, original):
    """Read permitted, version-bound primary evidence prepared on the owner host."""
    path = root/"paper-evidence"/row["pid"]/(row["id"]+".json")
    if not path.exists():
        return None
    if path.is_symlink() or path.stat().st_uid != os.getuid() or path.stat().st_mode & 0o077:
        raise ValueError("Primary evidence must be an owner-only local file")
    packet = release.load(path, 16_000)
    if (not isinstance(packet, dict) or set(packet) != {"public_id", "doi", "original_sha256", "items"}
            or packet["public_id"] != row["pid"] or not entry.get("doi")
            or packet["doi"] != entry["doi"] or packet["original_sha256"] != records.digest(original)):
        raise ValueError("Primary evidence belongs to a different published version")
    items = packet["items"]
    if not isinstance(items, list) or not 1 <= len(items) <= 12:
        raise ValueError("Supply between one and twelve primary evidence locators")
    for item in items:
        if (not isinstance(item, dict) or set(item) != {"url", "locator", "permission", "summary"}
                or any(not isinstance(v, str) or not v.strip() for v in item.values())):
            raise ValueError("Primary evidence requires a URL, locator, permission, and summary")
        url = urlsplit(item["url"])
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError("Primary evidence requires a public HTTPS source")
    evidence = json.dumps(items, ensure_ascii=False, sort_keys=True)
    if quality.CREDENTIAL.search(evidence):
        raise ValueError("Primary evidence contains possible credentials")
    return evidence


def rereview_cache(folder, paper, scope=None):
    # A new output-evidence packet needs a distinct cache even when the
    # executed candidate and paper evidence remain the same.
    inputs = {"paper":paper,"output_evidence":7}
    if scope is not None:
        inputs["scope_proposal"] = scope
    identity = json.dumps(inputs,sort_keys=True)
    return folder/("rereview-v2-" + records.digest(identity.encode()))


def prior_rejection(root,row,after):
    base = root/"candidates"/row["pid"]/row["id"]
    for path in sorted(base.glob("**/rereview*/reviews/records/*/*.json")):
        prior = release.load(path)
        if (prior["result"]["decision"] == "revise"
                and prior["notebook_sha256"] != after["notebook_sha256"]
                and all(prior[k] == after[k] for k in ("model","source_commit","public_id","parent_sha256","rubric"))):
            return path
    return None


def rereview_one(db,root,row,args):
    target = candidate_path(root,row)
    folder = target.parent
    metadata = release.load(folder/"revision.json")
    commit = metadata["source_commit"]
    entry,original,old_preview = quality.source(commit,row["pid"])
    before_path = Path(row["record"])
    before = records.load_record(before_path,row["pid"],original)
    draft,report,hw,runs,output,index,preview,cell = release.gather(folder,row["pid"],entry,original,old_preview,before,commit)
    if report.get("version") != row["id"] or metadata["draft_sha256"] != val_digest(draft):
        raise ValueError("The executed draft is not the current queued version")
    prior_folder=folder.parent
    if db.execute("SELECT 1 FROM meta WHERE key=?",("regression:"+row["id"],)).fetchone():
        prior_folder=folder.parent.parent
    repair_findings = prior_candidate_findings(prior_folder,row["pid"],entry,original,old_preview,before) if folder.name=="repair" else []
    paper = publication_evidence(root,row,entry,original)
    scope = metadata.get("scope_proposal")
    if scope is not None:
        scope = quality.revision_loop.scope_text(scope)
        entry = {**entry, "demonstration": scope}
    cache = rereview_cache(folder,paper,scope)
    cache.mkdir(mode=0o700,exist_ok=True)
    preview_file = cache/"preview.png"
    preview_file.write_bytes(preview)
    # One paid reservation, same UTC daily/monthly budget. The historical
    # first-review sub-budget does not block completing an in-progress release.
    def take_budget(amount):
        other = connect(root)
        try:
            return reserve(other,{**row,"fresh":1},amount,args.day,args.month,args.backfill,int(time.time()),rereview=True)
        finally:
            other.close()
    receipt = {"claim":("Fresh owned Colab runtimes ran the notebook from the beginning. Exact code cells, ordered "
        "events and error-free outputs were verified; this is not a scientific pass."),
        "runtime_code_cell_counts":{key:report["runtimes"][key]["executed_code_cells"] for key in runs},
        "preview_saved_png_cell":cell,"preview_sha256":val_digest(preview)}
    quality.review(SimpleNamespace(commit=commit,public_id=row["pid"],candidate=runs[hw][0]/"candidate_output.ipynb",
        before_review=before_path,candidate_preview=preview_file,send_public_images=True,public_evidence=None,paper_evidence=paper,
        output_root=cache,opencode=args.opencode,model=quality.CONSOLE_MODEL,input_usd=Decimal(2),
        output_usd=Decimal(10),reserve_call=take_budget,settle_call=settle_for(root),verified_execution=receipt,
        repair_findings=repair_findings,durable_provider_response=True,
        asset_labels=release.verified_png_labels(output,preview,cell)),entry,original,old_preview)
    path = records.record_path(cache,{"public_id":row["pid"],"notebook_sha256":val_digest(output)},cache=True)
    after = records.load_record(path,row["pid"],output)
    validation.durable_json(folder/"rereview-cache.json",{"directory":cache.name})
    capped = paid_rereviews(db,row) >= MAX_REREVIEWS
    prior = prior_rejection(root,row,after) if capped and records.improved(before,after) else None
    if prior or after["result"]["decision"]=="pass":
        release.bundle(folder/"release",pid=row["pid"],entry=entry,draft=draft,report=report,hardware=hw,
            runs=runs,output=output,index=index,preview=preview,cell=cell,before_path=before_path,after_path=path,reviewed_scope=scope,prior=prior)
        validation_terminal(db,row["id"],"release_ready","Limited release awaiting clearance" if prior else "Independent review passed; GitHub replacement evidence ready")
    elif capped:
        validation_terminal(db,row["id"],"rereview_attention","Paid re-review limit reached")
    elif after["result"]["decision"]=="revise" and repair_available(db,root,row,folder):
        validation_terminal(db,row["id"],"repair_queued","Independent re-review requests changes; repair queued")
    else:
        validation_terminal(db,row["id"],"rereview_attention","Independent review did not pass; retain existing publication")


val_digest = records.digest


def legacy_focus(report, metadata, count):
    """Use only matching preflight hints. All findings still go to the source audit."""
    if report.get("preflight_only") is not True:
        return None
    ids = report.get("unresolved_findings")
    if (not isinstance(ids,list) or not 0 < len(ids) < count
            or any(type(i) is not int or not 0 <= i < count for i in ids)
            or len(set(ids)) != len(ids)
            or not isinstance(metadata.get("unresolved_findings"),list)
            or any(type(i) is not int for i in metadata["unresolved_findings"])
            or ids != metadata["unresolved_findings"]
            or any(not report.get(k) or report[k]!=metadata.get(k) for k in
                   ("public_id","draft_sha256","source_commit","review_record"))):
        return None
    return sorted(ids)


def repair_one(db,root,row,args):
    target = candidate_path(root,row)
    if not repair_available(db,root,row,target.parent):
        raise ValueError("Automatic repair allowance already used")
    before_path = Path(row["record"])
    review = json.loads(before_path.read_bytes())
    entry,original,old_preview = quality.source(review["source_commit"],row["pid"])
    before = records.load_record(before_path,row["pid"],original)
    working = validation.read(target,quality.MAX_NOTEBOOK)
    report = release.load(target.parent/"validation.json")
    if report.get("draft_sha256")!=val_digest(working) or report.get("version")!=row["id"]:
        raise ValueError("Repair evidence is not for this draft")
    detail = report.get("notebook_error")
    if report.get("preflight_only") is True:
        # This legacy draft has no execution evidence. Preserve the last real
        # re-review when its parent did have one.
        additional = prior_candidate_findings(target.parent,row["pid"],entry,original,old_preview,before)
    elif report.get("status")=="validation_passed":
        additional = prior_candidate_findings(target.parent,row["pid"],entry,original,old_preview,before)
        if not additional:
            raise ValueError("No actionable re-review finding")
    else:
        if not detail or type(detail.get("cell")) is not int:
            raise ValueError("The failed execution does not identify a repairable code cell")
        cell = detail["cell"]
        cells = validation.cells(validation.notebook(working))
        file = detail.get("file")
        located = [i for i,(kind,text) in enumerate(cells) if file and kind=="code" and file in text]
        evidence = f"A clean Colab run raised {detail['type']} in cell {cell}"+(f" for {file}." if file else ".")
        if db.execute("SELECT 1 FROM meta WHERE key=?",("regression:"+row["id"],)).fetchone():
            hint=regression_hint(target,row)
            if not hint:
                raise ValueError("Execution regression no longer matches saved evidence")
            prior=prior_candidate_findings(target.parent.parent,row["pid"],entry,original,old_preview,before)
            conditions=" ".join(item["acceptance"] for item in prior if cell in item["cells"])
            evidence += " " + hint + ". Keep the preceding scientific correction. Use observable public outputs instead of assuming internal library attributes. Never suppress errors or hardcode results. " + conditions
        if detail.get("diagnostic") == validation.R_NOBS_DIAGNOSTIC:
            evidence += " " + validation.R_NOBS_DIAGNOSTIC
        additional = [{"axis":"execution","priority":"critical","cells":sorted(set([cell,*located]))[:12],
            "evidence":evidence,
            "change":"Fix the observed error at its cause. Preserve the requested outputs. A generated file must not be read before its producing cell succeeds.",
            "acceptance":"A new full run produces its required outputs with no exceptions or use of old runtime state."}]
    output = target.parent/"repair"/"draft.ipynb"
    previous = release.load(target.parent/"revision.json")
    focus = None
    if not additional and target.parent.name != "repair":
        focus = legacy_focus(report,previous,len(before["result"]["findings"]))
        if focus:
            print(f"Legacy repair targeting {len(focus)} findings before full audit",flush=True)
    # Each repair retains the preceding evidence and must pass the same
    # preflight, full Colab execution and independent re-review.
    if STOP.is_set():
        raise ValueError("Stopped before starting GLM authoring")
    result = quality.revise(SimpleNamespace(public_id=row["pid"],commit=before["source_commit"],before_review=before_path,
        candidate=output,opencode=args.opencode,stop=STOP,working=working,repair_findings=additional,
        inherited_scope="scope_proposal" in previous,
        published_scope=previous.get("scope_proposal",entry["demonstration"]),initial_active=focus,
        paper_evidence=publication_evidence(root,row,entry,original),
        check_candidate=lambda candidate: verify_revision_draft(original,candidate)),original)
    draft = validation.read(output,quality.MAX_NOTEBOOK)
    validation.eligible(original,draft)
    validation.durable_json(output.parent/"revision.json",{"public_id":row["pid"],"source_commit":before["source_commit"],
        "original_sha256":val_digest(original),"draft_sha256":val_digest(draft),"review_record":row["record"],
        **result})
    validation_terminal(db,row["id"],"awaiting_validation","Repair draft queued for a new full Colab run")


def finish_review(db, row, path, review):
    decision = review["result"]["decision"]
    rank = max(({"critical":30,"high":20,"normal":10}[f["priority"]]
                + (2 if f["axis"] in {"execution","training"} else 0)
                for f in review["result"].get("findings",[])),default=0)
    with db:
        if decision=="revise" and len(review["result"].get("findings",[]))==1:
            db.execute("INSERT OR REPLACE INTO meta VALUES(?,?)",("focused-edit:"+row["id"],"1"))
        db.execute("""UPDATE versions SET review=?, record=?, revision_rank=?,
                   revision=CASE WHEN ?='revise' AND revision='none' THEN 'queued' ELSE revision END,
                   message=NULL WHERE id=?""",(decision,str(path),rank,decision,row["id"]))


def review_one(db, root, row, args):
    entry, original, preview = quality.source(row["commit_sha"],row["pid"])
    out = root/"review-runs"/row["id"]
    # Automatic upload is limited to the published notebook and its public
    # saved outputs. It cannot accept private excerpts or an arbitrary image path.
    clean = SimpleNamespace(commit=row["commit_sha"],public_id=row["pid"],candidate=None,before_review=None,
                            candidate_preview=None,send_public_images=True,public_evidence=None,
                            output_root=out,opencode=args.opencode,model=quality.CONSOLE_MODEL,
                            input_usd=Decimal(2),output_usd=Decimal(10),durable_provider_response=True)
    # The relay executes on its own thread, so open a short-lived budget connection.
    def take_budget(amount):
        other = connect(root)
        try:
            return reserve(other,row,amount,args.day,args.month,args.backfill,int(time.time()))
        finally:
            other.close()
    clean.reserve_call = take_budget
    clean.settle_call = settle_for(root)
    quality.review(clean,entry,original,preview)
    stub = {"public_id":row["pid"],"notebook_sha256":records.digest(original)}
    path = records.record_path(out,stub,cache=True)
    finish_review(db,row,path,records.load_record(path,row["pid"],original))


def revise_one(db, root, row, args):
    review = json.loads(Path(row["record"]).read_bytes())
    commit = review["source_commit"]
    entry, original, original_preview = quality.source(commit,row["pid"])
    target = candidate_path(root,row)
    receipt = db.execute("SELECT value FROM meta WHERE key=?", ("early-draft:"+row["id"],)).fetchone()
    metadata = quality.revise(SimpleNamespace(public_id=row["pid"],commit=commit,before_review=Path(row["record"]),
        recovered_hash=receipt[0] if receipt else None,
        candidate=target,opencode=args.opencode,stop=STOP,paper_evidence=publication_evidence(root,row,entry,original),
        published_scope=entry["demonstration"],
        check_candidate=lambda candidate: verify_revision_draft(original,candidate)),original)
    records.dump(target.parent/"revision.json",{"public_id":row["pid"],"source_commit":commit,
        "original_sha256":records.digest(original),"draft_sha256":records.digest(target.read_bytes()),
        "review_record":row["record"],"status":"awaiting_validation","model":quality.GLM_MODEL,**metadata})
    outstanding = len(metadata["unresolved_findings"])
    with db:
        db.execute("UPDATE versions SET revision='awaiting_validation',message=? WHERE id=?",(
            f"Draft leaves {outstanding} review finding(s) unresolved" if outstanding else None,row["id"]))


def verify_revision_draft(original, candidate):
    try:
        validation.eligible(original,json.dumps(candidate,ensure_ascii=False).encode())
        original_doc=json.loads(original)
        validation.check_column_renames(original_doc,candidate)
        quality.stages.reject_new_pending(original_doc,candidate)
    except validation.ManualValidation as exc:
        raise quality.review_model.RevisionOutputError(str(exc)) from None


def status(db):
    summary = {k:dict(Counter(row[0] for row in db.execute(f"SELECT {k} FROM versions WHERE active=1")))
               for k in ("review","revision")}
    day, month = utc_periods(int(time.time()))
    daily, monthly, backfill_used = db.execute("""SELECT
        COALESCE(SUM(CASE WHEN at>=? THEN micros END),0), COALESCE(SUM(micros),0),
        COALESCE(SUM(CASE WHEN at>=? AND backfill=1 THEN micros END),0)
        FROM reservations WHERE at>=?""",(day,day,month)).fetchone()
    summary["budget_reserved_usd"] = {"utc_day":daily/1e6,"utc_month":monthly/1e6,"utc_backfill_day":backfill_used/1e6}
    summary["attention"] = [dict(row) for row in db.execute("""SELECT pid,review,revision,message FROM versions
                            WHERE active=1 AND (review='attention' OR revision IN ('attention','needs_evidence')) ORDER BY seen DESC LIMIT 10""")]
    summary["workers"] = dict(db.execute("SELECT key,value FROM meta WHERE key LIKE 'worker-%' OR key='commit'"))
    for role in ("review", "revision", "validation"):
        hold = db.execute("SELECT value FROM meta WHERE key=?", (role+"-hold-until",)).fetchone()
        summary[role+"_hold_until"] = int(hold[0]) if hold else None
    backfill = db.execute("SELECT value FROM meta WHERE key='review-backfill-hold-until'").fetchone()
    summary["backfill_hold_until"] = int(backfill[0]) if backfill else None
    summary["validation_cleanup_hold"] = bool(db.execute(
        "SELECT 1 FROM meta WHERE key='validation-cleanup-hold'").fetchone())
    summary["validation_recent"] = [dict(r) for r in db.execute("""SELECT pid,revision,message FROM versions
        WHERE active=1 AND revision IN ('validation_running','validation_failed','validation_attention',
        'validation_blocked','validation_passed','repair_queued','repair_running','repair_attention',
        'rereview_running','rereview_attention','release_ready') ORDER BY revision_rank DESC,seen DESC LIMIT 10""")]
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=("review","revision","validation","status"))
    parser.add_argument("--state",type=Path,default=DEFAULT_STATE)
    parser.add_argument("--opencode",type=Path,default=Path.home()/".opencode/bin/opencode")
    parser.add_argument("--day",type=int,default=1_000_000,help="Review daily limit, millionths of a US dollar")
    parser.add_argument("--month",type=int,default=15_000_000)
    parser.add_argument("--backfill",type=int,default=350_000)
    parser.add_argument("--colab",type=Path,default=Path.home()/".local/bin/colab")
    parser.add_argument("--validation-daily",type=int,default=0,help="Optional validation allocations per UTC day (0 disables the daily limit)")
    parser.add_argument("--validation-t4",action="store_true")
    parser.add_argument("--once",action="store_true")
    args = parser.parse_args()
    if not 0 <= args.backfill <= args.day <= args.month:
        parser.error("Require 0 <= backfill <= day <= month")
    if not 0 <= args.validation_daily <= 12:
        parser.error("Optional daily Colab allocation limit must be 0–12")
    if args.role == "validation":
        sys.path.insert(0,str(Path.home()/"phenotyping-colab/tools"))
        try:
            from colab_allocation import admission  # Require deployed shared author/validator admission.
        except ImportError:
            parser.error("DGX shared Colab admission is not deployed")
        if not args.colab.is_absolute() or not os.access(args.colab,os.X_OK):
            parser.error("A working absolute Colab CLI path is required")
    root = args.state
    if args.role == "status" and not (root/"queue.sqlite3").is_file():
        parser.error("The quality queue does not exist")
    os.umask(0o077)
    root.mkdir(parents=True,exist_ok=True,mode=0o700)
    if root.is_symlink() or root.stat().st_mode & 0o077 or root.stat().st_uid != os.getuid():
        parser.error("Quality state must be an owner-only directory")
    if args.role == "status":
        with sqlite3.connect(f"file:{root/'queue.sqlite3'}?mode=ro",uri=True) as db:
            db.row_factory = sqlite3.Row
            print(json.dumps(status(db),ensure_ascii=False,indent=2))
        return
    signal.signal(signal.SIGTERM,lambda *_: STOP.set())
    signal.signal(signal.SIGUSR1,lambda *_: STOP.set())
    with (root/(args.role+".lock")).open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        db = connect(root)
        if args.role == "validation":
            recover_validation(db,root,args.colab)
            if not args.validation_daily:
                remove_legacy_validation_gate(db)
            recover_legacy_unavailable_allocations(db,root)
            recover_known_file_failure(db,root)
            recover_rscript_failures(db, root)
        else:
            recover(db,root,args.role)
        checked_retries = set()
        next_fetch = 0
        queue_commit = None
        while not STOP.is_set():
            now = int(time.time())
            with db:
                db.execute("INSERT OR REPLACE INTO meta VALUES(?,?)",("worker-"+args.role,str(now)))
            if args.role=="review" and now>=next_fetch:
                try:
                    refresh(db,root)
                except (OSError, ValueError, subprocess.SubprocessError) as exc:
                    print("Inventory refresh failed:",type(exc).__name__,flush=True)
                    STOP.wait(60)
                    continue
                next_fetch = now+180
            if args.role != "review":
                try:
                    queue_commit = follow_queue_source(db,queue_commit)
                except (OSError, ValueError, subprocess.SubprocessError) as exc:
                    print("Published queue source unavailable:",type(exc).__name__,flush=True)
                    STOP.wait(60)
                    continue
            row = claim(db,args.role,now,queue_commit=queue_commit)
            if not row:
                if (args.role=="validation" and not args.once and queue_commit
                        and retry_temporary_http(db,root,now,checked_retries)):
                    continue
                if (args.role=="revision" and not args.once and queue_commit
                        and focused_retry(db,root,now,checked_retries)):
                    continue
                if args.once:
                    break
                STOP.wait(15)
                continue
            rereview = args.role=="review" and row["revision"]=="validation_passed"
            repair = args.role=="revision" and row["revision"]=="repair_queued"
            try:
                if args.role == "validation":
                    outcome = validation_one(db,root,row,args)
                    print(args.role,row["pid"],outcome,flush=True)
                elif rereview:
                    rereview_one(db,root,row,args)
                elif repair:
                    repair_one(db,root,row,args)
                else:
                    (review_one if args.role=="review" else revise_one)(db,root,row,args)
                    print(args.role,row["pid"],"finished",flush=True)
            except (quality.stages.NeedsEvidence, quality.stages.StageFailure) as exc:
                if args.role != "revision":
                    raise
                result = stage_failure(db,row,exc,int(time.time()))
                print(args.role,row["pid"],result,str(exc),flush=True)
            except quality.review_model.RevisionConnectionRefused as exc:
                defer_disconnected_revision(db,row,str(exc),int(time.time()))
                print(args.role,row["pid"],str(exc),flush=True)
            except Exception as exc:
                if args.role == "validation":
                    print("validation",row["pid"],type(exc).__name__,"; stopping to reconcile",flush=True)
                    raise
                msg = str(exc)[:300] if isinstance(exc,ValueError) else type(exc).__name__
                until = re.fullmatch(r"OpenCode review did not complete: review-budget:(all|backfill):(\d+)",msg)
                cancelled = type(exc).__name__=="ModelSlotCancelled" or msg=="Stopped before starting GLM authoring"
                with db:
                    # Stop draining the paid queue if a provider-wide incident is
                    # blocking requests. Never automatically retry an uncertain 5xx.
                    if args.role == "review" and provider_incident(exc):
                        db.execute("INSERT OR REPLACE INTO meta VALUES('review-hold-until',?)",(str(int(time.time())+3600),))
                    if args.role=="revision" and isinstance(exc, quality.review_model.RevisionUnavailable):
                        # A local outage is not a separate notebook failure for
                        # every queued job. Do not automatically resend the
                        # request with an unknown outcome.
                        db.execute("INSERT OR REPLACE INTO meta VALUES('revision-hold-until',?)",
                                   (str(int(time.time())+REVISION_GATE_SECONDS),))
                    if until:
                        gate = "review-hold-until" if until[1]=="all" else "review-backfill-hold-until"
                        db.execute("INSERT OR REPLACE INTO meta VALUES(?,?)",(gate,until[2]))
                    if rereview or repair:
                        pending = "validation_passed" if rereview else "repair_queued"
                        terminal = "rereview_attention" if rereview else "repair_attention"
                        db.execute("UPDATE versions SET revision=?,defer_until=?,message=? WHERE id=?",
                                   (pending if until or cancelled else terminal,int(until[2]) if until else 0,msg,row["id"]))
                    else:
                        db.execute(f"UPDATE versions SET {args.role}=?,defer_until=?,message=? WHERE id=?",
                                   ("queued" if until or cancelled else "attention",int(until[2]) if until else 0,msg,row["id"]))
                print(args.role,row["pid"],msg,flush=True)
            if args.once:
                break


if __name__=="__main__":
    main()

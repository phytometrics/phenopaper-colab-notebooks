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
import signal
import sqlite3
import subprocess
import threading
import time
from types import SimpleNamespace

import quality_review as quality
import review_records as records

BASELINE = "b7c3df9cd581e66b2266c1fa4be1a0fcf6f17bc8"
DEFAULT_STATE = Path.home()/".local/state/phenopaper-colab-quality"
REVISION_GATE_SECONDS = 600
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
                if quality.git("rev-parse", f"{source}:notebooks/{pid}.ipynb").decode().strip() != row["notebook_blob"]:
                    continue
                finish_review(db,row,record_path,record)
                break
            except (ValueError, KeyError, subprocess.SubprocessError):
                continue


def refresh(db, root):
    # One read-only Git fetch per polling interval. No D1 or registry polling.
    if quality.git("remote","get-url","origin").decode().strip() != quality.ORIGIN:
        raise ValueError("Unexpected source origin")
    subprocess.run(["git","-C",str(quality.REPO),"-c","credential.helper=","fetch","--no-tags","--quiet",
                    "origin","refs/heads/main:refs/remotes/origin/main"],timeout=60,check=True,
                    env={**os.environ,"GIT_TERMINAL_PROMPT":"0"})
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


def reserve(db, row, amount, cap, month_cap, backfill_cap, now):
    day, month = utc_periods(now)
    with db:
        db.execute("BEGIN IMMEDIATE")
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
        db.execute("INSERT INTO reservations(at,version,backfill,micros) VALUES(?,?,?,?)",
                   (now,row["id"],1-row["fresh"],amount))


def claim(db, role, now):
    with db:
        db.execute("BEGIN IMMEDIATE")
        hold = db.execute("SELECT value FROM meta WHERE key=?", (role+"-hold-until",)).fetchone()
        if hold and int(hold[0]) > now:
            return None
        order = ("revision_rank DESC, " if role=="revision" else "") + "fresh DESC, validation_date DESC, seen DESC, pid"
        backfill = db.execute("SELECT value FROM meta WHERE key='review-backfill-hold-until'").fetchone() if role=="review" else None
        newer_only = " AND fresh=1" if backfill and int(backfill[0])>now else ""
        tail = ("AND defer_until<=?" + newer_only if role=="review" else
                "AND review='revise' AND record IS NOT NULL AND defer_until<=?")
        row = db.execute(f"SELECT * FROM versions WHERE active=1 AND {role}='queued' {tail} ORDER BY {order} LIMIT 1",(now,)).fetchone()
        if row:
            db.execute(f"UPDATE versions SET {role}='running',message=NULL WHERE id=?",(row["id"],))
        return row


def candidate_path(root, row):
    return root/"candidates"/row["pid"]/row["id"]/"draft.ipynb"


def recover(db, root, role):
    # A crash does not implicitly authorize a second charged request. Preserve
    # any durable candidate and require reconciliation for uncertain attempts.
    with db:
        for row in db.execute(f"SELECT * FROM versions WHERE {role}='running'").fetchall():
            state = "awaiting_validation" if role=="revision" and candidate_path(root,row).is_file() else "attention"
            db.execute(f"UPDATE versions SET {role}=?,message='Interrupted; inspect existing artifacts' WHERE id=?",(state,row["id"]))


def finish_review(db, row, path, review):
    decision = review["result"]["decision"]
    rank = max(({"critical":30,"high":20,"normal":10}[f["priority"]]
                + (2 if f["axis"] in {"execution","training"} else 0)
                for f in review["result"].get("findings",[])),default=0)
    with db:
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
                            input_usd=Decimal(2),output_usd=Decimal(10))
    # The relay executes on its own thread, so open a short-lived budget connection.
    def take_budget(amount):
        other = connect(root)
        try:
            reserve(other,row,amount,args.day,args.month,args.backfill,int(time.time()))
        finally:
            other.close()
    clean.reserve_call = take_budget
    quality.review(clean,entry,original,preview)
    stub = {"public_id":row["pid"],"notebook_sha256":records.digest(original)}
    path = records.record_path(out,stub,cache=True)
    finish_review(db,row,path,records.load_record(path,row["pid"],original))


def revise_one(db, root, row, args):
    review = json.loads(Path(row["record"]).read_bytes())
    commit = review["source_commit"]
    _, original, _ = quality.source(commit,row["pid"])
    target = candidate_path(root,row)
    metadata = quality.revise(SimpleNamespace(public_id=row["pid"],commit=commit,before_review=Path(row["record"]),
                                              candidate=target,opencode=args.opencode,stop=STOP),original)
    records.dump(target.parent/"revision.json",{"public_id":row["pid"],"source_commit":commit,
        "original_sha256":records.digest(original),"draft_sha256":records.digest(target.read_bytes()),
        "review_record":row["record"],"status":"awaiting_validation","model":quality.GLM_MODEL,**metadata})
    outstanding = len(metadata["unresolved_findings"])
    with db:
        db.execute("UPDATE versions SET revision='awaiting_validation',message=? WHERE id=?",(
            f"Draft leaves {outstanding} review finding(s) unresolved" if outstanding else None,row["id"]))


def status(db):
    summary = {k:dict(Counter(row[0] for row in db.execute(f"SELECT {k} FROM versions WHERE active=1")))
               for k in ("review","revision")}
    day, month = utc_periods(int(time.time()))
    summary["budget_reserved_usd"] = {name:db.execute("SELECT COALESCE(SUM(micros),0) FROM reservations WHERE at>=?",(start,)).fetchone()[0]/1e6
                                     for name,start in (("utc_day",day),("utc_month",month))}
    summary["attention"] = [dict(row) for row in db.execute("""SELECT pid,review,revision,message FROM versions
                            WHERE active=1 AND (review='attention' OR revision='attention') ORDER BY seen DESC LIMIT 10""")]
    summary["workers"] = dict(db.execute("SELECT key,value FROM meta WHERE key LIKE 'worker-%' OR key='commit'"))
    for role in ("review", "revision"):
        hold = db.execute("SELECT value FROM meta WHERE key=?", (role+"-hold-until",)).fetchone()
        summary[role+"_hold_until"] = int(hold[0]) if hold else None
    backfill = db.execute("SELECT value FROM meta WHERE key='review-backfill-hold-until'").fetchone()
    summary["backfill_hold_until"] = int(backfill[0]) if backfill else None
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=("review","revision","status"))
    parser.add_argument("--state",type=Path,default=DEFAULT_STATE)
    parser.add_argument("--opencode",type=Path,default=Path.home()/".opencode/bin/opencode")
    parser.add_argument("--day",type=int,default=1_000_000,help="Review daily limit, millionths of a US dollar")
    parser.add_argument("--month",type=int,default=15_000_000)
    parser.add_argument("--backfill",type=int,default=350_000)
    parser.add_argument("--once",action="store_true")
    args = parser.parse_args()
    if not 0 <= args.backfill <= args.day <= args.month:
        parser.error("Require 0 <= backfill <= day <= month")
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
        recover(db,root,args.role)
        next_fetch = 0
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
            row = claim(db,args.role,now)
            if not row:
                if args.once:
                    break
                STOP.wait(15)
                continue
            try:
                (review_one if args.role=="review" else revise_one)(db,root,row,args)
                print(args.role,row["pid"],"finished",flush=True)
            except Exception as exc:
                msg = str(exc)[:300] if isinstance(exc,ValueError) else type(exc).__name__
                until = re.fullmatch(r"OpenCode review did not complete: review-budget:(all|backfill):(\d+)",msg)
                cancelled = type(exc).__name__=="ModelSlotCancelled" or msg=="Stopped before starting GLM authoring"
                with db:
                    # Stop draining the paid queue if a provider-wide incident is
                    # blocking requests. Never automatically retry an uncertain 5xx.
                    provider = re.search(r"Model gateway HTTP (401|403|429|5\d\d)\b",msg) if args.role=="review" else None
                    if provider or (args.role=="review" and "credential" in msg):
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
                    db.execute(f"UPDATE versions SET {args.role}=?,defer_until=?,message=? WHERE id=?",
                               ("queued" if until or cancelled else "attention",int(until[2]) if until else 0,msg,row["id"]))
                print(args.role,row["pid"],msg,flush=True)
            if args.once:
                break


if __name__=="__main__":
    main()

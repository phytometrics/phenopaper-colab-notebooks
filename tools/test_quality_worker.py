from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import quality_worker as worker


class WorkerQueueTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.db = worker.connect(self.root)
        self.now = int(datetime(2026,12,8,4,tzinfo=timezone.utc).timestamp())
        self.old = "p-"+"1"*32
        self.new = "p-"+"2"*32
        self.baseline = {self.old:("a"*40,"b"*40,"2026-12-01")}

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def row(self, pid, active=1):
        return self.db.execute("SELECT * FROM versions WHERE pid=? AND active=?", (pid,active)).fetchone()

    def test_new_and_new_thumbnail_get_priority_and_old_queued_version_stops(self):
        initial = {**self.baseline,self.new:("c"*40,"d"*40,"2026-12-08")}
        worker.sync(self.db,initial,"x"*40,self.now,self.baseline)
        current = worker.claim(self.db,"review",self.now)
        self.assertEqual(current["pid"],self.new)
        self.assertEqual(self.row(self.old)["fresh"],0)
        next_versions = {**initial,self.new:("c"*40,"e"*40,"2026-12-09")}
        worker.sync(self.db,next_versions,"y"*40,self.now+1)
        candidate = worker.claim(self.db,"review",self.now+1)
        self.assertEqual(candidate["preview_blob"],"e"*40)
        self.assertEqual(self.row(self.new,0)["id"],current["id"])
        worker.sync(self.db,next_versions,"z"*40,self.now+2)
        self.assertEqual(worker.claim(self.db,"review",self.now+2)["pid"],self.old)
        self.assertIsNone(worker.claim(self.db,"review",self.now+2))

    def test_existing_review_is_not_rebilled_and_queues_revision_only_once(self):
        worker.sync(self.db,self.baseline,"x"*40,self.now,self.baseline)
        row = self.row(self.old)
        record = {"result":{"decision":"revise","findings":[{"axis":"execution","priority":"critical"}]}}
        worker.finish_review(self.db,row,self.root/"review.json",record)
        self.assertIsNone(worker.claim(self.db,"review",self.now))
        self.assertEqual(worker.claim(self.db,"revision",self.now)["pid"],self.old)
        worker.finish_review(self.db,row,self.root/"review.json",record)
        self.assertIsNone(worker.claim(self.db,"revision",self.now))
        self.assertEqual(self.row(self.old)["revision_rank"],32)

    def test_lagging_worker_follows_public_source_before_claiming_a_new_revision(self):
        old_commit, published_commit = "a"*40, "b"*40
        worker.sync(self.db,self.baseline,published_commit,self.now,self.baseline)
        row = self.row(self.old)
        worker.finish_review(self.db,row,self.root/"review.json",{"result":{"decision":"revise","findings":[]}})
        self.assertIsNone(worker.claim(self.db,"revision",self.now,queue_commit=old_commit))
        with patch.object(worker,"source_is_published",side_effect=[False,True]), patch.object(worker,"fetch_main") as fetch:
            verified = worker.follow_queue_source(self.db,old_commit)
            fetch.assert_called_once_with()
        self.assertEqual(verified,published_commit)
        self.assertEqual(worker.claim(self.db,"revision",self.now,queue_commit=verified)["id"],row["id"])

    def test_crashed_review_is_never_charged_again_automatically(self):
        worker.sync(self.db,self.baseline,"x"*40,self.now,self.baseline)
        worker.claim(self.db,"review",self.now)
        worker.recover(self.db,self.root,"review")
        self.assertEqual(self.row(self.old)["review"],"attention")
        self.assertIsNone(worker.claim(self.db,"review",self.now))

    def test_primary_evidence_must_match_the_exact_published_notebook(self):
        worker.sync(self.db,self.baseline,"a"*40,self.now,self.baseline)
        row = self.row(self.old)
        entry = {"doi":"10.1234/article"}
        original = b"published notebook"
        folder = self.root/"paper-evidence"/self.old
        folder.mkdir(parents=True)
        path = folder/(row["id"]+".json")
        self.assertIsNone(worker.publication_evidence(self.root,row,entry,original))
        item = {"url":"https://example.org/article", "locator":"Section 4, Table 1",
                "permission":"CC BY", "summary":"Results for the specified cohort"}
        packet = {"public_id":self.old, "doi":entry["doi"], "original_sha256":worker.val_digest(original), "items":[item]}
        path.write_text(json.dumps(packet))
        path.chmod(0o600)
        self.assertEqual(json.loads(worker.publication_evidence(self.root,row,entry,original)),[item])
        with self.assertRaisesRegex(ValueError,"different published version"):
            worker.publication_evidence(self.root,row,entry,b"updated notebook")
        path.chmod(0o644)
        with self.assertRaisesRegex(ValueError,"owner-only"):
            worker.publication_evidence(self.root,row,entry,original)

    def test_backfill_cannot_consume_reserved_capacity_for_new_and_cap_resets(self):
        both={**self.baseline,self.new:("c"*40,None,"2026-12-08")}
        worker.sync(self.db,both,"x"*40,self.now,self.baseline)
        old,new=self.row(self.old),self.row(self.new)
        worker.reserve(self.db,old,350,1000,2000,350,self.now)
        with self.assertRaisesRegex(ValueError,"review-budget"):
            worker.reserve(self.db,old,1,1000,2000,350,self.now)
        worker.reserve(self.db,new,650,1000,2000,350,self.now)
        with self.assertRaisesRegex(ValueError,"review-budget"):
            worker.reserve(self.db,new,1,1000,2000,350,self.now)
        worker.reserve(self.db,new,1000,1000,2000,350,self.now+86400)
        with self.assertRaisesRegex(ValueError,"review-budget"):
            worker.reserve(self.db,new,1,1000,2000,350,self.now+2*86400)
        worker.reserve(self.db,new,1000,1000,2000,350,self.now+31*86400)

    def test_paid_review_turns_cover_new_notebooks_backfill_and_rereviews(self):
        rereview_first, rereview_second, rereview_third, latest, older_new = [f"p-{n:032x}" for n in range(3,8)]
        versions = {**self.baseline,self.new:("c"*40,None,"2026-12-08"),
                    latest:("a"*40,None,"2026-12-10"),older_new:("b"*40,None,"2026-12-09")}
        versions.update({pid:("d"*40,None,"2026-12-01") for pid in (rereview_first,rereview_second,rereview_third)})
        baseline = {pid:versions[pid] for pid in (self.old,rereview_first,rereview_second,rereview_third)}
        worker.sync(self.db,versions,"a"*40,self.now,baseline)
        with self.db:
            self.db.execute("""UPDATE versions SET review='revise', revision='validation_passed'
                WHERE pid IN (?,?,?)""",(rereview_first,rereview_second,rereview_third))
        first = worker.claim(self.db,"review",self.now)
        self.assertEqual(first["pid"],rereview_first)
        with self.assertRaisesRegex(ValueError,"review-budget:all"):
            worker.reserve(self.db,{**first,"fresh":1},1500,1000,3000,350,self.now)
        self.assertIsNone(self.db.execute("SELECT value FROM meta WHERE key='next-review-turn'").fetchone())
        worker.reserve(self.db,{**first,"fresh":1},100,1000,3000,350,self.now)

        # A restart and the next UTC allowance keep the pending first-review turn.
        self.db.close()
        self.db = worker.connect(self.root)
        for expected in (latest,rereview_second,self.old,rereview_third,older_new):
            row = worker.claim(self.db,"review",self.now+86400)
            self.assertEqual(row["pid"],expected)
            charged = {**row,"fresh":1} if row["revision"]=="validation_passed" else row
            worker.reserve(self.db,charged,100,1000,3000,350,self.now+86400)
        self.assertEqual(self.db.execute("SELECT SUM(micros) FROM reservations WHERE backfill=1").fetchone()[0],100)

    def test_both_workers_can_initialize_the_same_queue_at_boot(self):
        root = self.root/"new"
        root.mkdir()
        def connect_version():
            db = worker.connect(root)
            try:
                return db.execute("PRAGMA user_version").fetchone()[0]
            finally:
                db.close()
        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(list(pool.map(lambda _: connect_version(),range(8))),[1]*8)

    def test_backfill_hold_does_not_fan_out_deferred_jobs_or_block_latest(self):
        both = {**self.baseline,self.new:("c"*40,None,"2026-12-08")}
        worker.sync(self.db,both,"x"*40,self.now,self.baseline)
        with self.db:
            self.db.execute("INSERT INTO meta VALUES('review-backfill-hold-until',?)", (str(self.now+10),))
            self.db.execute("INSERT INTO meta VALUES('next-review-turn','3')")
        self.assertEqual(worker.claim(self.db,"review",self.now)["pid"],self.new)
        self.assertIsNone(worker.claim(self.db,"review",self.now))
        self.assertEqual(worker.claim(self.db,"review",self.now+10)["pid"],self.old)

    def test_revision_gateway_hold_leaves_revision_jobs_queued_and_not_review(self):
        both = {**self.baseline,self.new:("c"*40,None,"2026-12-08")}
        worker.sync(self.db,both,"x"*40,self.now,self.baseline)
        row = self.row(self.old)
        record = {"result":{"decision":"revise","findings":[{"axis":"execution","priority":"high"}]}}
        worker.finish_review(self.db,row,self.root/"review.json",record)
        with self.db:
            self.db.execute("INSERT INTO meta VALUES('revision-hold-until',?)", (str(self.now+10),))
        self.assertIsNone(worker.claim(self.db,"revision",self.now))
        self.assertEqual(self.row(self.old)["revision"],"queued")
        self.assertEqual(worker.claim(self.db,"review",self.now)["pid"],self.new)
        self.assertEqual(worker.status(self.db)["revision_hold_until"],self.now+10)
        self.assertEqual(worker.claim(self.db,"revision",self.now+10)["pid"],self.old)


if __name__ == "__main__":
    unittest.main()

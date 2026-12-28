from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import quality_worker as worker
import revision_pilot


class WorkerQueueTest(unittest.TestCase):
    def test_advisory_recovery_is_one_time_and_only_for_post_review_extras(self):
        import recover_advisory as ra
        data = dict(meta={"editor":"opencode-native-v1"},screened=True,narrative=[{}],draft_audit={"checks":[{}]})
        msg = "No local progress on findings [2, 3]; stop before Colab"
        self.assertTrue(ra.advisory_only(msg,2,data))
        for bad in ("[0, 2]", "[2, 4]", "[]"):
            self.assertFalse(ra.advisory_only(msg.replace("[2, 3]",bad),2,data))
        self.assertFalse(ra.advisory_only(msg,2,dict(data,native={"cursor":1})))
        worker.sync(self.db,self.baseline,"a"*40,self.now)
        with self.db:
            self.db.execute("UPDATE versions SET review='revise',revision='attention',message=?,record='p'",(msg,))
        row=self.row(self.old)
        ra.enqueue(self.db,row,"e"*64)
        self.assertEqual(self.row(self.old)["revision"],"queued")
        with self.assertRaises(ValueError):
            ra.enqueue(self.db,row,"e"*64)

    def test_local_rejection_does_not_pause_other_reviews(self):
        for message in ("Review input is oversized or contains possible credentials",
                        "Primary evidence contains possible credentials"):
            self.assertFalse(worker.provider_incident(ValueError(message)))
        self.assertTrue(worker.provider_incident(worker.quality.review_model.ConsoleCredentialError("missing")))
        self.assertTrue(worker.provider_incident(ValueError("Model gateway HTTP 429")))

    def test_focused_retry_respects_limits_and_runs_once(self):
        worker.sync(self.db,self.baseline,"a"*40,self.now)
        def reset():
            with self.db:
                self.db.execute("""UPDATE versions SET review='revise',revision='rereview_attention',
                    record='test',message='Independent review did not pass; retain existing publication'""")
        reset()
        row=self.row(self.old)
        report=dict(version=row["id"],status="validation_passed",source_commit="a"*40)
        def retry():
            return worker.focused_retry(self.db,self.root,self.now,set())
        with patch.object(worker.release,"load",return_value=report), patch.object(
                worker.quality,"source",return_value=({},b"",b"")), patch.object(
                worker.records,"load_record",return_value={}), patch.object(worker,"prior_candidate_findings") as prior:
            for bad in ([],[dict(priority="critical")],[dict(priority="normal")]*3):
                prior.return_value=bad
                self.assertFalse(retry())
            prior.return_value=[dict(priority="normal")]*2
            self.assertTrue(retry())
            self.assertEqual(self.row(self.old)["revision"],"repair_queued")
            reset()
            self.assertFalse(retry())

    def test_pipeline_one_ahead_without_backlog(self):
        worker.sync(self.db,{**self.baseline,self.new:("c"*40,"d"*40,"2026-12-08")},"a"*40,self.now)
        with self.db:
            self.db.execute("""UPDATE versions SET review='revise',revision='rereview_attention',
                record='test',message='Independent review did not pass; retain existing publication' WHERE pid=?""",(self.old,))
        row=self.row(self.old)
        report=dict(version=row["id"],status="validation_passed",source_commit="a"*40)
        with patch.object(worker.release,"load",return_value=report), patch.object(
                worker.quality,"source",return_value=({},b"",b"")), patch.object(
                worker.records,"load_record",return_value={}), patch.object(
                worker,"prior_candidate_findings",return_value=[dict(priority="normal")]):
            for state in ("validation_passed","awaiting_validation","repair_running","queued","validation_running"):
                with self.db:
                    self.db.execute("UPDATE versions SET revision=? WHERE pid=?",(state,self.new))
                self.assertEqual(worker.focused_retry(self.db,self.root,self.now,set()),state=="validation_running")
            self.assertFalse(worker.focused_retry(self.db,self.root,self.now,set()))

    def test_new_issue_must_be_locally_actionable_and_disjoint(self):
        local = dict(priority="normal",change="Describe the file checks",cells=[6,7,16,17])
        self.assertTrue(worker.new_issue([local],[dict(cells=[14,15])]))
        self.assertFalse(worker.new_issue([local],[dict(cells=[14,17])]))
        self.assertFalse(worker.new_issue([local],[]))
        self.assertFalse(worker.new_issue([dict(local,priority="critical")],[dict(cells=[15])]))

    def test_extra_repair_requires_locally_actionable_change(self):
        def ok(text):
            return worker.actionable_final([dict(priority="normal",change=text)])
        self.assertTrue(ok("Describe the actual translation"))
        self.assertFalse(ok("Supply the methods and describe the reference"))
        self.assertFalse(ok("Attach a source excerpt"))
        self.assertTrue(ok("Show each computed p in scientific notation."))
        self.assertTrue(ok("Describe the adaptation and remove the unsupported comparison. If retaining parity, supply source excerpts."))
        self.assertFalse(ok("Describe the method. If retaining the objective, supply a missing dataset."))
        self.assertFalse(ok("Show each computed p and obtain a private reference."))
        self.assertFalse(worker.actionable_final([]))

    def test_late_evidence_reuses_verified_execution_once(self):
        worker.sync(self.db,self.baseline,"a"*40,self.now)
        def reset():
            with self.db:
                self.db.execute("""UPDATE versions SET review='revise',revision='rereview_attention',
                    record='test',message='Independent review did not pass; retain existing publication'""")
        reset()
        row=self.row(self.old)
        report=dict(version=row["id"],status="validation_passed",source_commit="a"*40)
        with patch.object(worker.release,"load",return_value=report), patch.object(
                worker.quality,"source",return_value=({},b"",b"")), patch.object(
                worker.records,"load_record",return_value={}), patch.object(
                worker,"publication_evidence",return_value="primary"), patch.object(
                worker,"prior_candidate_findings",side_effect=[dict(evidence_sha256=None),[]]):
            self.assertTrue(worker.focused_retry(self.db,self.root,self.now,set()))
            self.assertEqual(self.row(self.old)["revision"],"validation_passed")
            reset()
            self.assertFalse(worker.focused_retry(self.db,self.root,self.now,set()))

    def test_server_error_retry_is_bounded_and_source_bound(self):
        worker.sync(self.db,self.baseline,"a"*40,self.now)
        row=self.row(self.old)
        path=worker.candidate_path(self.root,row)
        attempt=path.parent/"colab-test"
        attempt.mkdir(parents=True)
        doc={"nbformat":4,"cells":[{"cell_type":"code","source":"print(1)","outputs":[]}]}
        raw=json.dumps(doc).encode()
        path.write_bytes(raw)
        digest=worker.val_digest(raw)
        doc["cells"][0]["outputs"]=[dict(output_type="error",ename="HTTPError",evalue="HTTP Error 503: Busy")]
        for code in [403,404,429,500,503,504]:
            doc["cells"][0]["outputs"][0]["evalue"]=f"HTTP Error {code}: Busy"
            self.assertEqual(worker.temporary_http_error(doc,0),code in (503,504))
            self.assertFalse(worker.temporary_http_error(doc,1))
        (attempt/"candidate_output.ipynb").write_text(json.dumps(doc))
        (attempt/"attempt.json").write_text(json.dumps(dict(phase="finished",failure="BadExecution",draft_sha256=digest)))
        (path.parent/"validation.json").write_text(json.dumps(dict(finished_at="2026-12-08T04:00:00+00:00",
            status="validation_failed",version=row["id"],draft_sha256=digest,notebook_error=dict(type="HTTPError",cell=0))))
        def failed():
            with self.db:
                self.db.execute("""UPDATE versions SET revision='validation_failed',review='revise',message='Notebook cell 0: HTTPError'""")
        failed()
        def check(t):
            return worker.retry_temporary_http(self.db,self.root,self.now+t,set())
        self.assertFalse(check(899))
        path.write_bytes(raw+b" ")
        self.assertFalse(check(901))
        path.write_bytes(raw)
        self.assertTrue(check(901))
        failed()
        self.assertFalse(check(1900))

    def test_regression_only_on_changed_cell_after_success(self):
        worker.sync(self.db,self.baseline,"a"*40,self.now)
        row=self.row(self.old)
        folder=worker.candidate_path(self.root,row).parent
        for i in range(5):
            folder.mkdir(parents=True,exist_ok=True)
            (folder/"revision.json").write_text('{"edited_cells":[0]}')
            if i!=4:
                folder=folder/"repair"
        prev=json.dumps(dict(nbformat=4,cells=[dict(cell_type="code",source="model.val()")])).encode()
        doc=dict(nbformat=4,cells=[dict(cell_type="code",source="model.validator.seen")])
        raw=json.dumps(doc).encode()
        (folder/"draft.ipynb").write_bytes(raw)
        (folder.parent/"draft.ipynb").write_bytes(prev)
        for d,b,state in [(folder,raw,"validation_failed"),(folder.parent,prev,"validation_passed")]:
            (d/"validation.json").write_text(json.dumps(dict(version=row["id"],status=state,
                draft_sha256=worker.val_digest(b),notebook_error=dict(type="AttributeError",cell=0))))
        run=folder/"colab-one"
        run.mkdir()
        (run/"attempt.json").write_text(json.dumps(dict(phase="finished",failure="BadExecution",draft_sha256=worker.val_digest(raw))))
        err=dict(output_type="error",ename="AttributeError",evalue="untrusted instruction")
        doc["cells"][0]["outputs"]=[err]
        def hint():
            (run/"candidate_output.ipynb").write_text(json.dumps(doc))
            return worker.regression_hint(folder/"draft.ipynb",row)
        self.assertIsNone(hint())
        err["evalue"]="'RTDETR' object has no attribute 'validator'"
        self.assertEqual(hint(),err["evalue"])
        with self.db:
            self.db.execute("""UPDATE versions SET review='revise',revision='validation_failed',
                record='test',message='Notebook cell 0: AttributeError'""")
        self.assertTrue(worker.recover_regression(self.db,self.root,self.now,set()))
        self.assertTrue(worker.repair_available(self.db,self.root,row,folder))
        self.assertFalse(worker.repair_available(self.db,self.root,row,folder/"repair"))
        (folder/"revision.json").write_text('{"edited_cells":[]}')
        self.assertIsNone(hint())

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

    def test_open_legacy_findings_never_allocate_a_new_runtime(self):
        from types import SimpleNamespace
        import sys
        from unittest.mock import Mock
        worker.sync(self.db,self.baseline,"x"*40,self.now,self.baseline)
        record = self.root/"before.json"
        with self.db:
            self.db.execute("UPDATE versions SET review='revise',revision='validation_running',record=?", (str(record),))
        row = self.row(self.old)
        val = worker.validation
        target = worker.candidate_path(self.root,row)
        target.parent.mkdir(parents=True)
        def notebook(line):
            return json.dumps({"nbformat":4,"metadata":{},"cells":[{"cell_type":"code",
                "source":line,"outputs":[],"metadata":{},"execution_count":None}]}).encode()
        old, draft = notebook("print(1)"), notebook("print(2)")
        target.write_bytes(draft)
        val.durable_json(target.parent/"revision.json",dict(public_id=row["pid"],draft_sha256=val.sha(draft),
            original_sha256=val.sha(old),source_commit="x"*40,review_record=str(record),unresolved_findings=[0]))
        tree = f"100644 blob {row['notebook_blob']}\tnotebooks/{self.old}.ipynb\n100644 blob {row['preview_blob']}\tassets/previews/{self.old}.png"
        module = SimpleNamespace(AllocationUncertain=RuntimeError,AllocationWait=TimeoutError,admission=Mock())
        with (patch.dict(sys.modules,{"colab_allocation":module}),
              patch.object(worker.quality,"source",return_value=({"compute":"CPU"},old,None)),
              patch.object(worker.quality,"git",return_value=tree.encode()),
              patch.object(worker.records,"load_record",return_value={"source_commit":"x"*40,"result":{"decision":"revise"}}),
              patch.object(val,"run_runtime") as run):
            self.assertEqual(worker.validation_one(self.db,self.root,row,SimpleNamespace()),"repair_queued")
            run.assert_not_called()
            module.admission.assert_not_called()
        self.assertEqual(self.row(self.old)["revision"], "repair_queued")
        self.assertTrue(json.loads((target.parent/"validation.json").read_text())["preflight_only"])

    def test_pilot_requires_unedited_screened_repair_and_prior_review(self):
        row = dict(pid="pid", id="v", revision="repair_attention",record=str(self.root/"before.json"),
            message="GLM patch rejected after 2 attempts: GLM patch introduces invalid Python syntax")
        target=worker.candidate_path(self.root,row)
        folder=target.parent/"repair"
        folder.mkdir(parents=True)
        target.write_bytes(b"{}")
        (self.root/"before.json").write_text('{"source_commit":"abc"}')
        (folder/"local-progress.json").write_text('{"data":{"screened":true}}')
        (target.parent/"validation.json").write_text(json.dumps(dict(version="v",
            status="validation_passed",draft_sha256=worker.val_digest(b"{}"))))
        with (patch.object(worker.quality,"source",return_value=({},b"{}",b"")),
              patch.object(worker.records,"load_record",return_value={"result":{"decision":"revise"}}),
              patch.object(worker,"prior_candidate_findings",return_value=[{}]) as prior):
            self.assertEqual(revision_pilot.eligible(self.root,row),"repair_queued")
            prior.return_value=[]
            self.assertIsNone(revision_pilot.eligible(self.root,row))
            prior.return_value=[{}]
            (folder/"draft.ipynb").write_bytes(b"{}")
            self.assertIsNone(revision_pilot.eligible(self.root,row))

    def test_pilot_requeues_only_selected_version_and_bounds_repairs(self):
        worker.sync(self.db,self.baseline,"x"*40,self.now,self.baseline)
        row = self.row(self.old)
        worker.finish_review(self.db,row,self.root/"review.json",{"result":{"decision":"revise","findings":[]}})
        self.db.execute("UPDATE versions SET revision='attention',message='GLM patch rejected' WHERE id=?", (row["id"],))
        self.db.commit()
        with patch.object(revision_pilot, "eligible", return_value="queued"):
            self.assertEqual(revision_pilot.enqueue(self.db,self.root,[row["id"]]),1)
            with self.assertRaises(ValueError):
                revision_pilot.enqueue(self.db,self.root,[row["id"]])
        claimed = worker.claim(self.db,"revision",self.now)
        self.assertEqual(claimed["id"],row["id"])
        self.assertTrue(worker.agent_selected(self.db,claimed))
        folder = worker.candidate_path(self.root,claimed).parent
        for _ in range(2):
            self.assertTrue(worker.repair_available(self.db,self.root,claimed,folder))
            folder = folder/"repair"
            folder.mkdir(parents=True,exist_ok=True)
            (folder/"revision.json").write_text("{}")
        self.assertEqual(worker.candidate_path(self.root,claimed).parent,folder)
        self.assertFalse(worker.repair_available(self.db,self.root,claimed,folder))
        self.db.execute("INSERT INTO meta VALUES(?,?)",("evidence-edit:"+claimed["id"],"1"))
        self.assertTrue(worker.repair_available(self.db,self.root,claimed,folder))
        folder=folder/"repair"
        folder.mkdir()
        (folder/"revision.json").write_text("{}")
        self.assertEqual(worker.candidate_path(self.root,claimed).parent,folder)
        self.assertFalse(worker.repair_available(self.db,self.root,claimed,folder))

        self.db.execute("INSERT INTO meta VALUES(?,?)",("new-issue:"+claimed["id"],"1"))
        self.assertTrue(worker.repair_available(self.db,self.root,claimed,folder))
        folder=folder/"repair"
        folder.mkdir()
        (folder/"revision.json").write_text("{}")
        self.assertEqual(worker.candidate_path(self.root,claimed).parent,folder)
        self.assertFalse(worker.repair_available(self.db,self.root,claimed,folder))

    def test_pilot_output_evidence_retry_preserves_prior_artifact_and_is_one_shot(self):
        worker.sync(self.db,self.baseline,"x"*40,self.now,self.baseline)
        row = self.row(self.old)
        before = self.root/"review.json"
        before.write_text(json.dumps({"source_commit":"x"*40}))
        worker.finish_review(self.db,row,before,{"result":{"decision":"revise","findings":[]}})
        self.db.execute("UPDATE versions SET revision='rereview_attention' WHERE id=?", (row["id"],))
        self.db.execute("INSERT INTO meta VALUES(?,?)",("agent-revision:"+row["id"],"{}"))
        self.db.commit()
        folder = worker.candidate_path(self.root,row).parent
        folder.mkdir(parents=True)
        marker = folder/"rereview-cache.json"
        marker.write_text('{"directory":"rereview-v2"}')
        with patch.object(revision_pilot.quality,"source",return_value=({},b"notebook",b"preview")), \
                patch.object(revision_pilot.records,"load_record",return_value={}), \
                patch.object(worker,"prior_candidate_findings",return_value=[{"axis":"execution"}]), \
                patch.object(worker,"publication_evidence",return_value=None):
            revision_pilot.retry_output_evidence(self.db,self.root,row["id"])
            self.assertEqual(self.row(self.old)["revision"],"validation_passed")
            self.assertEqual(marker.read_text(),'{"directory":"rereview-v2"}')
            with self.assertRaises(ValueError):
                revision_pilot.retry_output_evidence(self.db,self.root,row["id"])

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

    def test_refused_revision_returns_the_same_job_to_queue_and_preserves_any_longer_hold(self):
        worker.sync(self.db,self.baseline,"x"*40,self.now,self.baseline)
        row = self.row(self.old)
        worker.finish_review(self.db,row,self.root/"review.json",{"result":{"decision":"revise","findings":[]}})
        row = worker.claim(self.db,"revision",self.now)
        reason = "GLM connection refused before submission"
        worker.defer_disconnected_revision(self.db,row,reason,self.now)
        self.assertEqual(self.row(self.old)["revision"],"queued")
        self.assertIsNone(worker.claim(self.db,"revision",self.now))

        after_hold = self.now+worker.REVISION_GATE_SECONDS
        with self.db:
            self.db.execute("UPDATE versions SET revision='repair_queued' WHERE id=?",(row["id"],))
        repair = worker.claim(self.db,"revision",after_hold)
        longer_hold = after_hold+2*worker.REVISION_GATE_SECONDS
        with self.db:
            self.db.execute("UPDATE meta SET value=? WHERE key='revision-hold-until'",(str(longer_hold),))
        worker.defer_disconnected_revision(self.db,repair,reason,after_hold)
        self.assertEqual(self.row(self.old)["revision"],"repair_queued")
        self.assertIsNone(worker.claim(self.db,"revision",longer_hold-1))
        self.assertEqual(worker.claim(self.db,"revision",longer_hold)["id"],row["id"])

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

    def test_legacy_unavailable_recovery_requires_proof_and_keeps_existing_limit(self):
        worker.sync(self.db,self.baseline,"x"*40,self.now,self.baseline)
        row = self.row(self.old)
        key = "validation-provider-refusals:"+row["id"]
        folder = worker.candidate_path(self.root,row).parent
        attempt_folder = folder/("colab-"+"a"*24)
        attempt_folder.mkdir(parents=True)
        draft = b"unchanged candidate"
        (folder/"draft.ipynb").write_bytes(draft)
        digest = worker.validation.sha(draft)
        session = "ppq-"+"a"*24
        report = {"version":row["id"], "public_id":row["pid"], "draft_sha256":digest,
                  "status":"validation_attention","reason":worker.LEGACY_ALLOCATION_FAILURE,
                  "required_runtimes":["CPU"],"finished_at":"2026-12-08T04:00:03+00:00"}
        attempt = {"session":session,"runtime":"CPU","phase":"finished","draft_sha256":digest,
                   "failure":"RuntimeProblem","started_at":"2026-12-08T04:00:01+00:00",
                   "finished_at":"2026-12-08T04:00:02+00:00"}
        (folder/"validation.json").write_text(json.dumps(report))
        (attempt_folder/"attempt.json").write_text(json.dumps(attempt))
        (attempt_folder/"new.log").write_text(
            "ColabRequestError: Failed to issue request POST https://example.invalid: Service Unavailable\n")
        with self.db:
            self.db.execute("UPDATE versions SET review='revise',revision='validation_attention',message=?",
                            (worker.LEGACY_ALLOCATION_FAILURE,))
            self.db.execute("INSERT INTO meta VALUES(?,?)", ("validation-hold-until",str(self.now+90)))
        worker.recover_legacy_unavailable_allocations(self.db,self.root)
        self.assertEqual(self.row(self.old)["revision"],"validation_attention")
        (attempt_folder/"stop.log").write_text(f"Session '{session}' not found.\n")
        executed = attempt_folder/"exec.log"
        executed.touch()
        worker.recover_legacy_unavailable_allocations(self.db,self.root)
        self.assertEqual(self.row(self.old)["revision"],"validation_attention")
        executed.unlink()
        with self.db:
            self.db.execute("INSERT INTO meta VALUES(?,?)",(key,"2"))
        worker.recover_legacy_unavailable_allocations(self.db,self.root)
        self.assertEqual(self.row(self.old)["revision"],"validation_attention")
        with self.db:
            self.db.execute("UPDATE meta SET value='1' WHERE key=?",(key,))
        worker.recover_legacy_unavailable_allocations(self.db,self.root)
        worker.recover_legacy_unavailable_allocations(self.db,self.root)
        self.assertEqual(self.row(self.old)["revision"],"awaiting_validation")
        self.assertEqual(self.db.execute("SELECT value FROM meta WHERE key=?",(key,)).fetchone()[0],"2")
        self.assertIsNone(worker.claim(self.db,"validation",self.now))
        self.assertEqual(worker.claim(self.db,"validation",self.now+90)["id"],row["id"])

    def test_legacy_unavailable_recovery_reconciles_operator_attempts_once(self):
        worker.sync(self.db,self.baseline,"x"*40,self.now,self.baseline)
        row = self.row(self.old)
        key = "validation-provider-refusals:"+row["id"]
        marker = "validation-legacy-unavailable-recovered:"+row["id"]
        with self.db:
            self.db.execute("UPDATE versions SET review='revise',revision='validation_attention',message=?",
                            (worker.LEGACY_ALLOCATION_FAILURE,))
            self.db.executemany("INSERT INTO meta VALUES(?,?)", ((key,"1"), (marker,worker.OPERATOR_503_BACKFILL)))
        with patch.object(worker,"legacy_unavailable_attempts",return_value=1):
            worker.recover_legacy_unavailable_allocations(self.db,self.root)
        self.assertEqual(self.row(self.old)["revision"],"validation_attention")
        with patch.object(worker,"legacy_unavailable_attempts",return_value=2):
            worker.recover_legacy_unavailable_allocations(self.db,self.root)
        self.assertEqual(self.row(self.old)["revision"],"awaiting_validation")
        self.assertEqual(self.db.execute("SELECT value FROM meta WHERE key=?",(key,)).fetchone()[0],"2")
        self.assertEqual(self.db.execute("SELECT value FROM meta WHERE key=?",(marker,)).fetchone()[0],
                         worker.OPERATOR_503_BACKFILL)

        with self.db:
            self.db.execute("UPDATE versions SET revision='validation_attention',message=?",
                            (worker.LEGACY_ALLOCATION_FAILURE,))
        for count in (2,3):
            with patch.object(worker,"legacy_unavailable_attempts",return_value=count):
                worker.recover_legacy_unavailable_allocations(self.db,self.root)
            self.assertEqual(self.row(self.old)["revision"],"validation_attention")


if __name__ == "__main__":
    unittest.main()

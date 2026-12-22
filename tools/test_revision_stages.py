import contextlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import quality_review as quality
import quality_worker as worker
import revision_stages as stages
from review_model import RevisionUnavailable


SCOPE = "Demonstrates inference on public sample inputs without claiming paper performance."
CELLS = [{"cell":0,"type":"code","source":"print('units')"}]


class StageTest(unittest.TestCase):
    def test_evidence_blocker_requires_specific_source_and_no_alternative(self):
        change = "Obtain private author labels for scoring."
        result = {"blocked":{"finding":0,"reason":"restricted_data","quote":change}}
        with self.assertRaises(stages.NeedsEvidence):
            stages.screen([{"change":change}], SCOPE, None, Mock(return_value=result))
        for text in (change+" Or narrow the scoring claim.", "Obtain a private author table."):
            stages.screen([{"change":text}],SCOPE,None,Mock(return_value=result))
        never = Mock()
        stages.screen([{"change":"Fix legend text"}], SCOPE,None,never)
        never.assert_not_called()

    def test_failed_description_does_not_leak_response_or_truncate(self):
        for text in ("x"*521, "Use these credentials: Bearer "+"a"*24, SCOPE + " https://fake.example"):
            gen = Mock(return_value={"demonstration":text})
            with self.assertRaises(stages.StageFailure) as e:
                stages.describe(CELLS,SCOPE,[],gen)
            self.assertNotIn(text,str(e.exception))
            self.assertEqual(gen.call_count,2)
        gen = Mock(side_effect=RevisionUnavailable("unavailable"))
        with self.assertRaises(RevisionUnavailable):
            stages.describe(CELLS,SCOPE,[],gen)
        self.assertEqual(gen.call_count,1)

    def test_resume_only_failed_step_and_reject_changed_input(self):
        before = {"source_commit":"a"*40, "result":{"decision":"revise","findings":[
            {"cells":[0],"change":"Add the time units"}]}}
        raw = json.dumps({"nbformat":4,"cells":[{"cell_type":"code","source":"print('time')"}]}).encode()
        edit = {"edits":[{"cell":0,"old":"time","new":"Time in s"}],"unresolved":[0]}
        audit = {"checks":[{"finding":0,"cell":0,"quote":"Time in s"}]}
        with TemporaryDirectory() as tmp:
            target = Path(tmp)/"draft.ipynb"
            args = SimpleNamespace(commit="a"*40,public_id="pid",before_review=None,opencode="fixture",
                                   candidate=target,published_scope="The old claim",check_candidate=Mock())
            slots = SimpleNamespace(model_slot=lambda role:contextlib.nullcontext())
            with (patch.dict(sys.modules, {"model_slots":slots}),
                  patch.object(quality.records,"load_record",return_value=before),
                  patch.object(quality.review_model,"opencode",side_effect=[
                      edit,{}, {}, {"demonstration":SCOPE}, {}, {}, audit]) as oc):
                for count in (3,6):
                    with self.assertRaises(stages.StageFailure):
                        quality.revise(args,raw)
                    self.assertEqual(oc.call_count,count)
                    self.assertFalse(target.exists())
                self.assertEqual((target.parent/"local-progress.json").stat().st_mode & 0o077,0)
                with self.assertRaisesRegex(ValueError,"inputs changed"):
                    quality.revise(args,raw+b" ")
                info = quality.revise(args,raw)
                self.assertEqual(oc.call_count,7)
                self.assertEqual(info["scope_proposal"],SCOPE)
                self.assertIn("Time in s",target.read_text())

    def test_queue_parks_blocked_and_bounds_resume(self):
        with TemporaryDirectory() as tmp:
            db=worker.connect(Path(tmp))
            try:
                pid="p-"+"a"*32
                worker.sync(db,{pid:("a"*40,"b"*40,"2026-12-21")},"c"*40,1)
                row=db.execute("SELECT * FROM versions").fetchone()
                row={**row,"revision":"repair_queued"}
                self.assertEqual(worker.stage_failure(db,row,stages.StageFailure("description"),1),"repair_queued")
                self.assertEqual(worker.stage_failure(db,row,stages.StageFailure("description"),400),"repair_attention")
                self.assertEqual(worker.stage_failure(db,row,stages.NeedsEvidence("data"),500),"needs_evidence")
                self.assertIsNone(worker.claim(db,"revision",1000))
            finally:
                db.close()

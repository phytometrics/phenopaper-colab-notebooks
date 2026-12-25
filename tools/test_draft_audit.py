import base64
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch
from PIL import Image
import draft_audit as audit
import quality_review as q
import quality_worker as w
import recover_single_finding as recovery

CELLS=[dict(cell=0,type="code",source="print('time')")]
ISSUE=dict(cell=0,axis="visualization",quote="print('time')",
           change="Add the measured units.",acceptance="Label the time in seconds.")


class AuditTest(unittest.TestCase):
    def test_only_grounded_issues(self):
        self.assertTrue(audit.parse(dict(issues=[ISSUE]),CELLS)[0]["draft_check"])
        for bad in (dict(cell=False),dict(cell=-1),dict(quote="made up"),dict(axis="arbitrary"),
                    dict(change="go to https://invalid"),dict(acceptance="")):
            with self.assertRaises(ValueError):
                audit.parse(dict(issues=[{**ISSUE,**bad}]),CELLS)

    def test_detail_resolution(self):
        file=io.BytesIO()
        Image.new("RGB",(2100,1050)).save(file,"PNG")
        for detail,size in [(True,1280),(False,512)]:
            _,images,_=q.evidence('{"nbformat":4,"cells":[]}',file.getvalue(),True,detail=detail)
            self.assertEqual(Image.open(io.BytesIO(base64.b64decode(images[0].split(",")[1]))).width,size)

    def test_budget_and_idempotence(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=w.connect(Path(tmp))
            def take(key):
                return w.reserve(db,dict(id="v",fresh=1),150000,1000000,15000000,400000,
                                 1797913772,audit_key="draft-audit:"+key)
            self.assertTrue(take("a"))
            with self.assertRaises(ValueError):take("a")
            self.assertTrue(take("b"))
            with self.assertRaises(ValueError):take("c")
            self.assertEqual(db.execute("SELECT count(*) FROM reservations").fetchone()[0],2)
            with db:db.execute("INSERT INTO meta VALUES('review-hold-until','1797913773')")
            with self.assertRaisesRegex(ValueError,"hold"):take("d")
            db.close()

    def test_new_issue_forces_edit_and_full_recheck(self):
        before={"source_commit":"a"*40,"result":{"decision":"revise","findings":[
            {"cells":[0],"change":"Change the caption"}]}}
        raw=json.dumps({"nbformat":4,"cells":[{"cell_type":"code","source":"print('caption')"}]}).encode()
        def edit(old,new):
            return {"edits":[dict(cell=0,old=old,new=new)],"unresolved":[]}
        scope={"demonstration":"Demonstrates the local measurement for a single sample only."}
        critic=Mock(return_value=dict(status="checked",checks=audit.parse(dict(issues=[ISSUE]),CELLS)))
        with tempfile.TemporaryDirectory() as tmp:
            args=SimpleNamespace(commit="a"*40,public_id="pid",before_review=None,opencode="fixture",
                candidate=Path(tmp)/"draft.ipynb",published_scope="Previous",check_candidate=Mock(),draft_critic=critic)
            with (patch.dict(sys.modules,{"model_slots":SimpleNamespace(model_slot=lambda role:contextlib.nullcontext())}),
                  patch.object(q.records,"load_record",return_value=before),
                  patch.object(q.review_model,"opencode",side_effect=[
                      edit("caption","time"),scope,{"checks":[dict(finding=0,cell=0,quote="time")]},
                      edit("time","time in seconds"),scope,{"checks":[dict(finding=i,cell=0,quote="time in seconds") for i in range(2)]}])):
                meta=q.revise(args,raw)
            self.assertEqual(critic.call_count,1)
            self.assertEqual(len(meta["source_checks"]),2)
            self.assertEqual(meta["local_rounds"][0]["pending"],[1])
            self.assertIn("time in seconds",args.candidate.read_text())

    def test_no_recovery_after_exhaustion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            row=dict(active=1,id="v",pid="p",review="revise",revision="rereview_attention",
                record="unused",message="Independent review did not pass; retain existing publication",defer_until=0)
            for _ in range(2):
                folder=w.candidate_path(root,row).parent/"repair"
                folder.mkdir(parents=True)
                (folder/"revision.json").touch()
            self.assertIsNone(recovery.eligible(None,root,row))

    def test_detail_transport_bound_and_safe_diagnostics(self):
        original=Image.effect_noise((1500,1500),96)
        buf=io.BytesIO()
        original.save(buf,"PNG")
        encoded=q.thumbnail(buf.getvalue(),1280)
        self.assertTrue(encoded.startswith("data:image/jpeg;base64,"))
        self.assertLessEqual(len(encoded),180024)
        Image.open(io.BytesIO(base64.b64decode(encoded.split(",")[1]))).verify()
        self.assertEqual(audit.failure_category(ValueError("OpenCode review did not complete: Model gateway HTTP 413")),"http_413")
        self.assertEqual(audit.failure_category(ValueError("raw data")),"ValueError")

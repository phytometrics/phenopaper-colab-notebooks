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
        changes=iter(["print('time')", "print('time in seconds')"])
        def edit(root,*_):
            (root/"cells/cell-0000.txt").write_text(next(changes))
        scope={"demonstration":"Demonstrates the local measurement for a single sample only."}
        critic=Mock(return_value=dict(status="checked",checks=audit.parse(dict(issues=[ISSUE]),CELLS)))
        with tempfile.TemporaryDirectory() as tmp:
            args=SimpleNamespace(commit="a"*40,public_id="pid",before_review=None,opencode="fixture",
                candidate=Path(tmp)/"draft.ipynb",published_scope="Previous",check_candidate=Mock(),draft_critic=critic)
            with (patch.dict(sys.modules,{"model_slots":SimpleNamespace(model_slot=lambda role:contextlib.nullcontext())}),
                  patch.object(q.records,"load_record",return_value=before),
                  patch.object(q.revision_agent,"run_agent",side_effect=edit),
                  patch.object(q.review_model,"opencode",side_effect=[
                      scope,{"checks":[dict(finding=0,cell=0,quote="time")]},
                      scope,{"checks":[dict(finding=i,cell=0,quote="time in seconds") for i in range(2)]}])):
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

    def test_explicit_related_cells(self):
        doc={"cells":[{"cell_type":k} for k in ("markdown","raw","code","markdown","code")]}
        item={"cells":[3],"draft_check":True,
              "change":"Fix cells 0 and 3, then cell 2. Ignore cells 1, 3 and 79. Use 4 units."}
        linked=q.revision_loop.linked_edits([item],doc)
        self.assertEqual(linked[0]["cells"],[3,0,2])
        self.assertEqual(item["cells"],[3])
        self.assertEqual(q.revision_loop.linked_edits([{**item,"draft_check":False}],doc)[0]["cells"],[3])

    def test_only_one_final_local_issue_can_receive_targeted_patch(self):
        for advisory in (True,False):
            item={"draft_check":advisory,"cells":[0]}
            work=Mock(data={})
            work.save=lambda **values:work.data.update(values)
            meta=dict(unresolved_findings=[],edited_cells=[0],patch_protocol=2)
            edit=Mock(return_value=({"cells":[]},meta))
            check=Mock(side_effect=[("scope",f,[]) for f in ([0,1],[0],[1],[])])
            run=lambda:q.revision_loop.iterate(b"{}",[{},item],"scope",edit,check,progress=work)
            if advisory:
                run()
                self.assertEqual(edit.call_count,4)
                self.assertEqual(edit.call_args.args[1:],([item],3))
            else:
                with self.assertRaisesRegex(q.review_model.RevisionOutputError,"after 3 rounds"):
                    run()
                self.assertEqual(edit.call_count,3)

    def test_stale_run_claims(self):
        def doc(s):
            return dict(cells=[dict(cell_type="markdown",source=[s])])
        for text in ("The checks are **pending re-execution**.", "This revision has not yet been run.",
                     "本改訂（図のみ）は再実行前で未検証です。"):
            with self.assertRaisesRegex(q.review_model.RevisionOutputError,"Cell 0"):
                q.stages.reject_new_pending(doc(""),doc(text))
            q.stages.reject_new_pending(doc(text),doc(text))
        for valid in ("This notebook checks the CSVs in cell 17.", "The full training has not yet been run.",
                      "この版では表の一致を検証します。", "Calibration remains unverified."):
            q.stages.reject_new_pending(doc(""),doc(valid))

    def test_contract_does_not_depend_on_notebook_text(self):
        prompt=audit.prompt(CELLS,"Demo",[],None,[],[])
        self.assertIn("JSON object",prompt)
        self.assertIn("8-450",prompt)
        take=Mock()
        with patch.object(q.review_model,"upstream") as send:
            with self.assertRaisesRegex(ValueError,"Missing JSON"):
                q.review_model.complete_console("fixture",'Return only {"issues":[]}',[],"dummy",
                    budget=(None,2,10),reserve_call=take)
            take.assert_not_called()
            send.assert_not_called()
            send.return_value=dict(model="fixture",status="completed",output=[dict(type="message",
                content=[dict(type="output_text",text='{"issues":[]}')])])
            q.review_model.complete_console("fixture",prompt,[],"dummy",budget=(None,2,10),
                                            reserve_call=take,max_output=512)
            self.assertEqual(send.call_args.args[1]["max_output_tokens"],512)
            take.assert_called_once_with((len(prompt.encode())+256)*2+512*10)
            for cap in (0,True,4097):
                with self.assertRaises(ValueError):
                    q.review_model.reserve_amount(prompt,0,2,10,max_output=cap)

    def test_length_isolated_without_cutting_text_or_relaxing_safety(self):
        exact={**ISSUE,"change":"x"*450}
        long={**ISSUE,"change":"x"*504}
        second={**ISSUE,"acceptance":"y"*552}
        checks=audit.parse({"issues":[long,exact,{**second,"quote":"old draft excerpt"}]},CELLS)
        self.assertEqual([c["change"] for c in checks],["x"*450])
        self.assertEqual(audit.parse({"issues":[]},CELLS),[])
        with self.assertRaisesRegex(ValueError,"exceed"):
            audit.parse({"issues":[long,second]},CELLS)
        with self.assertRaisesRegex(ValueError,"Invalid draft correction"):
            audit.parse({"issues":[exact,{**long,"acceptance":"https://bad.example"}]},CELLS)

import unittest
from unittest.mock import Mock
from pathlib import Path

import quality_worker as worker
import revision_loop as loop
from review_model import RevisionOutputError, RevisionUnavailable

SCOPE = "Demonstrates inference on a small repository sample."
FINDINGS = [{"change":"label x axis"}, {"change":"fix the published scope"}]
CELLS = [{"source":"ax.set_xlabel('Time in s')"}]
META = {"unresolved_findings":[0],"edited_cells":[0],"patch_protocol":2}


class RevisionLoopTest(unittest.TestCase):
    def test_failed_patch_switches_to_agent_without_skipping_checks(self):
        edit = Mock(side_effect=[RevisionOutputError("patch rejected"), ({"cells":CELLS}, META)])
        inspect = Mock(return_value=(SCOPE,[],[]))
        loop.iterate(b"{}",FINDINGS,SCOPE,edit,inspect)
        self.assertEqual([call.args[2] for call in edit.call_args_list],[False,True])
        inspect.assert_called_once_with({"cells":CELLS},SCOPE,[0])
        edit = Mock(side_effect=RevisionOutputError("GLM found no safe automatic edit; manual revision needed"))
        with self.assertRaisesRegex(RevisionOutputError,"no safe"):
            loop.iterate(b"{}",FINDINGS,SCOPE,edit,inspect)
        self.assertEqual(edit.call_count,1)

    def test_legacy_focus_requires_consistent_identity_and_ids(self):
        common = dict(public_id="p",draft_sha256="d",source_commit="c",review_record="r",
                      unresolved_findings=[1])
        report = dict(common,preflight_only=True)
        self.assertEqual(worker.legacy_focus(report,common,2),[1])
        for key in common:
            self.assertIsNone(worker.legacy_focus(report,{**common,key:None},2))
        for ids in ([True],[2],[-1],[1,1],[],[0,1],None):
            self.assertIsNone(worker.legacy_focus(dict(report,unresolved_findings=ids),
                dict(common,unresolved_findings=ids),2))
        self.assertIsNone(worker.legacy_focus(common,common,2))

    def test_focused_edit_remaps_indexes_and_rechecks_earlier_work(self):
        edit=Mock(return_value=({"cells":CELLS},META))
        inspect=Mock(side_effect=[(SCOPE,[0],[]),(SCOPE,[],[])])
        loop.iterate(b"{}",FINDINGS,SCOPE,edit,inspect,initial_active=[1])
        self.assertEqual([c.args[1] for c in edit.call_args_list],[[FINDINGS[1]],[FINDINGS[0]]])
        self.assertEqual([c.args[2] for c in inspect.call_args_list],[[1],[0]])

    def test_scope_and_cited_code(self):
        checks = [{"finding":0,"cell":0,"quote":"Time in s"},
                  {"finding":1,"cell":-1,"quote":"small repository sample"}]
        result = {"demonstration":SCOPE,"checks":checks}
        self.assertEqual(loop.audit(result,CELLS,FINDINGS)[1],[])
        checks[0]["quote"] = "invented"
        self.assertEqual(loop.audit(result,CELLS,FINDINGS)[1],[0])
        checks[0].update(cell=-1,quote="small repository sample")
        self.assertEqual(loop.audit(result,CELLS,FINDINGS)[1],[0])
        checks.pop()
        with self.assertRaises(ValueError):
            loop.audit(result,CELLS,FINDINGS)

    def test_local_limited_retry_and_refocus(self):
        edit = Mock(return_value=({"cells":CELLS}, META))
        inspect = Mock(side_effect=[(SCOPE,[1],[]),(SCOPE,[1],[]),(SCOPE,[],[])])
        doc, info = loop.iterate(b"{}",FINDINGS,SCOPE,edit,inspect)
        self.assertEqual(edit.call_args.args[1], FINDINGS[1:])
        self.assertTrue(edit.call_args.args[2])
        self.assertEqual(info["unresolved_findings"], [])
        self.assertEqual(info["scope_proposal"], SCOPE)
        self.assertEqual(len(info["local_rounds"]),3)
        self.assertEqual(inspect.call_args.args[2],[1])

    def test_block_incomplete_and_propagate_outage(self):
        edit = Mock(return_value=({"cells":CELLS}, META))
        with self.assertRaisesRegex(RevisionOutputError,"pending"):
            loop.iterate(b"{}",FINDINGS,SCOPE,edit,lambda *_:(SCOPE,[0],[]))
        self.assertEqual(edit.call_count,3)
        edit = Mock(side_effect=RevisionUnavailable("provider"))
        with self.assertRaises(RevisionUnavailable):
            loop.iterate(b"{}",FINDINGS,SCOPE,edit,Mock())
        self.assertEqual(edit.call_count,1)

    def test_distinct_scope_cache_and_reject_markup(self):
        self.assertNotEqual(worker.rereview_cache(Path("."),None,SCOPE), worker.rereview_cache(Path("."),None))
        for value in (SCOPE+" https://example.org", SCOPE+" |", SCOPE+" <script>", ""):
            with self.assertRaises(ValueError):
                loop.scope_text(value)

    def test_oversize_stream_does_not_remove_source_or_bypass_secret_check(self):
        import quality_review as quality
        cells = [{"cell":0, "type":"code", "source":"print(123)", "outputs":["a"*100000]}]
        findings = [{"cells":[0],"change":"Show the unit"}]
        self.assertIn("print(123)",quality.revision_prompt(cells,findings))
        cells[0]["outputs"].append(" Bearer " + "x"*24)
        with self.assertRaises(ValueError):
            quality.revision_prompt(cells,findings)

    def test_real_patch_audit_boundary(self):
        import contextlib
        import json
        import sys
        import tempfile
        from types import SimpleNamespace
        from unittest.mock import patch
        import quality_review as quality
        before = {"source_commit":"a"*40, "result":{"decision":"revise","findings":[
            {"cells":[0],"change":"Add the time units"}]}}
        raw = json.dumps({"nbformat":4,"cells":[{"cell_type":"code","source":"print('time')"}]}).encode()
        edit = {"edits":[{"cell":0,"old":"time","new":"Time in s"}],"unresolved":[0]}
        audit = {"demonstration":SCOPE,"checks":[{"finding":0,"cell":0,"quote":"Time in s"}]}
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)/"draft.ipynb"
            args = SimpleNamespace(commit="a"*40,public_id="pid",before_review=None,opencode="fixture",
                                   candidate=target,published_scope="The old claim",check_candidate=Mock())
            slots = SimpleNamespace(model_slot=lambda role:contextlib.nullcontext())
            with (patch.dict(sys.modules, {"model_slots":slots}),
                  patch.object(quality.records,"load_record",return_value=before),
                  patch.object(quality.review_model,"opencode",side_effect=[quality.review_model.RevisionOutputError("invalid patch"),edit,{"demonstration":SCOPE},{"checks":audit["checks"]}]) as oc):
                info = quality.revise(args, raw)
            self.assertEqual(oc.call_count,4)
            with patch.object(quality.review_model,"complete_glm") as complete:
                for call in oc.call_args_list:
                    call.args[2]()
                self.assertEqual([call.args[2] for call in complete.call_args_list],
                                 ["high", "xhigh", "low", "low"])
            self.assertEqual(info["scope_proposal"],SCOPE)
            self.assertEqual(info["unresolved_findings"],[])
            self.assertTrue(target.is_file())

    def test_mixed_batch_preserves_cells_and_indices(self):
        import contextlib
        import json
        import sys
        import tempfile
        from types import SimpleNamespace
        from unittest.mock import patch
        import quality_review as quality
        before = {"source_commit":"a"*40, "result":{"decision":"revise","findings":[
            {"cells":[0],"change":"Add the time units"},{"cells":[1],"change":"Fix caption","priority":"critical"}]}}
        raw = json.dumps({"nbformat":4,"cells":[{"cell_type":"code","source":"print('time')"},{"cell_type":"markdown","source":"Time label"}]}).encode()
        edit = {"edits":[{"cell":0,"old":"time","new":"Time in s"}],"unresolved":[0]}
        caption = {"edits":[{"cell":1,"old":"Time label","new":"Time in seconds"}],"unresolved":[]}
        audit = {"demonstration":SCOPE,"checks":[{"finding":0,"cell":0,"quote":"Time in s"},{"finding":1,"cell":1,"quote":"Time in seconds"}]}
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)/"draft.ipynb"
            args = SimpleNamespace(commit="a"*40,public_id="pid",before_review=None,opencode="fixture",
                                   candidate=target,published_scope="The old claim",check_candidate=Mock())
            slots = SimpleNamespace(model_slot=lambda role:contextlib.nullcontext())
            with (patch.dict(sys.modules, {"model_slots":slots}),
                  patch.object(quality.records,"load_record",return_value=before),
                  patch.object(quality.review_model,"opencode",side_effect=[{"claims":[]},caption,edit,{"demonstration":SCOPE},{"checks":audit["checks"]}]) as oc):
                info = quality.revise(args, raw)
            self.assertEqual(oc.call_count,5)
            with patch.object(quality.review_model,"complete_glm") as complete:
                for call in oc.call_args_list:
                    call.args[2]()
                self.assertEqual([call.args[2] for call in complete.call_args_list],
                                 ["low", "low", "high", "low", "low"])
            self.assertEqual(info["scope_proposal"],SCOPE)
            self.assertEqual(info["unresolved_findings"],[])
            self.assertEqual(info["edited_cells"],[0,1])
            self.assertEqual(info["local_rounds"][0]["author_open"],[0])
            self.assertEqual(json.loads(target.read_text())["cells"][1]["source"],"Time in seconds")

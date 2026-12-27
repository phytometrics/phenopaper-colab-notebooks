import json
from pathlib import Path
import re
import tempfile
import unittest

import quality_review as quality
import revision_agent as agent
import review_model


class AgentRevisionTest(unittest.TestCase):
    def test_route_by_target_and_retry(self):
        doc = {"cells": [{"cell_type": t} for t in ("markdown","code","code")]}
        for ids, retry, expected in [([0],False,"low"),([0],True,"low"),([1],False,"low"),
                                     ([0,1],True,"high"),([0,1,2],True,"high")]:
            self.assertEqual(quality.edit_effort(doc,[{"cells":ids}],retry),expected)
        self.assertEqual(quality.edit_effort(doc,[{"cells":[1]},{"cells":[2]}],True),"high")

    def test_coupled_and_separate_tasks(self):
        doc = {"cells": [{"cell_type": t} for t in ("markdown","code","markdown","markdown")]}
        tasks = [{"cells":[0,1]}, {"cells":[2],"priority":"critical"}, {"cells":[3]}, {"cells":[0,3]}]
        self.assertEqual(quality.edit_groups(doc,tasks), [[1],[0],[2],[3]])
        self.assertEqual(quality.legacy_groups(tasks), [[1],[0,2,3]])
        source = json.dumps(doc).encode()
        old_key = quality.records.digest(json.dumps([0,quality.records.digest(source),tasks,[[1],[0,2,3]]],
                                                    sort_keys=True).encode())
        groups, key = quality.task_plan(source,tasks,0,dict(key=old_key,cursor=1))
        self.assertEqual(groups,[[1],[0],[2],[3]])
        self.assertEqual(quality.task_plan(source,tasks,0,dict(key=key,cursor=2,plan=groups)),(groups,key))

    def test_resume_after_task_failure_revalidates_and_preserves_completed_work(self):
        raw = self.notebook()
        tasks = [{"cells":[0]}, {"cells":[1]}]
        calls = []
        checked = []
        def edit(source, batch, retry):
            i = batch[0]["cells"][0]
            calls.append(i)
            if len(calls) == 2:
                raise review_model.RevisionOutputError("local rejection")
            if i == 1:
                self.assertEqual(json.loads(source)["cells"][0]["source"], "New text")
            doc = quality.apply_edits(source, {"edits":[{"cell":i,"source":("New text","print(3)")[i]}]})
            return doc, dict(attempts=1,edited_cells=[i],unresolved_findings=[])
        with tempfile.TemporaryDirectory() as tmp:
            def progress():
                return quality.stages.Progress(Path(tmp)/"candidate.ipynb",raw,raw,"scope",tasks,None)
            with self.assertRaises(quality.stages.StageFailure):
                quality.native_round(raw,tasks,0,progress(),checked.append,edit)
            self.assertEqual(progress().data["native"]["cursor"],1)
            with self.assertRaisesRegex(ValueError, "checkpoint"):
                quality.native_round(raw,tasks[::-1],0,progress(),checked.append,edit)
            doc, meta = quality.native_round(raw,tasks,0,progress(),checked.append,edit)
            self.assertEqual(calls,[0,1,1])
            self.assertEqual(checked[0],checked[1])
            self.assertEqual(meta["edited_cells"],[0,1])
            self.assertEqual(doc["cells"][1]["source"],"print(3)")

    def test_no_cross_task_edits_or_leaked_retry_state(self):
        seen = []
        def edit(root, *_):
            path = root/"cells/cell-0001.txt"
            seen.append(path.read_text())
            path.write_text("print(4)")
        with self.assertRaisesRegex(review_model.RevisionOutputError, "current findings"):
            agent.revise(self.notebook(), [{"cells":[0]}], None, Path("/opencode"),
                apply=quality.apply_edits,check=lambda doc: None,credential_pattern=quality.CREDENTIAL,run=edit)
        self.assertEqual(seen,["print(1 + 1)"]*2)

    def test_direct_editor_uses_bounded_local_reasoning(self):
        config = agent.configuration()
        provider, model = agent.MODEL.split("/")
        options = config["provider"][provider]["models"][model]
        self.assertEqual(options["limit"]["output"], 12288)
        self.assertEqual(options["options"]["reasoningEffort"], "high")
        self.assertEqual(options["variants"][agent.EDIT_EFFORT],options["options"])
        self.assertTrue(options["tool_call"])
        self.assertEqual(config["permission"]["*"],"deny")

    def notebook(self):
        return json.dumps({"nbformat": 4, "nbformat_minor": 5, "cells": [
            {"cell_type": "markdown", "source": ["Explain the sum."], "metadata": {}},
            {"cell_type": "code", "source": ["print(1 + 1)"], "metadata": {},
             "execution_count": 1, "outputs": [{"output_type": "stream", "text": "2"}]},
        ], "metadata": {}}).encode()

    def test_agent_edits_files_and_reuses_notebook_validation(self):
        calls = []

        def edit(root, opencode, prompt, effort):
            calls.append(prompt)
            (root/"cells"/"cell-0001.txt").write_text("print(2 + 2)")

        candidate, meta = agent.revise(self.notebook(), [{"cells":[1]}, {"cells":[0]}], None,
            Path("/opencode"), apply=quality.apply_edits, check=lambda candidate: None,
            credential_pattern=quality.CREDENTIAL, run=edit)
        self.assertEqual(candidate["cells"][1]["source"], "print(2 + 2)")
        self.assertEqual(candidate["cells"][1]["outputs"], [])
        self.assertEqual(meta["unresolved_findings"], [1])
        self.assertEqual(meta["patch_protocol"], 3)
        self.assertEqual(len(calls), 1)

    def test_preflight_feedback_is_given_to_next_edit(self):
        calls = []

        def edit(root, opencode, prompt, effort):
            calls.append(prompt)
            self.assertEqual(effort, "high")
            self.assertEqual(json.loads((root/"opencode.json").read_text()), agent.configuration(effort))
            self.assertEqual((root/"targets.txt").exists(), len(calls) == 1)
            (root/"cells"/"cell-0001.txt").write_text("print(2)" if len(calls)==1 else "print(3)")

        def check(candidate):
            if candidate["cells"][1]["source"] == "print(2)":
                raise review_model.RevisionOutputError("fixture feedback")

        candidate, meta = agent.revise(self.notebook(), [{"cells":[1]}], None, Path("/opencode"),
            apply=quality.apply_edits, check=check, credential_pattern=quality.CREDENTIAL, run=edit)
        self.assertIn("fixture feedback", calls[1])
        self.assertEqual(meta["attempts"], 2)
        self.assertEqual(candidate["cells"][1]["source"], "print(3)")

    def test_extra_files_and_symlinks_are_rejected(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            (folder/"cell-0000.txt").symlink_to("/etc/passwd")
            with self.assertRaises(review_model.RevisionOutputError):
                agent.read_edits(folder, {0:"old"})
            (folder/"cell-0000.txt").unlink()
            (folder/"cell-0000.txt").write_text("new")
            (folder/"extra.txt").write_text("extra")
            with self.assertRaises(review_model.RevisionOutputError):
                agent.read_edits(folder, {0:"old"})

    def test_guidance_matches_gate_and_distinguishes_current_findings(self):
        doc = json.loads(self.notebook())
        doc["cells"][1]["source"] = ["!pip install example\nrequests.get(\n    url)\nprint(2)"]
        doc["cells"].append({"cell_type": "code", "source": ["%%bash\ntrue"]})
        data = json.dumps(doc).encode()
        findings = [{"cells": [1]}, {"cells": [0, 2]}]

        def edit(root, opencode, prompt, effort):
            packet = json.loads((root/"findings.json").read_text())
            self.assertEqual(packet["current_from"], 1)
            self.assertEqual(packet["preserve_acceptance"], [{"acceptance":"Keep units"}])
            snapshot = (root/"targets.txt").read_text()
            self.assertIn("Explain the sum.", snapshot)
            self.assertNotIn("requests.get", snapshot)
            self.assertNotIn("%%bash", snapshot)
            self.assertEqual(packet["cells"][1]["preserve_lines"], [[1, 1], [2, 3]])
            self.assertTrue(packet["cells"][2]["read_only"])
            (root/"cells"/"cell-0000.txt").write_text("Explain the example.")

        agent.revise(data, findings, None, Path("/opencode"), current_from=1, preserve=[{"acceptance":"Keep units"}],
            apply=quality.apply_edits, check=lambda candidate: None,
            credential_pattern=quality.CREDENTIAL, run=edit)
        cells, _, _ = quality.evidence(data)
        prompt = quality.revision_prompt(cells, findings, current_from=1)
        self.assertIn('"current_from": 1', prompt)
        self.assertIn('"editable_cells": [0, 1]', prompt)
        self.assertIn('"preserve_lines": [[1, 1], [2, 3]]', prompt)
        self.assertTrue(prompt.endswith('"unresolved": []}'))

    def test_private_text_never_reaches_agent(self):
        with self.assertRaises(review_model.RevisionOutputError):
            agent.revise(self.notebook(), [{"cells":[1], "secret":"secret-fixture"}], None,
                Path("/opencode"), apply=quality.apply_edits, check=lambda candidate: None,
                credential_pattern=re.compile("secret-fixture"), run=lambda *args: self.fail("Agent ran"))

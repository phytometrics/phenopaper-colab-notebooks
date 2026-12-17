import json
from pathlib import Path
import re
import tempfile
import unittest

import quality_review as quality
import revision_agent as agent
import review_model


class AgentRevisionTest(unittest.TestCase):
    def notebook(self):
        return json.dumps({"nbformat": 4, "nbformat_minor": 5, "cells": [
            {"cell_type": "markdown", "source": ["Explain the sum."], "metadata": {}},
            {"cell_type": "code", "source": ["print(1 + 1)"], "metadata": {},
             "execution_count": 1, "outputs": [{"output_type": "stream", "text": "2"}]},
        ], "metadata": {}}).encode()

    def test_agent_edits_files_and_reuses_notebook_validation(self):
        calls = []

        def edit(root, opencode, prompt):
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

        def edit(root, opencode, prompt):
            calls.append(prompt)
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

    def test_private_text_never_reaches_agent(self):
        with self.assertRaises(review_model.RevisionOutputError):
            agent.revise(self.notebook(), [{"cells":[1], "secret":"secret-fixture"}], None,
                Path("/opencode"), apply=quality.apply_edits, check=lambda candidate: None,
                credential_pattern=re.compile("secret-fixture"), run=lambda *args: self.fail("Agent ran"))

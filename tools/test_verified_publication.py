import json
import unittest
from unittest.mock import patch

import review_handoff as h


class VerifiedPublicationTest(unittest.TestCase):
    def setUp(self):
        self.base = "a"*40
        self.head = "b"*40
        self.branch = h.BRANCH_PREFIX + "c"*16

    def execute(self, receipt=True, parent=None, **overrides):
        pr = dict(state="OPEN", number=17, baseRefName="main", baseRefOid=self.base,
                  headRefName=self.branch, headRefOid=self.head, isDraft=False,
                  isCrossRepository=False, mergeStateStatus="CLEAN", reviewDecision="")
        pr.update(overrides)
        def git(*args, **kwargs):
            if args[0] == "for-each-ref":
                return f"{h.receipt_ref(self.branch)} {self.head}" if receipt else ""
            if args[0] == "rev-parse":
                return self.base
            if args[0] == "rev-list":
                return self.head + " " + (parent or self.base)
        base = pr.pop("baseRefOid")
        rest = dict(head=dict(sha=pr["headRefOid"]),base=dict(ref="main",sha=base),state="open",draft=False)
        with patch.object(h, "git", side_effect=git), patch.object(h, "run", side_effect=[
                json.dumps(pr),json.dumps(rest), "", json.dumps(dict(state="MERGED", headRefOid=self.head))]) as run:
            h.merge_verified(self.branch, self.head)
        return [c.args for c in run.call_args_list if c.args[1] != "api" and c.args[2] != "view"]

    def test_only_pinned_first_review_and_release(self):
        for prefix in (h.BRANCH_PREFIX, h.RELEASE_PREFIX):
            self.branch = prefix + "c"*16
            self.assertEqual(self.execute(), [("gh", "pr", "merge", "17", "--repo", h.REPO,
                                               "--merge", "--match-head-commit", self.head)])

    def test_no_merge(self):
        for args in (dict(receipt=False), dict(isDraft=True), dict(isCrossRepository=True),
                     dict(baseRefName="other"), dict(headRefOid=self.base), dict(state="CLOSED"),
                     dict(mergeStateStatus="BLOCKED"), dict(reviewDecision="CHANGES_REQUESTED"),
                     dict(baseRefOid=self.head), dict(headRefName="codex/code-change")):
            with self.subTest(args=args):
                self.assertEqual(self.execute(**args), [])
        with self.assertRaises(ValueError):
            h.receipt_ref("codex/code-change")

    def test_stale_export_only_retires(self):
        self.assertEqual(self.execute(parent="d"*40), [("gh", "pr", "close", "17", "--repo", h.REPO)])

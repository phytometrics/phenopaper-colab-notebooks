import hashlib
import io
import json
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib import request, error

from PIL import Image
import quality_review as quality
import review_model as model
import review_records as records

PID = "p-" + "1" * 32
SHA = "a" * 40
VERSION = "gpt-fixture"
AXES = dict.fromkeys(sorted(records.AXES), "pass")


def nb(source="print(1)", thumbnail=None):
    import base64
    data = {"image/png": base64.b64encode(thumbnail).decode()} if thumbnail else {"text/plain": "1"}
    return json.dumps({"nbformat": 4, "cells": [
        {"cell_type": "markdown", "source": "Explain the calculation."},
        {"cell_type": "code", "source": source, "outputs": [{"data": data}], "execution_count": 1},
    ]}).encode()


def png(color):
    buffer = io.BytesIO()
    Image.new("RGB", (800, 600), color).save(buffer, "PNG")
    return buffer.getvalue()


def result(revise=False):
    finding = {"axis": "execution", "priority": "high", "cells": [1], "evidence": "Example did not run",
               "change": "Fix calculation", "acceptance": "Observed output"}
    return {"decision": "revise" if revise else "pass", "scope": "partial_reproduction", "summary": "Verified calculation",
            "axes": {**AXES, "execution": "revise" if revise else "pass"}, "findings": [finding] if revise else []}


def record(notebook, preview, revise=False, parent=None):
    return {"rubric": records.RUBRIC, "public_id": PID, "source_commit": SHA,
            "notebook_sha256": records.digest(notebook), "preview_sha256": records.digest(preview) if preview else None,
            "model": VERSION, "parent_sha256": records.digest(parent) if parent else None, "images_inspected": int(preview is not None),
            "evidence_sha256": None, "result": result(revise)}


class IndependentQualityTest(unittest.TestCase):
    def test_pilot_is_pinned_stratified_and_stable(self):
        entries = [{"public_id": f"p-{i:032x}", "title": kind, "demonstration": "subset" if i % 3 == 0 else ""}
                   for i, kind in enumerate(["training", "inference", "mask", "curve"] * 14)]
        with patch.object(quality, "blob", return_value=json.dumps({"notebooks": entries})):
            pilot = quality.pilot(SHA)
            self.assertEqual(pilot, quality.pilot(SHA))
        self.assertEqual(len({row["public_id"] for row in pilot["notebooks"]}), 24)
        for kind in quality.KINDS:
            group = [row for row in pilot["notebooks"] if row["stratum"] == kind]
            self.assertEqual(len(group), 6)
            self.assertEqual(sum(row["selection"] == "heuristic" for row in group), 3)

    def test_image_budget_and_thumbnail_duplicates(self):
        saved = png("red")
        rows, images, locators = quality.evidence(nb(thumbnail=saved), saved, True)
        self.assertEqual(len(images), 1)
        self.assertEqual(locators, ["GitHub thumbnail"])
        self.assertEqual(rows[1]["cell"], 1)
        self.assertEqual(quality.evidence(nb(thumbnail=saved), saved, False)[1], [])

    def test_schema_rejects_unfounded_findings_and_private_text(self):
        value = result(True)
        value["findings"][0]["cells"] = [9]
        with self.assertRaises(ValueError):
            records.review_result(value, 2)

    def test_reconcile_prefers_actionable_findings_over_inconsistent_model_verdict(self):
        value = result(True)
        value["decision"] = "insufficient_evidence"
        value["axes"]["execution"] = "pass"
        self.assertEqual(quality.reconcile_review(value, 2)["decision"], "revise")
        self.assertEqual(value["axes"]["execution"], "revise")
        value = result(True)
        value["findings"] = []
        self.assertEqual(quality.reconcile_review(value, 2)["decision"], "insufficient_evidence")
        value = result()
        value["summary"] = "sk-proj-abcdefghijklmnopqr"
        with self.assertRaises(ValueError):
            records.review_result(value, 2)
        value = result()
        value["axes"]["visualization"] = "insufficient_evidence"
        with self.assertRaises(ValueError):
            records.review_result(value, 2)

    def test_revision_is_source_only_and_cannot_invent_a_download_url(self):
        notebook = nb()
        revised = quality.apply_edits(notebook, {"edits": [{"cell": 1, "source": "print(2)"}]})
        self.assertEqual(revised["cells"][1]["outputs"], [])
        self.assertIsNone(revised["cells"][1]["execution_count"])
        with self.assertRaisesRegex(ValueError, "URL"):
            quality.apply_edits(notebook, {"edits": [{"cell": 1, "source": 'load("https://example.com/new")'}]})

    def test_archive_keeps_original_notebook_preview_and_first_metadata_after_second_revision(self):
        with TemporaryDirectory() as folder:
            repo = Path(folder)
            old, new, final = nb(), nb("print(2)"), nb("print(3)")
            preview, other, third = png("red"), png("blue"), png("gray")
            entry = {"title": "Example", "validated_on": "2026-12-08", "preview": {"caption": "Original input"}}
            for before, after, old_img, new_img in ((old, new, preview, other), (new, final, other, third)):
                b = record(before, old_img, True)
                a = record(after, new_img, False, before)
                records.archive_revision(repo, entry, before, old_img, after, b, a, SHA, "Corrected calculation")
            archive = repo / "archive" / PID
            self.assertEqual((archive/"initial.ipynb").read_bytes(), old)
            self.assertEqual((archive/"initial-preview.png").read_bytes(), preview)
            self.assertEqual(json.loads((archive/"original.json").read_bytes())["notebook_sha256"], hashlib.sha256(old).hexdigest())
            self.assertEqual((archive/"README.md").read_text().count("## Revision"), 2)
            self.assertEqual((repo/"archive"/"README.md").read_text().count(PID), 2)
            self.assertFalse((repo/"notebooks").exists())

    def test_stale_notebook_and_wrong_candidate_refuse_before_writing_archive(self):
        with TemporaryDirectory() as folder:
            repo = Path(folder)
            old, newer, candidate = nb(), nb("print(2)"), nb("print(3)")
            with self.assertRaisesRegex(ValueError, "pinned"):
                records.archive_revision(repo, {}, newer, None, candidate, record(old, None, True),
                                         record(candidate, None, False, old), SHA, "Update")
            self.assertFalse((repo/"archive").exists())

    def test_budget_reservation_and_single_authenticated_request(self):
        with TemporaryDirectory() as folder:
            ledger = Path(folder)/"budget"
            amount = model.reserve_amount("hello", 1, Decimal(2), Decimal(4))
            model.reserve(ledger, amount, amount)
            with self.assertRaisesRegex(ValueError, "budget"):
                model.reserve(ledger, amount, amount)
            self.assertEqual(ledger.read_text(), f"{amount}\n")
        with model.relay(VERSION, lambda: '{"ok":true}') as (url, token, outcome):
            def post(key):
                return request.urlopen(request.Request(url + "/chat/completions", data=b"{}", headers={"Authorization": "Bearer "+key}), timeout=3)
            with self.assertRaises(error.HTTPError) as denied:
                post("wrong")
            denied.exception.close()
            self.assertFalse(outcome["used"])
            with post(token) as response:
                self.assertIn(b"[DONE]", response.read())
            with self.assertRaises(error.HTTPError) as denied:
                post(token)
            denied.exception.close()

    def test_console_uses_existing_console_credential_and_native_image_request(self):
        with TemporaryDirectory() as folder:
            auth = Path(folder)/"auth.json"
            auth.write_text(json.dumps({"opencode": {"type": "api", "key": "console-fixture"},
                                        "opencode-go": {"type": "api", "key": "go-fixture"}}))
            auth.chmod(0o600)
            key = model.console_key(auth)
            self.assertEqual(key, "console-fixture")
            reply = {"model": VERSION, "status": "completed", "usage": {"input_tokens": 100, "output_tokens": 10},
                     "output": [{"type": "reasoning"}, {"type": "message", "content": [
                         {"type": "output_text", "text": '{"image":true}'}
                     ]}]}
            with patch.object(model, "upstream", return_value=reply) as upstream:
                text = model.complete_console(VERSION, "inspect", ["data:image/png;base64,fixture"], key,
                                              budget=(Path(folder)/"budget", Decimal(4), Decimal(15)))
            self.assertEqual(json.loads(text), {"image": True})
            url, body, key = upstream.call_args.args
            self.assertEqual(url, "https://opencode.ai/inference/openai/v1/responses")
            self.assertEqual(body["input"][0]["content"][1]["type"], "input_image")
            self.assertFalse(body["store"])
            self.assertEqual(key, "console-fixture")
            auth.chmod(0o644)
            with self.assertRaisesRegex(ValueError, "owner-only"):
                model.console_key(auth)

    def test_settlement_is_idempotent_and_never_releases_unknown_reservations(self):
        with TemporaryDirectory() as folder:
            ledger = Path(folder)/"budget"
            model.reserve(ledger, 80, 120)
            model.reserve(ledger, 40, 120)
            self.assertEqual(model.settle_reservations(ledger, [("verified", 80, 20)]), 60)
            self.assertEqual(model.settle_reservations(ledger, [("verified", 80, 20)]), 60)
            with self.assertRaisesRegex(ValueError, "unverified"):
                model.settle_reservations(ledger, [("unmatched", 80, 5)])
            with self.assertRaisesRegex(ValueError, "budget"):
                model.reserve(ledger, 61, 120)
            model.reserve(ledger, 60, 120)



if __name__ == "__main__":
    unittest.main()

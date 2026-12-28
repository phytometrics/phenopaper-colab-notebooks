import hashlib
import io
import json
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from contextlib import contextmanager
import subprocess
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

    def test_verified_rereview_covers_later_visual_findings_at_same_budget(self):
        import base64
        overview, detail, raw_only, rss, family = map(png, ("red", "green", "blue", "grey", "purple"))
        def cell(*raws):
            return {"cell_type": "code", "outputs": [
                {"data": {"image/png": base64.b64encode(raw).decode()}} for raw in raws]}
        notebook = json.dumps({"nbformat": 4, "cells": [
            cell(raw_only), cell(overview, detail), cell(rss), cell(family),
        ]})
        _, before, _ = quality.evidence(notebook, overview, True)
        self.assertNotIn(quality.thumbnail(family), before)
        inventory = {}
        _, after, locators = quality.evidence(notebook, overview, True,
            image_groups=([0, 1], [3], [2]), inventory=inventory,
            asset_labels={records.digest(raw): name for raw, name in [
                (overview, "comparison.png"), (detail, "detail.png"),
                (rss, "fit.png"), (family, "family.png"),
            ]})
        self.assertEqual(after, [quality.thumbnail(raw) for raw in (overview, family, rss, detail)])
        self.assertEqual(locators, ["GitHub thumbnail — comparison.png",
            "cell 3, saved PNG output 1 — family.png", "cell 2, saved PNG output 1 — fit.png",
            "cell 1, saved PNG output 2 — detail.png"])
        self.assertEqual(inventory, {"omitted_saved_png_cells": [0]})
        # The original failure without named images also occurred when the
        # late figure shared a finding with the earlier diagnostic plot.
        _, distinct, _ = quality.evidence(notebook, overview, True, image_groups=([0, 1], [2, 3]))
        self.assertEqual(distinct, [quality.thumbnail(raw) for raw in (overview, rss, raw_only, family)])
        private = {}
        self.assertEqual(quality.evidence(notebook, overview, False, image_groups=([3],), inventory=private)[1:], ([], []))
        self.assertEqual(private, {})

    def test_rereview_preserves_late_stream_fragments_and_marks_clipping(self):
        pair_logs = ["pair "+str(i)+" "+("x"*280) for i in range(5)]
        transfer = ["start download"] + ["progress "+str(i)+" "+("x"*45) for i in range(400)]
        transfer += ["transfer complete; SHA256 verified", "checkpoint format confirmed"]
        def cell(texts):
            return {"cell_type":"code","source":"","outputs":[{"text":text} for text in texts]}
        notebook = json.dumps({"nbformat":4,"cells":[cell(pair_logs),cell(transfer)]})
        rows,_,_ = quality.evidence(notebook,priority=(0,1),extra_text=11000)
        self.assertTrue(all(log in rows[0]["outputs"][0] for log in pair_logs))
        self.assertIn("SHA256 verified",rows[1]["outputs"][0])
        self.assertIn("checkpoint format confirmed",rows[1]["outputs"][0])
        self.assertIn("saved output clipped",rows[1]["outputs"][0])
        baseline,_,_ = quality.evidence(notebook)
        self.assertTrue(all(len(row["outputs"][0])<=1350 for row in baseline))

    def test_redistribute_unused_excerpt_budget_without_exceeding_it(self):
        chunks=[["a"*600],["b"*7200],["c"*6000]]
        parts=quality.output_excerpts(chunks,{0,1},11000)
        self.assertEqual(parts[:2],chunks[:2])
        self.assertIn("saved output clipped",parts[2][0])
        self.assertLessEqual(sum(len(p[0]) for p in parts),11000+3*450)
        self.assertEqual(quality.output_excerpts(chunks,{0},0),
                         quality.output_excerpts(chunks,set(),0))

    def test_repair_can_prioritize_a_png_omitted_from_a_prior_review(self):
        import base64
        figures = [png(color) for color in ("red", "blue", "green", "orange", "purple")]
        notebook = json.dumps({"nbformat": 4, "cells": [
            {"cell_type": "code", "outputs": [{"data": {"image/png": base64.b64encode(raw).decode()}}]}
            for raw in figures
        ]})
        cited_cells = ([0, 1, 2, 3, 4],)
        _, before, _ = quality.evidence(notebook, figures[0], True, image_groups=cited_cells)
        self.assertNotIn(quality.thumbnail(figures[4]), before)
        _, after, locators = quality.evidence(notebook, figures[0], True, image_groups=cited_cells,
                                               preferred_image_cells={4})
        self.assertEqual(len(after), 4)
        self.assertEqual(locators[1], "cell 4, saved PNG output 1")
        self.assertIn(quality.thumbnail(figures[4]), after)

    def test_unsafe_png_does_not_drop_the_valid_review_figures(self):
        import base64
        preview, valid, unsafe = png("red"), png("green"), b"Unsafe PNG fixture"
        doc = json.loads(nb())
        doc["cells"][1]["outputs"] = [
            {"data":{"image/png":base64.b64encode(item).decode()}} for item in (unsafe, valid)
        ]
        inventory = {}
        _, images, locations = quality.evidence(json.dumps(doc), preview, True, inventory=inventory)
        self.assertEqual(images, [quality.thumbnail(preview), quality.thumbnail(valid)])
        self.assertEqual(locations, ["GitHub thumbnail", "cell 1, saved PNG output 2"])
        self.assertEqual(inventory["unavailable_pngs"], ["cell 1, saved PNG output 1"])

    def test_provider_receipt_recovers_same_input_without_model_call(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            args = SimpleNamespace(output_root=root, model=VERSION, opencode=Path("opencode"),
                                   durable_provider_response=True)
            payload = result()
            payload["summary"] = "Checked data\non a fresh runtime"
            with (patch.object(model, "console_key", return_value="fixture"),
                  patch.object(model, "opencode", return_value=payload) as call):
                result_one = quality.review_response(args, {"edition":2}, "prompt", [])
                result_two = quality.review_response(args, {"edition":2}, "prompt", [])
                self.assertEqual(call.call_count, 1)
                self.assertEqual(result_one, result_two)
                with self.assertRaisesRegex(ValueError, "different review input"):
                    quality.review_response(args, {"edition":2}, "different prompt", [])
            self.assertEqual((root/"provider-receipt.json").stat().st_mode & 0o777, 0o600)
            self.assertEqual(quality.normalize_review_lines(result_two)["summary"], "Checked data on a fresh runtime")
            self.assertEqual(json.loads((root/"provider-receipt.json").read_text())["result"]["summary"], payload["summary"])

    def test_schema_rejects_unfounded_findings_and_private_text(self):
        value = result(True)
        value["findings"][0]["cells"] = [9]
        with self.assertRaises(ValueError):
            records.review_result(value, 2)

    def test_long_locations_preserve_every_valid_target(self):
        value = result(True)
        value["findings"][0]["cells"] = list(range(14)) + [2]
        value["decision"] = "insufficient_evidence"
        saved = quality.reconcile_review(value,14)
        self.assertEqual(saved["decision"],"revise")
        self.assertEqual([f["cells"] for f in saved["findings"]],[list(range(12)),[12,13]])
        value = result(True)
        value["findings"][0]["cells"] = list(range(15))
        self.assertEqual(quality.reconcile_review(value,14)["decision"],"insufficient_evidence")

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

    def test_reviews_recover_only_the_completed_provider_answer_after_local_timeout(self):
        @contextmanager
        def relay_with_late_answer(_model, _generate):
            receipt = {"used": True, "answer": None, "error": None}
            yield "http://127.0.0.1:9/v1", "fixture", receipt
            receipt["answer"] = '{"decision":"pass"}'

        def setup_relay(answer, error):
            @contextmanager
            def fake_relay(_model, _generate):
                yield "http://127.0.0.1:9/v1", "fixture", {
                    "used": True, "answer": answer, "error": error}
            return fake_relay

        timeout = subprocess.TimeoutExpired(["opencode"], timeout=145, output=b'{"decision":"untrusted"}')
        with patch.object(model.subprocess, "run", side_effect=timeout) as run:
            with patch.object(model, "relay", relay_with_late_answer):
                self.assertEqual(model.opencode("opencode", VERSION, lambda: None), {"decision": "pass"})
                self.assertEqual(run.call_count, 1)
                with self.assertRaises(model.RevisionUnavailable):
                    model.opencode("opencode", VERSION, lambda: None, revision=True)
            for answer, error in [(None, None), (None, "provider timed out"), ('{"decision":"pass"}', "provider failed")]:
                with patch.object(model, "relay", setup_relay(answer, error)):
                    with self.assertRaises(subprocess.TimeoutExpired):
                        model.opencode("opencode", VERSION, lambda: None)

    def test_revision_is_source_only_and_cannot_invent_a_download_url(self):
        notebook = nb()
        revised = quality.apply_edits(notebook, {"edits": [{"cell": 1, "source": "print(2)"}]})
        self.assertEqual(revised["cells"][1]["outputs"], [])
        self.assertIsNone(revised["cells"][1]["execution_count"])
        with self.assertRaisesRegex(ValueError, "URL"):
            quality.apply_edits(notebook, {"edits": [{"cell": 1, "source": 'load("https://example.com/new")'}]})

    def test_local_patch_replaces_exact_spans_and_tracks_unresolved_findings(self):
        source = nb("rate = 1\nepochs = 2\nprint(rate)")
        findings = result(True)["findings"] + [{"cells": [0]}]
        proposal = {"edits": [{"cell": 1, "old": "epochs = 2", "new": "epochs = 3"},
                              {"cell": 1, "old": "rate = 1", "new": "rate = 10"}], "unresolved": []}
        draft, unresolved, edited = quality.patch_candidate(source, proposal, findings)
        self.assertEqual(draft["cells"][1]["source"], "rate = 10\nepochs = 3\nprint(rate)")
        self.assertEqual(draft["cells"][1]["outputs"], [])
        self.assertIsNone(draft["cells"][1]["execution_count"])
        self.assertEqual(unresolved, [1])
        self.assertEqual(edited, [1])
        self.assertEqual(json.loads(source)["cells"][1]["execution_count"], 1)

    def test_large_review_keeps_sources_and_checks_before_clipping(self):
        row = {"source": "print(42)", "outputs": ["start" + "a"*5000 + "end"]}
        with patch.object(quality, "MAX_PROMPT", len(quality.RUBRIC_PROMPT.encode()) + 400):
            packet = {"notebook": [row]}
            text = quality.fit_review_prompt(packet)
            self.assertIn("print(42)", text)
            self.assertIn("start", text)
            self.assertIn("end", text)
            self.assertIn("saved output clipped", text)
            row["outputs"] = ["x"*1000 + " Bearer " + "a"*20 + " " + "y"*1000]
            with self.assertRaisesRegex(ValueError, "possible credentials"):
                quality.fit_review_prompt(packet)
            row.update(source="x"*1000, outputs=[])
            with self.assertRaisesRegex(ValueError, "byte limit"):
                quality.fit_review_prompt(packet)

    def test_numbered_patch_changes_the_selected_repeated_line(self):
        source = nb("print(1)\r\nprint(1)\r\nprint(3)")
        findings = result(True)["findings"]
        patch = {"cell":1,"start_line":2,"end_line":2,"new":"print(2)"}
        draft, unresolved, edited = quality.patch_candidate(source,{"edits":[patch],"unresolved":[]},findings)
        self.assertEqual(draft["cells"][1]["source"],"print(1)\r\nprint(2)\r\nprint(3)")
        self.assertFalse(unresolved)
        self.assertEqual(edited,[1])
        cells, _, _ = quality.evidence(source)
        prompt = quality.revision_prompt(cells,findings)
        self.assertIn('"editable_cells": [1]',prompt)
        self.assertIn(r'"numbered_source": "1: print(1)\n2: print(1)\n3: print(3)"',prompt)
        self.assertIn('{"cell": 1, "start_line": 1, "end_line": 1,',prompt)
        self.assertNotIn('"old": "original text"',prompt)

    def test_local_patch_never_applies_ambiguous_overlapping_or_unsafe_edits(self):
        source = nb('x = 1\ny = 1\nprint(x)\nload("https://example.org/known")')
        findings = result(True)["findings"]
        cases = [
            ([{"cell": 1, "old": "= 1", "new": "= 2"}], "exactly once"),
            ([{"cell": 1, "old": "x = 10", "new": "x = 2"}], "exactly once"),
            ([{"cell": 1, "old": "x = 1", "new": "x = 2"},
              {"cell": 1, "old": "x = 1\ny = 1", "new": "x = y = 3"}], "overlap"),
            ([{"cell": 0, "old": "Explain", "new": "Describe"}], "not cited"),
            ([{"cell": True, "old": "print(x)", "new": "print(y)"}], "not cited"),
            ([{"cell": 1, "old": "print(x)", "new": "print("}], "Python syntax"),
            ([{"cell": 1, "old": "known", "new": "invented"}], "URL"),
            ([{"cell": 1, "old": "print(x)", "new": "x = 'ghp_thisisafakecredential'"}], "credential"),
            ([{"cell": 1, "start_line": 2, "end_line": 9, "new": "x = 2"}], "outside cell"),
            ([{"cell": 1, "start_line": True, "end_line": 2, "new": "x = 2"}], "outside cell"),
            ([{"cell": 1, "start_line": 1, "end_line": 2, "new": "x = 2"},
              {"cell": 1, "old": "y = 1", "new": "y = 2"}], "overlap"),
            ([{"cell": 1, "start_line": 4, "end_line": 4, "new": 'load("https://example.net/new")'}], "URL"),
        ]
        for edits, why in cases:
            with self.subTest(why=why), self.assertRaisesRegex(model.RevisionOutputError, why):
                quality.patch_candidate(source, {"edits": edits, "unresolved": []}, findings)

    def test_revision_json_accepts_single_fence_and_never_salvages_ambiguous_json(self):
        self.assertEqual(model.revision_json('''Here is the patch.\n```JSON\r\n{"edits": []}\r\n```\nDone.'''),
                         {"edits": []})
        for text in ('{"edits":[]', '{"a":1} {"a":2}', '{"a":1,"a":2}', '[]',
                     'Here is {"a":1}\n```json\n{"a":2}\n```', '```\n{}\n```\n```\n{}\n```'):
            with self.subTest(text=text), self.assertRaises(model.RevisionOutputError):
                model.revision_json(text)

    def test_truncated_patch_focuses_current_feedback_and_preserves_indexes(self):
        from unittest.mock import Mock
        findings = [dict(result(True)["findings"][0], priority=p, label=i)
                    for i,p in enumerate(["critical","normal","high","high","critical"])]
        generate = Mock(side_effect=[model.RevisionTruncated("limit"),
            {"edits":[{"cell":1,"old":"print(1)","new":"print(2)"}],"unresolved":[1]}])
        focus = Mock(return_value="smaller packet")
        check = Mock()
        _, meta = quality.propose_revision(nb(), findings, "full", generate,
            current_from=1, focused_prompt=focus, check_candidate=check)
        focus.assert_called_once_with([findings[2], findings[4]])
        self.assertTrue(generate.call_args.args[0].startswith("smaller packet"))
        self.assertEqual(meta["unresolved_findings"], [0,1,3,4])
        check.assert_called_once()
        self.assertEqual(generate.call_count, 2)

    def test_revision_retries_only_a_recoverable_patch_once(self):
        from unittest.mock import Mock
        outcome = {"edits": [{"cell": 1, "old": "print(1)", "new": "print(2)"}], "unresolved": []}
        findings = result(True)["findings"]
        generator = Mock(side_effect=[model.RevisionOutputError("token limit"), outcome])
        _, meta = quality.propose_revision(nb(), findings, "prompt", generator)
        self.assertEqual(meta, {"attempts": 2, "edited_cells": [1], "unresolved_findings": [], "patch_protocol": 1})
        self.assertIn("token limit", generator.call_args.args[0])
        generator = Mock(side_effect=model.RevisionUnavailable("timed out"))
        with self.assertRaises(model.RevisionUnavailable):
            quality.propose_revision(nb(), findings, "prompt", generator)
        self.assertEqual(generator.call_count, 1)
        generator = Mock(side_effect=model.RevisionOutputError("bad patch"))
        with self.assertRaisesRegex(model.RevisionOutputError, "after 2 attempts"):
            quality.propose_revision(nb(), findings, "prompt", generator)
        self.assertEqual(generator.call_count, 2)
        generator = Mock(return_value={"edits": [], "unresolved": [0]})
        with self.assertRaisesRegex(ValueError, "manual revision"):
            quality.propose_revision(nb(), findings, "prompt", generator)
        self.assertEqual(generator.call_count, 1)

    def test_revision_corrects_an_ineligible_draft_before_colab_validation(self):
        from unittest.mock import Mock
        from quality_worker import verify_revision_draft
        source = nb()
        findings = result(True)["findings"]
        unsafe = {"edits": [{"cell": 1, "old": "print(1)", "new": "subprocess.run(['pip', 'install', 'demo'])"}],
                  "unresolved": []}
        safe = {"edits": [{"cell": 1, "old": "print(1)", "new": "print(2)"}], "unresolved": []}
        generator = Mock(side_effect=[unsafe, safe])
        candidate, metadata = quality.propose_revision(source, findings, "prompt", generator,
            check_candidate=lambda doc: verify_revision_draft(source, doc))
        self.assertEqual(candidate["cells"][1]["source"], "print(2)")
        self.assertEqual(metadata["attempts"], 2)
        self.assertIn("Cell 1 changes shell, network, dynamic code or dependency setup", generator.call_args.args[0])

    def test_glm_distinguishes_length_empty_and_transport_failures(self):
        for reason, content, why in [("length", '{"edits":[]}', "token limit"), ("stop", None, "empty")]:
            with patch.object(model, "upstream", return_value={"choices": [
                {"finish_reason": reason, "message": {"content": content}}]}) as upstream:
                with self.assertRaisesRegex(model.RevisionOutputError, why):
                    model.complete_glm("fixture", "prompt")
                body = upstream.call_args.args[1]
                self.assertEqual(body["response_format"], {"type": "json_object"})
                self.assertEqual(body["reasoning_effort"], "low")
        with patch.object(model, "upstream", side_effect=TimeoutError("private details")):
            with self.assertRaisesRegex(model.RevisionUnavailable, "^GLM request timed out$"):
                model.complete_glm("fixture", "prompt")
        refused = model.error.URLError(ConnectionRefusedError("private details"))
        with patch.object(model, "upstream", side_effect=refused):
            with self.assertRaisesRegex(model.RevisionConnectionRefused, "^GLM connection refused before submission$"):
                model.complete_glm("fixture", "prompt")
        with patch.object(model, "upstream", side_effect=ValueError("Model gateway HTTP 500")):
            with self.assertRaises(model.RevisionUnavailable) as exc:
                model.complete_glm("fixture", "prompt")
            self.assertNotIsInstance(exc.exception, model.RevisionConnectionRefused)

    def test_candidate_file_is_complete_and_never_overwritten(self):
        with TemporaryDirectory() as folder:
            target = Path(folder)/"attempt"/"draft.ipynb"
            quality.save_candidate(target, {"original": 1})
            with self.assertRaises(FileExistsError):
                quality.save_candidate(target, {"overwriting": 1})
            self.assertEqual(json.loads(target.read_bytes()), {"original": 1})
            self.assertEqual(list(target.parent.iterdir()), [target])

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

    def test_public_review_status_matches_current_notebook_and_preview(self):
        with TemporaryDirectory() as folder:
            repo = Path(folder)
            old, new = nb(), nb("print(2)")
            old_preview, new_preview = png("red"), png("blue")
            notebook = repo / "notebooks" / f"{PID}.ipynb"
            preview = repo / "assets" / "previews" / f"{PID}.png"
            notebook.parent.mkdir()
            preview.parent.mkdir(parents=True)
            notebook.write_bytes(old)
            preview.write_bytes(old_preview)
            self.assertEqual(records.current_reviews(repo, {PID}), {})

            passed = record(old, old_preview)
            records.save_record(repo, passed)
            self.assertEqual(records.current_reviews(repo, {PID})[PID],
                             ("pass", records.record_path(repo, passed).relative_to(repo).as_posix()))
            preview.write_bytes(new_preview)
            self.assertEqual(records.current_reviews(repo, {PID}), {})

            before, after = record(old, old_preview, True), record(new, new_preview, parent=old)
            notebook.write_bytes(new)
            records.save_record(repo, after)
            self.assertEqual(records.current_reviews(repo, {PID}), {})

            entry = {"title": "Example", "validated_on": "2026-12-08"}
            records.archive_revision(repo, entry, old, old_preview, new, before, after, SHA, "Corrected calculation")
            short_sha = records.digest(new)[:12]
            self.assertEqual(records.current_reviews(repo, {PID})[PID],
                             ("revised", f"archive/{PID}/README.md#revision-{short_sha}"))
            notebook.write_bytes(old)
            preview.write_bytes(old_preview)
            self.assertEqual(records.current_reviews(repo, {PID})[PID][0], "revise")

    def test_stage_reviews_refreshes_readme_from_the_public_record(self):
        with TemporaryDirectory() as folder:
            repo = Path(folder)
            notebook = nb()
            published = repo / "notebooks" / f"{PID}.ipynb"
            published.parent.mkdir()
            published.write_bytes(notebook)
            candidate = repo / "checked-review.json"
            checked = record(notebook, None)
            records.dump(candidate, checked)

            publisher = quality.publication
            readme = repo / "README.md"
            readme.write_bytes(publisher.README.read_bytes())
            entry = dict(publisher.load_manifest()["notebooks"][0], public_id=PID, preview=None)
            with (patch.object(quality, "REPO", repo),
                  patch.object(quality, "git", side_effect=[b"codex/fixture", SHA.encode()]),
                  patch.object(quality, "source", return_value=(entry, notebook, None)),
                  patch.object(quality, "blob", return_value=notebook),
                  patch.object(publisher, "REPO", repo),
                  patch.object(publisher, "README", readme),
                  patch.object(publisher, "MANIFEST", repo / "publication.json"),
                  patch.object(publisher, "load_manifest", return_value={"notebooks": [entry]})):
                quality.stage_reviews([candidate])

            detail = records.record_path(repo, checked).relative_to(repo).as_posix()
            self.assertIn(f"[初回合格 / Passed on first review]({detail})", readme.read_text())
            self.assertIn("| 初回合格 / Passed on first review | 1 |", readme.read_text())
            self.assertIn(detail.removeprefix("reviews/"), (repo / "reviews" / "index.md").read_text())
            manifest, = json.loads((repo / "publication.json").read_text())["notebooks"]
            self.assertEqual(manifest["notebook_version"], 1)
            self.assertEqual(manifest["review"]["record_path"], detail)
            self.assertEqual(manifest["review"]["notebook_sha256"], records.digest(notebook))
            self.assertIn(f"../{detail}", (repo / "catalog" / "page-001.md").read_text())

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

    def test_console_bounds_tcp_without_replaying_post(self):
        with patch.object(model.socket,"create_connection") as connect:
            conn=model.ConsoleHTTPSConnection("opencode.ai",timeout=110)
            addr=("opencode.ai",443)
            self.assertIs(conn._create_connection(addr,110,None),connect.return_value)
            connect.assert_called_once_with(addr,4,None)
            connect.return_value.settimeout.assert_called_once_with(110)
        with patch.object(model.ConsoleHTTPSHandler,"do_open",side_effect=TimeoutError) as send:
            with self.assertRaises(TimeoutError):
                model.upstream(model.CONSOLE,{},"fixture")
            send.assert_called_once()
            self.assertEqual(send.call_args.args[1].get_method(),"POST")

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
                text = model.complete_console(VERSION, "inspect and return JSON", ["data:image/png;base64,fixture"], key,
                                              budget=(Path(folder)/"budget", Decimal(4), Decimal(15)))
            self.assertEqual(json.loads(text), {"image": True})
            url, body, key = upstream.call_args.args
            self.assertEqual(url, "https://opencode.ai/inference/openai/v1/responses")
            self.assertEqual(body["reasoning"], {"effort": "medium"})
            self.assertEqual(body["input"][0]["content"][1]["type"], "input_image")
            self.assertFalse(body["store"])
            self.assertEqual(key, "console-fixture")
            with patch.object(model, "upstream", return_value={**reply, "model": model.ASTRA}) as send:
                with self.assertRaisesRegex(ValueError, "Astra reserve rates"):
                    model.complete_console(model.ASTRA,"return JSON",[],key,budget=(None,2,10))
                send.assert_not_called()
                model.complete_console(model.ASTRA,"return JSON",[],key,budget=(None,8,40),reserve_call=lambda _: 1)
                self.assertEqual(send.call_args.args[1]["reasoning"], {"effort":"low"})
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

import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

import publication


class PublicationTests(unittest.TestCase):
    def test_manifest_enforces_the_external_index_bibliography_limits(self):
        entry = dict(publication.load_manifest()["notebooks"][0])
        entry.update(journal="J" * 2000, authors=["A" * 1000])
        publication.validate_entry(entry)
        entry["authors"] = ["🧬" * 501]
        with self.assertRaisesRegex(ValueError, "Invalid authors"):
            publication.validate_entry(entry)
        entry.update(journal="J" * 2001, authors=["Ada Lovelace"])
        with self.assertRaisesRegex(ValueError, "Invalid journal"):
            publication.validate_entry(entry)

    def test_bibliography_escapes_metadata_and_precedes_public_id(self):
        entry = dict(publication.load_manifest()["notebooks"][0])
        entry.update(journal="Journal | <test>", authors=["A <Author>"])
        rendered = publication.row(entry)
        self.assertIn("Journal &#124; &lt;test&gt;", rendered)
        self.assertIn("A &lt;Author&gt;", rendered)
        self.assertLess(rendered.index("Journal:"), rendered.index("Authors:"))
        self.assertLess(rendered.index("Authors:"), rendered.index("public_id:"))
        self.assertEqual(publication.author_names([{"given": "Ada", "family": "Lovelace"}]), ["Ada Lovelace"])
        self.assertIn("Journal not supplied", publication.bibliography({}))
        self.assertIn("Authors not supplied", publication.bibliography({}))

    def test_current_catalog_renders_from_publication_json(self):
        data = publication.load_manifest()
        self.assertGreater(len(data["notebooks"]), 0)
        self.assertEqual(publication.render(data), publication.README.read_text(encoding="utf-8"))
        self.assertEqual(publication.render_summary(data), publication.SUMMARY.read_text(encoding="utf-8"))

    def test_montage_png_is_readable_at_the_documented_size(self):
        data = publication.load_manifest()
        sample = publication.select_montage_entries(data["notebooks"], limit=1)
        self.assertEqual(len(sample), 1)
        # Exact image bytes depend on the fonts and PNG encoder on the host.
        with Image.open(io.BytesIO(publication.render_montage({"notebooks": sample}))) as rendered:
            self.assertEqual((rendered.format, rendered.size), ("PNG", (1200, 630)))
            rendered.verify()
        with Image.open(publication.MONTAGE) as saved:
            self.assertEqual((saved.format, saved.size), ("PNG", (1200, 630)))
            saved.verify()

    def test_readme_index_links_every_notebook_directly(self):
        data = publication.load_manifest()
        reviews = publication.review_records.current_reviews(publication.REPO, {entry["public_id"] for entry in data["notebooks"]})
        index = publication.render_notebook_index(data, reviews)
        found = __import__('re').findall(r'\]\(notebooks/(p-[0-9a-f]+)\.ipynb\)', index)
        expected = [e["public_id"] for e in sorted(data["notebooks"], key=lambda e: (e["title"].casefold(), e["public_id"]))]
        self.assertEqual(found, expected)
        self.assertIn("<details>", index)
        self.assertIn("</details>", index)
        self.assertNotIn("<details open", index)
        for public_id in expected:
            self.assertIn(f"blob/main/notebooks/{public_id}.ipynb", index)
        notebook_rows = [line for line in index.splitlines() if "Open in Colab" in line]
        self.assertEqual(len(notebook_rows), len(expected))
        for row in notebook_rows:
            self.assertEqual(sum(label in row for label in publication.REVIEW_LABELS.values()), 1)

    def test_progress_separates_first_and_revised_passes(self):
        rows = publication.load_manifest()["notebooks"][:6]
        reviews = {row["public_id"]: (status, "record") for row, status in
                   zip(rows, ("limited", "pass", "revised", "revise", "insufficient_evidence"))}
        text = publication.render_notebook_index({"notebooks": rows}, reviews, inline=False)
        self.assertIn("5 / 6 (83.3%)", text)
        self.assertIn("Passed**　2", text)
        for label in publication.REVIEW_LABELS.values():
            self.assertIn(f"| {label} | 1 |", text)

    def test_readme_links_to_the_exact_review_or_revision_details(self):
        entry = publication.load_manifest()["notebooks"][0]
        paper = entry["public_id"]
        for status, label, target in (
            ("pass", "初回合格 / Passed on first review", f"reviews/records/{paper}/pass.json"),
            ("revised", "改訂後に再レビュー合格 / Passed after revision", f"archive/{paper}/README.md#revision-123456abcdef"),
            ("revise", "要改訂 / Revision requested", f"reviews/records/{paper}/revise.json"),
            ("insufficient_evidence", "根拠不足 / Insufficient evidence", f"reviews/records/{paper}/evidence.json"),
        ):
            with self.subTest(status=status):
                reviews = {paper: (status, target)}
                output = publication.render_notebook_index({"notebooks": [entry]}, reviews)
                self.assertIn(f"[{label}]({target})", output)
                self.assertIn(f"| {label} | 1 |", output)
                self.assertIn("| レビュー記録未公開 / No published review | 0 |", output)
                with patch.object(publication.review_records, "current_reviews", return_value=reviews):
                    full_readme = publication.render({"notebooks": [entry]})
                self.assertIn(f"<b>Review:</b> [{label}]({target})", full_readme)

    def test_paginated_catalog_preserves_every_notebook_and_preview(self):
        data = publication.load_manifest()
        pages = publication.render_catalog(data)
        found = []
        for content in pages.values():
            self.assertLessEqual(len(content.encode("utf-8")), publication.CATALOG_PAGE_BYTE_LIMIT)
            self.assertIn('src="../assets/previews/', content)
            found.extend(__import__('re').findall(r'public_id: <code>(p-[0-9a-f]+)</code>', content))
        expected = [e["public_id"] for e in sorted(data["notebooks"], key=lambda e: (e["title"].casefold(), e["public_id"]))]
        self.assertEqual(found, expected)
        publication.sync_catalog(data, check=True)
        self.assertLess(len(publication.render(data).encode("utf-8")), publication.MARKDOWN_BYTE_LIMIT)

    def test_catalog_takes_over_when_review_links_fill_the_readme(self):
        data = publication.load_manifest()
        editions = [entry for entry in data["notebooks"] if entry["notebook_version"] == 2]
        self.assertGreaterEqual(len(editions), 3)
        entry = editions[0]
        self.assertEqual(entry["review"]["status"], "revised")
        self.assertIn(" · v2", publication.catalog_row(entry))
        self.assertIn(f"../notebooks/{entry['public_id']}.ipynb", publication.catalog_row(entry))
        with patch.object(publication, "MARKDOWN_BYTE_LIMIT", 80_000):
            readme = publication.render(data)
        self.assertIn("in the alphabetical catalog pages below", readme)
        self.assertIn("### Review status", readme)
        self.assertLess(len(readme.encode("utf-8")), 80_000)

    def test_large_catalog_is_split_by_utf8_bytes(self):
        entry = dict(publication.load_manifest()["notebooks"][0])
        entry.pop("review", None)  # The generated IDs do not own the source review.
        entries = [dict(entry, public_id=f"p-{i:032x}", demonstration="あ" * 4000) for i in range(100)]
        pages = publication.render_catalog({"notebooks": entries})
        self.assertGreater(len(pages), 2)
        self.assertTrue(all(len(p.encode("utf-8")) <= publication.CATALOG_PAGE_BYTE_LIMIT for p in pages.values()))
        self.assertEqual(sum(p.count('public_id: <code>') for p in pages.values()), 100)

    def test_montage_selects_up_to_96_recent_real_previews(self):
        entries = [
            {"public_id": f"p-{index:032x}", "validated_on": f"2026-10-{index:03d}"}
            for index in range(118)
        ]
        with patch("publication.has_real_preview", return_value=True):
            selected = publication.select_montage_entries(entries)
        self.assertEqual(len(selected), 96)
        self.assertEqual(selected[0]["public_id"], entries[-1]["public_id"])
        self.assertEqual(selected[-1]["public_id"], entries[-96]["public_id"])

    def test_montage_grid_expands_for_96_tiles_and_fits_canvas(self):
        columns, rows, tile_width, tile_height = publication.montage_layout(96)
        self.assertEqual((columns, rows), (12, 8))
        self.assertGreaterEqual(tile_width, 80)
        self.assertGreaterEqual(tile_height, 50)
        self.assertLessEqual(columns * tile_width + (columns - 1) * 8, 1200 - 48)
        self.assertLessEqual(rows * tile_height + (rows - 1) * 8, 630 - 112 - 20)

    def test_preview_from_line_wrapped_notebook_output(self):
        notebook = {"cells": [{"cell_type": "code", "outputs": [
            {"data": {"image/png": "iVBORw0KGgo=\n"}}
        ]}]}
        self.assertEqual(publication.get_preview(notebook, 0), publication.PNG_MAGIC)

    def test_notebook_with_error_output_is_rejected(self):
        notebook = {
            "nbformat": 4,
            "cells": [
                {"cell_type": "markdown", "source": ["This cell checks error handling."]},
                {"cell_type": "code", "source": ["raise RuntimeError()"],
                 "outputs": [{"output_type": "error", "ename": "RuntimeError", "evalue": ""}]},
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.ipynb"
            path.write_text(json.dumps(notebook), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "error output"):
                publication.check_notebook(path)

    def test_public_id_and_metadata_must_be_safe(self):
        entry = dict(publication.load_manifest()["notebooks"][0])
        entry["public_id"] = "../../wrong"
        with self.assertRaisesRegex(ValueError, "Invalid public_id"):
            publication.validate_entry(entry)
        entry = dict(publication.load_manifest()["notebooks"][0])
        entry["demonstration"] = "bad | table"
        with self.assertRaisesRegex(ValueError, "table-breaking"):
            publication.validate_entry(entry)

    def test_title_cannot_break_markdown_link(self):
        entry = dict(publication.load_manifest()["notebooks"][0])
        entry["title"] = "A [linked] title"
        self.assertIn("A \\[linked\\] title", publication.row(entry))


if __name__ == "__main__":
    unittest.main()

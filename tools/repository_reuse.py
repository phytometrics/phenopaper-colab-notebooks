"""Record the owner's repository-reuse decision without claiming a license grant."""
import argparse
import json
import os
from pathlib import Path
import re

import revision_release as release


def check_source(notebook, repository, commit):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*/[A-Za-z0-9_][A-Za-z0-9_.-]*", repository):
        raise ValueError("Expected an exact GitHub owner/repository")
    if not re.fullmatch("[0-9a-f]{40}", commit):
        raise ValueError("Pin the upstream commit")
    cells = json.loads(notebook)["cells"]
    text = "\n".join("".join(cell["source"]) for cell in cells)
    if (not re.search(r"https://github\.com/" + re.escape(repository) + r"(?:\.git)?(?=[/\s)`'\"#]|$)", text)
            or not re.search(r"\b"+commit+r"\b", text)):
        raise ValueError("Missing repository or exact source revision")
    if any(cell.get("attachments") for cell in cells) or re.search(
            r"\.pdf\b|\b(?:fitz|pymupdf|pdfimages|pdf2image|pdfplumber)\b", text, re.I):
        raise ValueError("Inspect attachments or possible paper extraction separately")


def record(folder, repository, commit, locator, caption, summary, demonstration):
    identity = release.clearance_identity(folder)
    pid, _, _, _, output, _, _ = release.checked_bundle(folder)
    manifest = release.load(folder/"release.json")
    _, original, _ = release.quality.source(manifest["source_commit"], pid)
    for notebook in (original, output):
        check_source(notebook, repository, commit)
    note = {"basis": "owner-repository-reuse", "files": identity, "public_id": pid,
            "repository": repository, "commit": commit, "locator": release.records.plain(locator, 500),
            "paper_extraction": False, "license_grant_verified": False}
    if (folder/"clearance.json").exists() or (folder.parent/"validated-assets-clearance.json").exists():
        raise ValueError("Preserve existing approval")
    if identity != release.clearance_identity(folder):
        raise ValueError("Dossier changed")
    release.val.durable_json(folder/"owner-repository-reuse.json", note)
    release.save_clearance(folder/"clearance.json", "files", identity, caption, summary, demonstration)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    for name in ("repository", "commit", "locator", "caption", "summary"):
        parser.add_argument("--"+name, required=True)
    parser.add_argument("--demonstration")
    parser.add_argument("--confirmed-repository-assets-only", action="store_true", required=True)
    args = parser.parse_args()
    record(args.bundle, args.repository, args.commit, args.locator, args.caption, args.summary, args.demonstration)

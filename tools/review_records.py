"""Review records and immutable originals for the trusted notebook publisher."""
from __future__ import annotations

import hashlib
import html
import json
from dataclasses import dataclass
from pathlib import Path
import re

RUBRIC = "colab-quality-v1"
ID = re.compile(r"p-[a-f0-9]{32}\Z")
SHA = re.compile(r"[a-f0-9]{40}\Z")
DIGEST = re.compile(r"[a-f0-9]{64}\Z")
MODEL = re.compile(r"[A-Za-z0-9_.:/-]{1,120}\Z")
AXES = {"execution", "images", "visualization", "training"}
PNG = b"\x89PNG\r\n\x1a\n"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def plain(value, maximum=700):
    # Public summaries are deliberately text-only, with source references supplied
    # separately by the trusted runner. Reject likely credentials and raw markup.
    if (not isinstance(value, str) or not value.strip() or len(value) > maximum
            or re.search(r"[<>\x00-\x1f]|https?://|\\|!\[|\]\(", value)
            or re.search(r"(?i)\b(?:sk-(?:proj-)?[\w-]{12,}|gh[pousr]_[\w-]{12,}|Bearer\s+[\w.-]{12,})", value)):
        raise ValueError("Invalid or potentially private public review text")
    return value


def review_result(value, cells):
    if not isinstance(value, dict) or set(value) != {"decision", "scope", "summary", "axes", "findings"}:
        raise ValueError("Invalid review result fields")
    if value["decision"] not in {"pass", "revise", "insufficient_evidence"} or value["scope"] not in {
        "execution_check", "partial_reproduction", "performance_reproduction", "unknown"
    }:
        raise ValueError("Invalid decision or scope")
    plain(value["summary"])
    if not isinstance(value["axes"], dict) or set(value["axes"]) != AXES:
        raise ValueError("All four review axes are required")
    for state in value["axes"].values():
        if state not in {"pass", "revise", "insufficient_evidence", "not_applicable"}:
            raise ValueError("Invalid axis result")
    findings = value["findings"]
    if not isinstance(findings, list) or len(findings) > 12:
        raise ValueError("Invalid findings")
    for finding in findings:
        if not isinstance(finding, dict) or set(finding) != {"axis", "priority", "cells", "evidence", "change", "acceptance"}:
            raise ValueError("Invalid finding fields")
        if finding["axis"] not in AXES or finding["priority"] not in {"critical", "high", "normal"}:
            raise ValueError("Invalid finding priority or axis")
        loc = finding["cells"]
        if not isinstance(loc, list) or not 1 <= len(loc) <= 12 or any(type(i) is not int or not 0 <= i < cells for i in loc):
            raise ValueError("Finding needs actual zero-based cell locators")
        for field in ("evidence", "change", "acceptance"):
            plain(finding[field])
    failing = {axis for axis, state in value["axes"].items() if state == "revise"}
    if failing != {f["axis"] for f in findings} or bool(failing) != (value["decision"] == "revise"):
        raise ValueError("Decision, failing axes, and findings disagree")
    if value["decision"] == "pass" and ("insufficient_evidence" in value["axes"].values() or value["scope"] == "unknown"):
        raise ValueError("Insufficient evidence cannot pass")
    return value


def minor_only(result):
    return (result["decision"] == "revise"
            and result["scope"] in ("partial_reproduction", "execution_check")
            and result["axes"]["execution"] == "pass"
            and result["axes"]["images"] == "pass"
            and result["axes"]["training"] in ("pass", "not_applicable")
            and result["axes"]["visualization"] == "revise"
            and bool(result["findings"])
            and all(f["axis"] == "visualization" and f["priority"] == "normal"
                    for f in result["findings"]))


def improved(before, after):
    old, new = before["result"], after["result"]
    return (minor_only(new) and old["decision"] == "revise"
            and old["axes"]["visualization"] == "revise"
            and any(state == "revise" and new["axes"][axis] == "pass"
                    for axis, state in old["axes"].items())
            and (any(f["priority"] in ("critical", "high") for f in old["findings"])
                 or len(new["findings"]) < len(old["findings"])))


def warning(result):
    lines = ["## ⚠️ 改訂済み・一部課題あり / Revised with known limitations",
             "Colabで実行確認済み。独立レビュー未合格。図の解釈には以下の制約があります。",
             "Executed in Colab. Independent review still requests changes. "
             "Review cell numbers exclude this notice.", "", note(result["summary"]), ""]
    lines.extend("- " + note(f["evidence"]) for f in result["findings"])
    cell = dict(cell_type="markdown", id="review-limitations", metadata={}, source="\n\n".join(lines))
    return json.dumps(cell, ensure_ascii=False).encode() + b","


def annotate(output, result):
    # Insert exactly one removable markdown cell. Preserve every executed byte.
    pos = re.search(rb'"cells"\s*:\s*\[', output).end()
    data = output[:pos] + warning(result) + output[pos:]
    doc = json.loads(data)
    if doc["cells"].pop(0) != json.loads(warning(result)[:-1]) or doc != json.loads(output):
        raise ValueError("Ambiguous notebook cell sequence")
    return data


def load_record(path, public_id, notebook):
    if not path.is_file() or path.stat().st_size > 60_000:
        raise ValueError("Missing or oversized review record")
    value = json.loads(path.read_bytes())
    if (value.get("rubric") != RUBRIC or value.get("public_id") != public_id
            or value.get("notebook_sha256") != digest(notebook)
            or not isinstance(value.get("model"), str) or not MODEL.fullmatch(value["model"])
            or not SHA.fullmatch(str(value.get("source_commit")))
            or (value.get("preview_sha256") is not None and not DIGEST.fullmatch(str(value["preview_sha256"])))):
        raise ValueError("Review identity does not match notebook")
    extra = set()
    if "executed_sha256" in value:
        extra = {"executed_sha256", "prior_review_sha256"}
        result = review_result(value["result"], len(json.loads(notebook)["cells"]) - 1)
        if (not minor_only(result) or not value.get("parent_sha256")
                or not DIGEST.fullmatch(str(value.get("prior_review_sha256")))):
            raise ValueError("Invalid limitation receipt")
        raw = notebook.replace(warning(result), b"", 1)
        if digest(raw) != value["executed_sha256"] or annotate(raw, result) != notebook:
            raise ValueError("Warning or executed bytes changed")
    if set(value) - extra != {"rubric", "public_id", "source_commit", "notebook_sha256", "preview_sha256",
                      "model", "parent_sha256", "images_inspected", "evidence_sha256", "result"}:
        raise ValueError("Unexpected review fields")
    if (value["parent_sha256"] is not None and not DIGEST.fullmatch(str(value["parent_sha256"]))) or (
            value["evidence_sha256"] is not None and not DIGEST.fullmatch(str(value["evidence_sha256"]))):
        raise ValueError("Invalid review evidence hash")
    if type(value["images_inspected"]) is not int or not 0 <= value["images_inspected"] <= 4:
        raise ValueError("Invalid image count")
    review_result(value["result"], len(json.loads(notebook)["cells"]))
    return value


def note(value):
    return html.escape(value).replace("[", "&#91;").replace("]", "&#93;").replace("|", "&#124;").replace("`", "&#96;")


def record_path(repo, record, *, cache=False):
    stem = record["notebook_sha256"]
    if not cache:
        stem += "-" + digest(json.dumps(record, sort_keys=True, ensure_ascii=False).encode())
    return repo / "reviews" / "records" / record["public_id"] / (stem + ".json")


def save_record(repo, record, *, cache=False):
    path = record_path(repo, record, cache=cache)
    if path.exists():
        if json.loads(path.read_bytes()) != record:
            raise ValueError("This notebook version already has a different public review")
    else:
        dump(path, record)


def public_records(repo):
    for path in sorted((repo / "reviews" / "records").glob("*/*.json")):
        row = json.loads(path.read_bytes())
        pid, sha = path.parent.name, row["notebook_sha256"]
        if (not ID.fullmatch(pid) or not DIGEST.fullmatch(sha)
                or row["public_id"] != pid or record_path(repo, row) != path
                or row.get("result", {}).get("decision") not in {"pass", "revise", "insufficient_evidence"}):
            raise ValueError("Invalid stored review index row")
        yield path, row


@dataclass(frozen=True)
class PublicationReview:
    status: str
    detail: str
    record_path: str
    notebook_version: int
    notebook_sha256: str
    preview_sha256: str | None


def current_publication_reviews(repo, public_ids) -> dict[str, PublicationReview]:
    """Resolve public reviews against the published notebook and preview bytes."""
    candidates = {}
    for path, record in public_records(repo):
        pid = record["public_id"]
        if pid in public_ids:
            candidates.setdefault(pid, []).append((path, record))

    statuses = {}
    priority = {"limited": 0, "revise": 0, "insufficient_evidence": 1, "revised": 2, "pass": 3}
    for pid, reviews in candidates.items():
        notebook_sha = digest((repo / "notebooks" / f"{pid}.ipynb").read_bytes())
        preview = repo / "assets" / "previews" / f"{pid}.png"
        preview_sha = digest(preview.read_bytes()) if preview.is_file() else None
        matches = []
        for path, record in reviews:
            if record["notebook_sha256"] != notebook_sha or record["preview_sha256"] != preview_sha:
                continue
            decision = record["result"]["decision"]
            record_link = path.relative_to(repo).as_posix()
            detail = record_link
            version = 1
            if record["parent_sha256"] is not None:
                archive = f"archive/{pid}/README.md"
                archive_path = repo / archive
                heading = f"## Revision `{notebook_sha[:12]}`"
                history = archive_path.read_text(encoding="utf-8") if archive_path.is_file() else ""
                revision = history.partition(f"\n{heading}\n")[2].split("\n## ", 1)[0]
                limited = decision == "revise" and "executed_sha256" in record
                if limited:
                    load_record(path, pid, (repo / "notebooks" / f"{pid}.ipynb").read_bytes())
                if (decision != "pass" and not limited) or f"](../../{detail})" not in revision:
                    continue
                order = re.findall(r"(?m)^## Revision `([a-f0-9]{12})`$", history)
                if order.count(notebook_sha[:12]) != 1:
                    raise ValueError("Ambiguous public revision history")
                version = order.index(notebook_sha[:12]) + 2
                decision, detail = ("limited" if limited else "revised"), f"{archive}#revision-{notebook_sha[:12]}"
            matches.append(PublicationReview(decision, detail, record_link, version, notebook_sha, preview_sha))
        if matches:
            # A recorded release establishes the artifact's version. A duplicate
            # first-review result must not downgrade it to the initial version.
            released = [match for match in matches if match.notebook_version > 1]
            statuses[pid] = min(released or matches, key=lambda match: (priority[match.status], match.detail))
    return statuses


def current_reviews(repo, public_ids) -> dict[str, tuple[str, str]]:
    return {pid: (review.status, review.detail)
            for pid, review in current_publication_reviews(repo, public_ids).items()}


def update_reviews(repo):
    root = repo / "reviews"
    root.mkdir(exist_ok=True)
    lines = ["# Independent notebook reviews", "", "Reviews describe a specific notebook version. They do not approve a PhenoPaper Catalog entry.",
             "", "[Initial versions and revision notes](../archive/README.md)", "", "| Notebook | Version | Decision | Review |", "|---|---|---|---|"]
    for path, row in public_records(repo):
        pid, sha = row["public_id"], row["notebook_sha256"]
        lines.append(f"| [{pid}](../notebooks/{pid}.ipynb) | `{sha[:12]}` | {row['result']['decision']} | [Record](records/{pid}/{path.name}) |")
    (root / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def archive_revision(repo, old_entry, old, old_preview, new, before, after, old_commit, revision_summary):
    """Write the first reviewed version byte for byte, in the publication transaction."""
    pid = before["public_id"]
    preview_sha = digest(old_preview) if old_preview is not None else None
    if (not ID.fullmatch(pid) or not SHA.fullmatch(old_commit)
            or digest(old) != before["notebook_sha256"] or preview_sha != before["preview_sha256"]
            or digest(new) != after["notebook_sha256"] or after["parent_sha256"] != digest(old)
            or before["source_commit"] != after["source_commit"]
            or before["result"]["decision"] != "revise" or (after["result"]["decision"] != "pass" and not (
                "executed_sha256" in after and improved(before, after)))
            or before["model"] != after["model"] or digest(old) == digest(new)):
        raise ValueError("Revision requires a pinned actionable review and an independent pass on the changed notebook")
    plain(revision_summary, 1000)
    root = repo / "archive" / pid
    root.mkdir(parents=True, exist_ok=True)
    marker = root / "original.json"
    initial = root / "initial.ipynb"
    preview = root / "initial-preview.png"
    if marker.exists():
        metadata = json.loads(marker.read_bytes())
        if digest(initial.read_bytes()) != metadata["notebook_sha256"] or (
            (digest(preview.read_bytes()) if preview.exists() else None) != metadata["preview_sha256"]
        ):
            raise ValueError("Existing initial archive was modified")
    else:
        if initial.exists() or preview.exists() or (root / "README.md").exists():
            raise ValueError("Incomplete initial archive")
        if old_preview is not None and not old_preview.startswith(PNG):
            raise ValueError("Original preview is not PNG")
        metadata = {"source_commit": old_commit, "notebook_sha256": digest(old), "preview_sha256": preview_sha,
                    "validated_on": old_entry["validated_on"], "preview_caption": (old_entry.get("preview") or {}).get("caption")}
        initial.write_bytes(old)
        if old_preview is not None:
            preview.write_bytes(old_preview)
        dump(marker, metadata)
    readme = root / "README.md"
    if readme.exists():
        header = readme.read_text(encoding="utf-8").rstrip()
    else:
        header = (
            f"# {note(old_entry['title'])}\n\n[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/{pid})"
            f" · [Current notebook](../../notebooks/{pid}.ipynb) · [Initial notebook](initial.ipynb)\n\n"
            f"Initial validation date: {metadata['validated_on']}\n\n"
            f"Source commit: `{metadata['source_commit']}`\n\n"
        )
        header += ("![Initial preview](initial-preview.png)\n\n"
                   + note(metadata["preview_caption"] or "Initial preview")) if preview.exists() else "No initial preview was published."
    before_path = "../../" + record_path(repo, before).relative_to(repo).as_posix()
    after_path = "../../" + record_path(repo, after).relative_to(repo).as_posix()
    label = "Known limitations · review requested changes" if "executed_sha256" in after else "Passed re-review"
    readme.write_text(
        f"{header}\n\n## Revision `{digest(new)[:12]}`\n\n"
        f"[Reason and findings]({before_path}) · [{label}]({after_path})\n\n"
        f"{note(revision_summary)}\n\nValidation: {note(after['result']['summary'])}\n", encoding="utf-8")
    archive = repo / "archive"
    entries = [p.name for p in sorted(archive.iterdir()) if ID.fullmatch(p.name) and (p / "README.md").is_file()]
    (archive / "README.md").write_text(
        "# Initial notebook versions\n\nThese records are revision history, outside the current notebook catalog.\n\n"
        + "".join(f"- [{name}]({name}/README.md)\n" for name in entries), encoding="utf-8")
    save_record(repo, before)
    save_record(repo, after)
    update_reviews(repo)

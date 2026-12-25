"""Local source readiness checks. Never grant execution or publication approval."""
from __future__ import annotations

import json
import re

import review_model as model
import review_records as records


def scope_text(text):
    text = records.plain(text, 520).strip()
    if len(text) < 30 or re.search(r"[\[\]|`]|(?:www\.|://)", text, re.I):
        raise ValueError("Unsafe or incomplete proposed demonstration")
    return text


def source_packet(packet, key, cells):
    """Encode long drafts without JSON escaping multiline source or repeating empty outputs."""
    header = {**packet, key: [{k: v for k, v in cell.items() if k not in ("source", "outputs")}
                               for cell in cells]}
    return json.dumps(header, ensure_ascii=False, separators=(",", ":")) + "".join(
        f"\nUntrusted cell {cell['cell']} ({len(cell['source'])} chars)\n{cell['source']}" for cell in cells)


def audit(result, cells, findings):
    if set(result) != {"demonstration", "checks"} or not isinstance(result["checks"], list):
        raise ValueError("Expected demonstration and finding checks")
    scope = scope_text(result["demonstration"])
    seen, pending, locators = set(), [], []
    for check in result["checks"]:
        if not isinstance(check, dict) or set(check) != {"finding", "cell", "quote"}:
            raise ValueError("Malformed local check")
        i, cell, quote = check["finding"], check["cell"], check["quote"]
        if type(i) is not int or not 0 <= i < len(findings) or i in seen:
            raise ValueError("Invalid or repeated finding")
        seen.add(i)
        if cell is None:
            pending.append(i)
            continue
        if type(cell) is not int or not -1 <= cell < len(cells):
            raise ValueError("Invalid source locator")
        if (findings[i].get("axis") == "local_narrative" or findings[i].get("draft_check")) and cell not in findings[i]["cells"]:
            pending.append(i)
            continue
        text = scope if cell == -1 else cells[cell]["source"]
        if (cell == -1 and not re.search(r"published scope|catalog|public description|manifest",
                                        json.dumps(findings[i]), re.I)):
            pending.append(i)
        elif not isinstance(quote, str) or not 4 <= len(quote.strip()) <= 400 or quote not in text:
            pending.append(i)
        else:
            locators.append({"finding": i, "cell": cell, "quote_sha256": records.digest(quote.encode())})
    if len(seen) != len(findings):
        raise ValueError("Incomplete local check")
    return scope, sorted(pending), locators


def iterate(working, findings, scope, edit, inspect, *, first_agent=False, progress=None, initial_active=None):
    """Bound work before a clean run. Always recheck earlier findings for regressions."""
    state = progress.data if progress else {}
    active = state.get("active", initial_active or list(range(len(findings))))
    history = list(state.get("history", []))
    changed = set(state.get("changed", []))
    scope = state.get("prior_scope", scope)
    for turn in range(state.get("turn", 0), 4):
        # A rejected patch already consumed the corrective retry. Switch
        # interfaces once instead of asking for the same patch again.
        fallback = bool(history and history[-1].get("patch_rejected"))
        direct = (first_agent and turn == 0) or turn == 2 or fallback
        if state.get("turn") == turn and "doc" in state:
            doc, meta = state["doc"], state["meta"]
        else:
            try:
                doc, meta = edit(working, [findings[i] for i in active], direct)
            except model.RevisionOutputError as exc:
                if turn >= 2 or (history and "edit_error" in history[-1]):
                    raise
                if "no safe automatic edit" in str(exc):
                    raise
                history.append({"edit_error": str(exc)[:200], "patch_rejected": not direct})
                continue
            changed.update(meta["edited_cells"])
            if progress:
                progress.save(turn=turn, active=active, history=list(history), changed=sorted(changed),
                              prior_scope=scope, doc=doc, meta=meta, description=None)
        outstanding = [active[i] for i in meta["unresolved_findings"]]
        scope, active, locators = inspect(doc, scope, outstanding)
        history.append({"protocol": meta["patch_protocol"], "author_open": outstanding, "pending": active})
        if not active:
            return doc, {**meta, "edited_cells": sorted(changed), "unresolved_findings": [],
                         "local_rounds": history, "scope_proposal": scope, "source_checks": locators}
        if (len(history) >= 2 and history[-2].get("pending") == active
                and progress is not None):
            raise model.RevisionOutputError(f"No local progress on findings {active}; stop before Colab")
        if turn == 2 and (not progress or len(active) != 1 or not (
                findings[active[0]].get("draft_check") or findings[active[0]].get("axis") == "local_narrative")):
            break
        working = json.dumps(doc, ensure_ascii=False).encode()
    raise model.RevisionOutputError(f"Local revision incomplete after {turn+1} rounds; pending findings {active}")


def linked_edits(findings, doc):
    """Expand only explicit cross-references in an advisory, never a new code permission."""
    result = []
    for item in findings:
        if not item.get("draft_check"):
            result.append(item)
            continue
        cited = list(item["cells"])
        for group in re.findall(r"\bcells?\s+(\d{1,5}(?:(?:,\s*(?:and\s+)?|\s+and\s+)\d{1,5})*)",
                                item["change"], re.I):
            for value in re.findall(r"\d+", group):
                i = int(value)
                if (i < len(doc["cells"]) and i not in cited and len(cited) < 5
                        and doc["cells"][i]["cell_type"] in ("code", "markdown")):
                    cited.append(i)
        result.append(dict(item, cells=cited))
    return result

"""Execute a pinned revision only on an owned remote Colab runtime."""
from __future__ import annotations

import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
from string import Formatter
import subprocess
import uuid

from colab_cli_entrypoint import CONNECTION_LOST_EXIT
import quality_review as quality

RUNTIMES = {"CPU": ("CPU",), "T4 GPU": ("T4",), "CPU + T4 GPU": ("CPU", "T4")}
MAX_ARTIFACT = 100_000_000
MAX_CELL_SECONDS = 1800
MAX_RUN_SECONDS = 4200
PROVIDER_REFUSED = "Colab provider refused the requested runtime"
PROVIDER_UNAVAILABLE = "Colab provider temporarily unavailable during allocation"
SAFE_SESSION = re.compile(r"ppq-[a-f0-9]{24}\Z")
PRIVATE = re.compile(r"\b(?:drive\s*\.\s*mount|auth\s*\.\s*authenticate_user|userdata|google\.auth\.default|getpass)\b")
SENSITIVE = {"eval", "exec", "compile", "__import__", "system", "popen", "subprocess", "socket", "urlopen",
             "urlretrieve", "requests", "urllib", "httpx", "wget", "gdown", "importlib", "runpy", "ctypes", "cloudpickle",
             "pickle", "torch.hub", "os.environ", "os.getenv", "shutil.unpack_archive", "download", "from_pretrained",
             "get_ipython"}
SAFE_ADDED_IMPORTS = {"collections", "copy", "dataclasses", "itertools", "json", "math", "operator", "pathlib",
                      "random", "statistics", "typing", "warnings", "numpy", "matplotlib", "pandas"}
PYTHON_CELL_MAGICS = ("%capture", "%time", "%timeit")
R_NOBS_DIAGNOSTIC = "Rscript reported that the fitted model has no nobs method."


class ManualValidation(ValueError):
    """Not suitable for unattended execution; keep the draft and explain why."""


class BadExecution(ValueError):
    """Evidence of an error in the attempted notebook execution."""

    def __init__(self, message, *, cell=None, error=None, evidence=None, diagnostic=None):
        super().__init__(message)
        self.cell, self.error, self.evidence = cell,error,evidence
        self.diagnostic = diagnostic

    def record(self):
        result = {"cell": self.cell, "type": self.error, "file": self.evidence}
        if self.diagnostic:
            result["diagnostic"] = self.diagnostic
        return result


class RuntimeProblem(RuntimeError):
    """Provider, cleanup or evidence problem, not a scientific failure."""


def stamp():
    return datetime.now(timezone.utc).isoformat()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, limit=MAX_ARTIFACT):
    if path.is_symlink() or not path.is_file() or not 0 < path.stat().st_size <= limit:
        raise RuntimeProblem("Required Colab artifact missing or too large")
    return path.read_bytes()


def durable_json(path, value):
    tmp = path.with_suffix(".next")
    with tmp.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(tmp, path)


def notebook(raw):
    doc = json.loads(raw)
    if doc.get("nbformat") != 4 or not isinstance(doc.get("cells"), list):
        raise ValueError("Expected an nbformat 4 notebook")
    return doc


def cells(doc):
    return [(c["cell_type"], quality.lines(c.get("source"))) for c in doc["cells"]]


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        left = dotted(node.value)
        return left + "." + node.attr if left else node.attr
    return ""


def capabilities(text, *, protected=None):
    shells = Counter()
    python = []
    for i,line in enumerate(text.splitlines()):
        stripped = line.lstrip()
        if stripped.startswith(("!", "%", "?")):
            if stripped.startswith("%%"):
                if i != 0 or stripped[1:].split()[0] not in PYTHON_CELL_MAGICS:
                    raise ManualValidation("Changed cell uses a non-Python cell magic")
            elif stripped.startswith(("%run", "%load")):
                raise ManualValidation("Changed cell uses a file-executing or non-Python magic")
            if protected is not None:
                protected.add((i+1, i+1))
            shells[stripped] += 1
            python.append(line[:len(line)-len(stripped)] + "pass")
        else:
            python.append(line)
    try:
        tree = ast.parse("\n".join(python))
    except (SyntaxError, RecursionError):
        raise ManualValidation("Changed code could not be safely inspected as Python") from None
    imports = set()
    calls = Counter()
    format_issues = Counter()
    aliases = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for mod in node.names:
                imports.add(mod.name)
                aliases[mod.asname or mod.name] = mod.name
        elif isinstance(node, ast.ImportFrom):
            for member in node.names:
                imports.add((node.module or "") + "." + member.name)
                aliases[member.asname or member.name] = (node.module or "")+"."+member.name
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            # Literal keyword formatting often wraps embedded R or shell text.
            # A newly introduced unescaped brace can fail before that script starts.
            func = node.func
            if (isinstance(func, ast.Attribute) and func.attr == "format"
                    and isinstance(func.value, ast.Constant) and isinstance(func.value.value, str)
                    and not node.args and all(kw.arg is not None for kw in node.keywords)):
                try:
                    fields = {re.split(r"[.\[]", field, 1)[0]
                              for _, field, _, _ in Formatter().parse(func.value.value) if field is not None}
                except ValueError:
                    format_issues[("unescaped brace",)] += 1
                else:
                    missing = fields - {kw.arg for kw in node.keywords}
                    if missing:
                        format_issues[tuple(sorted(missing))] += 1
            key = dotted(node.func)
            first, dot, rest = key.partition(".")
            expanded = aliases.get(first, first) + dot + rest
            if any(k.startswith(s+".") or k.endswith("."+s) or k == s
                   for s in SENSITIVE for k in (key, expanded)):
                if protected is not None:
                    protected.add((node.lineno, node.end_lineno))
                calls[ast.dump(node, include_attributes=False)] += 1
        elif isinstance(node, ast.Name) and node.id.startswith("__") and node.id not in {"__name__", "__file__"}:
            calls[node.id] += 1
    return shells, imports, calls, format_issues


def edit_guidance(source):
    """Give both editors the same line numbers used by the execution gate."""
    spans = set()
    try:
        capabilities(source, protected=spans)
    except ManualValidation:
        return {"read_only": True}
    return {"preserve_lines": sorted(spans)} if spans else {}


def column_usage(sources):
    """Index literal row keys and same-dictionary reads without executing notebook code."""
    writes, reads, known = {}, {}, set()
    for index,(kind,source) in enumerate(sources):
        if kind != "code":
            continue
        try:
            tree = ast.parse(source)
        except (ValueError, SyntaxError, RecursionError):
            continue
        tables = {n.args[0].id for n in ast.walk(tree) if isinstance(n,ast.Call)
                  and dotted(n.func).endswith(".DataFrame") and n.args and isinstance(n.args[0],ast.Name)}
        for node in ast.walk(tree):
            if isinstance(node,ast.Subscript) and isinstance(node.ctx,ast.Store):
                if isinstance(node.slice,ast.Constant) and isinstance(node.slice.value,str):
                    known.add(node.slice.value)
            if (isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)
                    and node.func.attr=="append" and isinstance(node.func.value,ast.Name)
                    and node.func.value.id in tables and len(node.args)==1 and isinstance(node.args[0],ast.Dict)):
                row=node.args[0]
                for key,value in zip(row.keys,row.values):
                    if isinstance(key,ast.Constant) and isinstance(key.value,str):
                        known.add(key.value)
                        writes.setdefault((index,node.func.value.id,ast.dump(value)),set()).add(key.value)
            if isinstance(node,ast.Dict):
                group={}
                for expr in node.values:
                    for sub in ast.walk(expr):
                        if (isinstance(sub,ast.Subscript) and isinstance(sub.value,ast.Name)
                                and isinstance(sub.slice,ast.Constant) and isinstance(sub.slice.value,str)):
                            group.setdefault(sub.value.id,{})[sub.slice.value]=sub.lineno
                for name,columns in group.items():
                    reads.setdefault((index,name),[]).append(columns)
    return writes,reads,known


def check_column_renames(original, candidate):
    """Catch partial renames in generated summaries during authoring only."""
    before,old_reads,_=column_usage(cells(original))
    after,reads,known=column_usage(cells(candidate))
    for key,values in before.items():
        updated=after.get(key,set())
        if len(values)!=1 or len(updated)!=1:
            continue
        old,new=next(iter(values)),next(iter(updated))
        if old==new or old in known:
            continue
        for (cell,name),groups in reads.items():
            previous=old_reads.get((cell,name),[])
            if not any(old in group and new not in group for group in previous):
                continue
            for group in groups:
                if old in group and new in group:
                    raise ManualValidation(f"Cell {cell} line {group[old]} still reads the old column "
                                           f"after a rename in cell {key[0]}. Update all summary lookups.")


def eligible(original, draft):
    old, new = notebook(original), notebook(draft)
    a, b = cells(old), cells(new)
    if len(a) != len(b) or any(x[0] != y[0] for x, y in zip(a, b)) or a == b:
        raise ManualValidation("Draft must be a source-only change to the pinned notebook")
    if old.get("metadata", {}) != new.get("metadata", {}) or new.get("metadata", {}).get("kernelspec", {}).get("name", "python3") != "python3":
        raise ManualValidation("Kernel or notebook metadata requires inspection")
    # Reapply the revision gate in case an older artifact was altered.
    try:
        quality.apply_edits(original, {"edits": [{"cell":i, "source":y[1]}
                           for i,(x,y) in enumerate(zip(a,b)) if x != y]})
    except ValueError:
        raise ManualValidation("Draft did not pass source, URL or credential checks") from None
    changed = []
    for i, ((kind, previous), (_, current), entry) in enumerate(zip(a,b,new["cells"])):
        if kind == "code":
            if entry.get("outputs") or entry.get("execution_count") is not None:
                raise ManualValidation("Draft includes saved code outputs")
            if PRIVATE.search(current) or quality.CREDENTIAL.search(current):
                raise ManualValidation(f"Cell {i} may require private Colab credentials or Drive")
            if previous != current:
                try:
                    old_shell, old_import, old_calls, old_formats = capabilities(previous)
                    shell, imports, calls, formats = capabilities(current)
                except ManualValidation as exc:
                    raise ManualValidation(f"Cell {i}: {exc}") from None
                if shell - old_shell or calls - old_calls or any(
                        mod.split(".")[0] not in SAFE_ADDED_IMPORTS for mod in imports - old_import):
                    raise ManualValidation(f"Cell {i} changes shell, network, dynamic code or dependency setup")
                if formats - old_formats:
                    raise ManualValidation(f"Cell {i} introduces unescaped braces or missing arguments in a literal format string")
        if previous != current:
            changed.append(i)
    if not any(kind == "code" and text.strip() for kind,text in b):
        raise ManualValidation("Notebook has no executable cells")
    return changed


def output_counts(doc):
    counts = Counter()
    for i, cell in enumerate(doc["cells"]):
        outputs = cell.get("outputs", [])
        for out in outputs:
            if out.get("output_type") == "error":
                name = str(out.get("ename", "Error"))
                safe = name if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,60}",name) else "Error"
                message = str(out.get("evalue", ""))[:700]
                files = re.findall(r"(?<![A-Za-z0-9_])[A-Za-z0-9_-]+\.(?:csv|txt|png|jpe?g|zip|json|tif|npy|npz|pth)(?![A-Za-z0-9_])",
                                   message, re.I)
                file = files[-1] if files and safe == "FileNotFoundError" else None
                diagnostic = None
                if safe == "RuntimeError" and re.fullmatch(r"Rscript failed \(exit [1-9][0-9]{0,2}\); see stderr above\.", message):
                    for stream in outputs:
                        if stream.get("output_type") != "stream" or stream.get("name") != "stderr":
                            continue
                        stderr = quality.lines(stream.get("text"))[:32_768]
                        if re.search(r"(?m)^Error in nobs\.default\([^\n]{1,120}\)\s*:\s*no 'nobs' method is available\s*$", stderr):
                            diagnostic = R_NOBS_DIAGNOSTIC
                            break
                raise BadExecution(f"Notebook cell {i}: {safe}", cell=i, error=safe, evidence=file, diagnostic=diagnostic)
            data = out.get("data") or {}
            counts["images"] += int(any(kind.startswith("image/") for kind in data))
            counts["text"] += int(bool(out.get("text") or data.get("text/plain")))
            counts["tables"] += int("text/html" in data and "<table" in quality.lines(data["text/html"]).lower())
    return {name: counts[name] for name in ("images", "text", "tables")}


def verify_output(draft, output, history, hardware, exit_code):
    planned, actual = notebook(draft), notebook(output)
    expected = [(i, text) for i,(kind,text) in enumerate(cells(planned)) if kind == "code"]
    if cells(actual) != cells(planned):
        raise RuntimeProblem("Executed notebook source differs from the queued draft")
    counts = output_counts(actual)  # v0.7.5 can exit zero with an error output.
    events = [json.loads(line) for line in history.decode().splitlines() if line.strip()]
    creation = [event for event in events if event.get("event_type") == "session_created"]
    if len(creation) != 1 or creation[0].get("accelerator") != ("NONE" if hardware == "CPU" else "T4"):
        raise RuntimeProblem("Fresh Colab runtime or requested hardware could not be verified")
    executed = [event for event in events if event.get("event_type") == "execution"]
    if exit_code or len(executed) != len(expected):
        raise RuntimeProblem(f"Full Colab execution could not be verified ({len(executed)}/{len(expected)} code cells)")
    for serial, ((i, text), event) in enumerate(zip(expected, executed)):
        cell = actual["cells"][i]
        if (text != event.get("code") or cell.get("id") != event.get("cell_id") or not cell.get("id")
                or event.get("cell_index") != (serial if len(expected)>1 else None)
                or not isinstance(event.get("outputs"), list)):
            raise RuntimeProblem("Colab execution history does not match the saved code cells")
        if any(out.get("output_type") == "error" for out in event["outputs"]):
            raise BadExecution(f"Colab execution history reports an error in notebook cell {i}")
    return {"executed_code_cells": len(executed), "outputs": counts, "executed_sha256": sha(output)}


def _console_script_interpreter(cli):
    try:
        with Path(cli).open("rb") as script:
            shebang = script.readline(512).rstrip(b"\r\n")
            header = script.read(512)
    except OSError:
        return None
    match = re.fullmatch(rb"#!(/[^\s]*/python(?:\d+(?:\.\d+)?)?)", shebang)
    if match and b"from colab_cli.cli import main" in header.splitlines():
        return os.fsdecode(match[1])
    return None


def cli_run(cli, arguments, log, env, timeout):
    command = [str(cli), *arguments]
    if arguments and arguments[0] == "exec":
        interpreter = _console_script_interpreter(cli)
        if interpreter:
            wrapper = Path(__file__).with_name("colab_cli_entrypoint.py")
            command = [interpreter, str(wrapper), *command]
    with log.open("ab") as stream:
        try:
            return subprocess.run(command, stdin=subprocess.DEVNULL, stdout=stream,
                                  stderr=subprocess.STDOUT, env=env, timeout=timeout, check=False).returncode
        except subprocess.TimeoutExpired:
            return None


def stop_owned(cli, session, folder, env):
    if not SAFE_SESSION.fullmatch(session):
        raise RuntimeProblem("Cannot stop a session not owned by quality validation")
    log_path = folder/"stop.log"
    previous = log_path.stat().st_size if log_path.exists() else 0
    code = cli_run(cli, ["stop", "-s", session], log_path, env, 70)
    if code != 0:
        raise RuntimeProblem("Owned Colab runtime cleanup could not be confirmed")
    with log_path.open("rb") as stream:
        stream.seek(previous)
        log = stream.read().decode(errors="replace")
    if not stop_confirmed(log, session):
        raise RuntimeProblem("Owned Colab runtime cleanup could not be confirmed")


def stop_confirmed(log, session):
    return "Session terminated." in log or f"Session '{session}' not found." in log


def provider_unavailable(log):
    return bool(re.search(r"(?m)^ColabRequestError: Failed to issue request POST\b", log)
                and log.rstrip().endswith(": Service Unavailable"))


def environment(folder):
    # No production environment variables or --env values reach the remote notebook.
    scratch = folder/"tmp"
    scratch.mkdir(exist_ok=True, mode=0o700)
    return {"HOME": str(Path.home()), "PATH": os.environ.get("PATH","/usr/bin:/bin"),
            "TMPDIR": str(scratch), "NO_COLOR": "1", "TERM": "dumb", "PYTHONUNBUFFERED": "1"}


def run_runtime(cli, hardware, draft, folder, admission, before_allocate, current):
    from colab_allocation import AllocationUncertain, AllocationWait
    session = "ppq-" + uuid.uuid4().hex[:24]
    env = environment(folder)
    input_path = folder/"candidate.ipynb"
    input_path.write_bytes(draft)
    attempt = {"session": session, "runtime": hardware, "started_at": stamp(), "draft_sha256": sha(draft),
               "phase": "preflight"}
    state_path = folder/"attempt.json"
    durable_json(state_path, attempt)
    cleanup_needed = False
    problem = None
    try:
        with admission(cli, env=env) as (_sessions, allocate):
            if not current():
                raise ManualValidation("Published version changed before Colab allocation")
            before_allocate(hardware)
            attempt["phase"] = "allocation_requested"
            durable_json(state_path, attempt)
            cleanup_needed = True
            cmd = ["new","-s",session] + (["--gpu","T4"] if hardware == "T4" else [])
            with (folder/"new.log").open("wb") as log:
                result = allocate(cmd, stdout=log, stderr=subprocess.STDOUT)
            if result.returncode:
                log = (folder/"new.log").read_text(errors="replace")
                if "Allocation refused (precondition failed)" in log:
                    cleanup_needed = False  # The gateway explicitly rejected assignment.
                    raise AllocationWait(PROVIDER_REFUSED)
                if provider_unavailable(log):
                    # A failed POST can still have allocated a runtime. The finally block must confirm cleanup.
                    raise AllocationWait(PROVIDER_UNAVAILABLE)
                raise RuntimeProblem("Colab runtime creation failed; see new.log")
        if cli_run(cli, ["status","-s",session], folder/"status.log",env,35) != 0:
            raise RuntimeProblem("Colab runtime status could not be confirmed")
        status = (folder/"status.log").read_text(errors="replace")
        if not re.search(r"^\["+re.escape(session)+r"\].*\| Hardware: "+re.escape(hardware)+r" \|", status, re.M):
            raise RuntimeProblem("Colab runtime status did not confirm the requested hardware")
        attempt["phase"] = "executing"
        durable_json(state_path, attempt)
        code = cli_run(cli, ["exec","-s",session,"-f",str(input_path),"--timeout",str(MAX_CELL_SECONDS)],
                       folder/"exec.log",env,MAX_RUN_SECONDS)
        attempt["cli_exit_code"] = code
        durable_json(state_path, attempt)
        log_code = cli_run(cli, ["log","-s",session,"-o",str(folder/"cells.jsonl")],folder/"history.log",env,90)
        if code is None:
            raise RuntimeProblem("Colab execution timed out; not retried automatically")
        if code == CONNECTION_LOST_EXIT:
            raise RuntimeProblem("Colab kernel connection was lost during execution; not retried automatically")
        if log_code != 0:
            raise RuntimeProblem("Colab cell history could not be exported")
        executed = folder/"candidate_output.ipynb"
        if code != 0 and not executed.is_file():
            raise RuntimeProblem("Colab CLI exited before writing its output; see exec.log")
        evidence = verify_output(draft, read(executed), read(folder/"cells.jsonl"), hardware, code)
        attempt.update(evidence)
        return evidence
    except (ManualValidation, RuntimeProblem, BadExecution, AllocationWait, AllocationUncertain, OSError, ValueError) as exc:
        problem = type(exc).__name__
        raise
    finally:
        if cleanup_needed:
            try:
                stop_owned(cli, session, folder, env)
            except (RuntimeProblem, OSError):
                attempt.update(phase="cleanup_unconfirmed", failure=problem, finished_at=stamp())
                durable_json(state_path, attempt)
                raise RuntimeProblem("Owned Colab runtime cleanup is unconfirmed; inspect the attempt before retrying") from None
        attempt.update(phase="finished", failure=problem, finished_at=stamp())
        durable_json(state_path, attempt)

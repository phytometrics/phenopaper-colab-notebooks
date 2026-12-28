"""Run one isolated OpenCode turn through a bounded, tool-free DGX relay."""
from contextlib import contextmanager
from collections import Counter
from decimal import Decimal, ROUND_CEILING
import fcntl
import http.client
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import stat
import subprocess
import tempfile
import threading
import sys
from urllib import error, request

CONSOLE = "https://opencode.ai/inference/openai/v1/responses"
GLM = "http://127.0.0.1:8020/v1/chat/completions"
MAX_OUTPUT = 4096
GLM_MAX_OUTPUT = 6144
GLM_EDIT_OUTPUT = 12288
GLM_HTTP_TIMEOUT = 360
GLM_OPENCODE_TIMEOUT = 395
CONSOLE_OPENCODE_TIMEOUT = 300
MAX_RESPONSE = 1_000_000
ASTRA = "gpt-6.3-astra"
CONSOLE_RATES = {"gpt-6.2-sol": (2, 10), ASTRA: (8, 40)}


class RevisionOutputError(ValueError):
    """A completed or token-capped local request that warrants one correction."""


class RevisionTruncated(RevisionOutputError):
    """The model reported finish_reason=length."""


class RevisionUnavailable(ValueError):
    """Transport/provider failure. Never immediately resend the same request."""


class RevisionConnectionRefused(RevisionUnavailable):
    """The local connection was refused before a model request could be sent."""


@contextmanager
def budget_entries(ledger):
    with open(ledger, "a+", encoding="ascii", opener=lambda path, flags: os.open(path, flags | os.O_NOFOLLOW, 0o600)) as stream:
        state = os.fstat(stream.fileno())
        if state.st_mode & 0o077 or state.st_uid != os.getuid() or not stat.S_ISREG(state.st_mode):
            raise ValueError("Review budget ledger must be owner-only")
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        reservations, settled = Counter(), {}
        for line in stream:
            row = json.loads(line)
            if type(row) is int and row > 0:
                reservations[row] += 1
            elif (isinstance(row, dict) and set(row) == {"id", "reserved", "verified_max"}
                  and isinstance(row["id"], str) and row["id"] not in settled
                  and type(row["reserved"]) is int and type(row["verified_max"]) is int
                  and 0 <= row["verified_max"] <= row["reserved"]):
                settled[row["id"]] = row
            else:
                raise ValueError("Invalid review budget ledger")
        remaining = reservations - Counter(row["reserved"] for row in settled.values())
        for amount, count in Counter(row["reserved"] for row in settled.values()).items():
            if count > reservations[amount]:
                raise ValueError("Review ledger reconciles more requests than reserved")
        used = sum(amount * count for amount, count in remaining.items()) + sum(row["verified_max"] for row in settled.values())
        yield stream, used, remaining, settled


def sync_ledger(stream):
    stream.flush()
    os.fsync(stream.fileno())


def reserve(ledger, amount, cap):
    # Reserve before sending. A timeout still counts and must never resubmit itself.
    with budget_entries(ledger) as (stream, used, _, _settled):
        if amount < 1 or used + amount > cap:
            raise ValueError("Pilot review budget exhausted")
        stream.write(f"{amount}\n")
        sync_ledger(stream)


def settle_reservations(ledger, rows):
    """Account only for verified request-token pairs. Keep all unknown charges reserved."""
    with budget_entries(ledger) as (stream, used, remaining, settled):
        pending = []
        for key, reserved, verified_max in rows:
            row = {"id": key, "reserved": reserved, "verified_max": verified_max}
            if key in settled:
                if row != settled[key]:
                    raise ValueError("Review settlement does not match prior evidence")
                continue
            if type(reserved) is not int or type(verified_max) is not int or not 0 <= verified_max <= reserved or remaining[reserved] <= 0:
                raise ValueError("Cannot reconcile an unverified review reservation")
            remaining[reserved] -= 1
            settled[key] = row
            pending.append(row)
        for row in pending:
            stream.write(json.dumps(row, ensure_ascii=True) + "\n")
        sync_ledger(stream)
        return used - sum(row["reserved"] - row["verified_max"] for row in pending)


def reserve_amount(prompt, image_count, input_price, output_price, *, max_output=MAX_OUTPUT):
    if type(max_output) is not int or not 1 <= max_output <= MAX_OUTPUT:
        raise ValueError("Invalid Console output limit")
    # UTF-8 byte count bounds text tokens. Images are resized to at most
    # 1280x1280 and budgeted at 4096 tokens each, comfortably above current
    # supported OpenAI vision tiling/patch charges. Prices are USD/M tokens.
    units = (Decimal(len(prompt.encode()) + 256 + 4096 * image_count) * input_price
             + Decimal(max_output) * output_price)
    return int(units.to_integral_value(rounding=ROUND_CEILING))


class ConsoleCredentialError(ValueError):
    """The shared reviewer credential is unavailable."""


def console_key(path=None):
    try:
        return _console_key(path)
    except (OSError, AttributeError, UnicodeError, json.JSONDecodeError) as exc:
        raise ConsoleCredentialError("Cannot read OpenCode Console credential") from exc


def _console_key(path=None):
    """Use only DGX's already-authorized Console profile. Never reuse Go or export the key."""
    path = path or Path.home()/".local/share/opencode/auth.json"
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077 or info.st_size > 262144:
            raise ConsoleCredentialError("OpenCode credentials must be an owner-only regular file")
        profile = json.load(stream).get("opencode", {})
    key = profile.get("key")
    if profile.get("type") != "api" or not isinstance(key, str) or not key.strip() or any(c.isspace() for c in key):
        raise ConsoleCredentialError("No OpenCode Console API credential is configured on DGX")
    return key


def console_socket(address, timeout, source_address=None):
    # Only TCP connection attempts can fall through to the next DNS address.
    # No TLS bytes, authorization headers or request body have been sent yet.
    conn = socket.create_connection(address, min(timeout, 4), source_address)
    try:
        conn.settimeout(timeout)
        return conn
    except OSError:
        conn.close()
        raise


class ConsoleHTTPSConnection(http.client.HTTPSConnection):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._create_connection = console_socket


class ConsoleHTTPSHandler(request.HTTPSHandler):
    def https_open(self, req):
        return self.do_open(ConsoleHTTPSConnection, req, context=self._context)


def upstream(url, body, key, *, timeout=110):
    msg = request.Request(url, data=json.dumps(body).encode(),
                          headers={"Content-Type": "application/json", "Accept": "application/json",
                                   "User-Agent": "PhenoPaper-Colab-Review/1.0", "Authorization": f"Bearer {key}"})
    class NoRedirect(request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None
    handlers = [request.ProxyHandler({}), NoRedirect()]
    if url == CONSOLE:
        handlers.append(ConsoleHTTPSHandler())
    opener = request.build_opener(*handlers)
    try:
        with opener.open(msg, timeout=timeout) as response:
            raw = response.read(MAX_RESPONSE + 1)
    except error.HTTPError as exc:
        exc.close()
        raise ValueError(f"Model gateway HTTP {exc.code}") from None
    if len(raw) > MAX_RESPONSE:
        raise ValueError("Oversized model response")
    return json.loads(raw)


def complete_console(model, prompt, images, key, *, budget, max_output=MAX_OUTPUT, reserve_call=None, settle_call=None):
    ledger, input_price, output_price = budget
    if model == ASTRA and (input_price, output_price) != CONSOLE_RATES[ASTRA]:
        raise ValueError("Incorrect Astra reserve rates")
    # json_object requires an explicit JSON instruction, even on image-free requests.
    if not re.search(r"\bjson\b",prompt,re.I):
        raise ValueError("Missing JSON instruction before Console reservation")
    amount = reserve_amount(prompt, len(images), input_price, output_price, max_output=max_output)
    ticket = None
    if reserve_call is None:
        reserve(ledger, amount, 5_000_000)
    else:
        ticket = reserve_call(amount)
    body = {"model": model, "input": [{"role": "user", "content": [
        {"type": "input_text", "text": prompt},
        *({"type": "input_image", "image_url": image, "detail": "high"} for image in images),
    ]}], "stream": False, "store": False, "max_output_tokens": max_output,
        "reasoning": {"effort": "low" if model == ASTRA else "medium"}, "text": {"format": {"type": "json_object"}}}
    result = upstream(CONSOLE, body, key)
    served = result.get("model")
    if not isinstance(served, str) or (served != model and not served.startswith(model + "-")):
        raise ValueError("Unexpected Console response model")
    usage = result.get("usage") or {}
    if all(type(usage.get(field)) is int and usage[field] >= 0 for field in ("input_tokens", "output_tokens")):
        print(f"Console usage: model={served} input_tokens={usage['input_tokens']} output_tokens={usage['output_tokens']}", file=sys.stderr)
    if result.get("status") != "completed" or not isinstance(result.get("output"), list):
        raise ValueError("Incomplete Console response")
    text = "".join(part["text"] for item in result["output"] if item.get("type") == "message"
                   for part in item.get("content", []) if part.get("type") == "output_text" and isinstance(part.get("text"), str))
    if not text:
        raise ValueError("Console returned no usable review text")
    if settle_call and type(ticket) is int and all(type(usage.get(f)) is int and usage[f]>=0 for f in ("input_tokens","output_tokens")):
        actual = int((Decimal(usage["input_tokens"])*input_price+Decimal(usage["output_tokens"])*output_price
                      ).to_integral_value(rounding=ROUND_CEILING))
        if 0 < actual <= amount:
            settle_call(ticket,amount,actual,served,usage["input_tokens"],usage["output_tokens"])
    return text


def complete_glm(model, prompt, effort="low"):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False,
            "max_tokens": GLM_MAX_OUTPUT if effort == "low" else GLM_EDIT_OUTPUT, "reasoning_effort": effort, "response_format": {"type": "json_object"}}
    try:
        result = upstream(GLM, body, "local", timeout=GLM_HTTP_TIMEOUT if effort == "low" else 720)
    except (OSError, ValueError) as exc:
        reason = exc.reason if isinstance(exc, error.URLError) else exc
        if isinstance(reason, ConnectionRefusedError):
            raise RevisionConnectionRefused("GLM connection refused before submission") from None
        category = "request timed out" if isinstance(exc, TimeoutError) or (
            isinstance(exc, error.URLError) and isinstance(exc.reason, TimeoutError)) else "gateway unavailable"
        if type(exc) is ValueError and re.fullmatch(r"Model gateway HTTP [1-5]\d\d", str(exc)):
            category = str(exc)
        raise RevisionUnavailable("GLM " + category) from None
    try:
        choice = result["choices"][0]
        reason = choice["finish_reason"]
        content = choice["message"].get("content")
    except (AttributeError, KeyError, IndexError, TypeError):
        raise RevisionUnavailable("GLM gateway returned an invalid completion envelope") from None
    usage = result.get("usage")
    tokens = usage.get("completion_tokens") if isinstance(usage, dict) else None
    finish = reason if reason in ("stop", "length", "content_filter", "tool_calls") else "unsupported"
    print(f"GLM completion: finish={finish} completion_tokens={tokens if type(tokens) is int else 'unknown'}",
          file=sys.stderr, flush=True)
    if reason == "length":
        raise RevisionTruncated("GLM reached the output token limit")
    if reason != "stop":
        raise RevisionOutputError("GLM returned no usable patch (" + finish + ")")
    if not isinstance(content, str) or not content.strip():
        raise RevisionOutputError("GLM returned an empty patch response")
    return content


@contextmanager
def relay(model, generate):
    """The child receives no credentials or source files. Only the parent sends vetted inputs."""
    outcome = {"used": False, "answer": None, "error": None, "revision_error": None}
    token = secrets.token_urlsafe(24)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            size = int(self.headers.get("Content-Length", "0"))
            if (self.headers.get("Authorization") != "Bearer " + token
                    or self.path != "/v1/chat/completions" or outcome["used"] or not 0 < size <= 128_000):
                self.send_error(403)
                return
            self.rfile.read(size)
            outcome["used"] = True
            try:
                answer = generate()
            except Exception as error:
                outcome["error"] = str(error) if isinstance(error, ValueError) else type(error).__name__
                if isinstance(error, (RevisionOutputError, RevisionUnavailable)):
                    outcome["revision_error"] = error
                # The upstream outcome is already recorded. Do not let the
                # OpenCode SDK retry a paid request or wait on its retry loop.
                self.send_error(400)
                return
            outcome["answer"] = answer
            chunk = {"id": "colab-review", "object": "chat.completion.chunk", "created": 0, "model": model}
            def event(delta, reason=None):
                return "data: " + json.dumps({**chunk, "choices": [{"index": 0, "delta": delta, "finish_reason": reason}]}) + "\n\n"
            raw = (event({"role": "assistant", "content": answer}) + event({}, "stop") + "data: [DONE]\n\n").encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            try:
                self.wfile.write(raw)
            except (BrokenPipeError, ConnectionResetError):
                # The relay has the authenticated provider response even if
                # its local CLI consumer disconnected first.
                pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/v1", token, outcome
    finally:
        server.shutdown()
        server.server_close()
        worker.join()


def revision_json(delivered):
    # Permit a single complete fenced response (with optional explanatory prose
    # outside it). Never pick an arbitrary object from a truncated/mixed reply.
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise RevisionOutputError("GLM patch JSON contains a duplicate field")
            result[key] = value
        return result

    try:
        blocks = list(re.finditer(r"(?ims)^[ \t]*```(?:json)?[ \t]*\r?\n(.*?)\r?\n[ \t]*```[ \t]*$", delivered))
        if blocks and not delivered.lstrip().startswith("{"):
            if len(blocks) != 1 or any(re.search(r"```|[{}]", outside)
                                      for outside in (delivered[:blocks[0].start()], delivered[blocks[0].end():])):
                raise RevisionOutputError("GLM returned ambiguous patch JSON")
            delivered = blocks[0][1]
        value = json.loads(delivered, object_pairs_hook=unique)
    except (json.JSONDecodeError, RecursionError, UnicodeError):
        raise RevisionOutputError("GLM did not return one complete JSON patch") from None
    if not isinstance(value, dict):
        raise RevisionOutputError("GLM patch must be one JSON object")
    return value


def review_json(delivered):
    delivered = delivered.strip()
    if delivered.startswith("```json\n") and delivered.endswith("\n```"):
        delivered = delivered[8:-4].strip()
    value = json.loads(delivered)
    if not isinstance(value, dict):
        raise ValueError("Model result must be a JSON object")
    return value


def opencode(opencode_path, model, generate, *, timeout=CONSOLE_OPENCODE_TIMEOUT, output_limit=MAX_OUTPUT, revision=False):
    local_timeout = None
    with tempfile.TemporaryDirectory(prefix="phenopaper-review-") as name, relay(model, generate) as (url, token, outcome):
        root = Path(name)
        config = {
            "permission": {"*": "deny"}, "plugin": [], "mcp": {}, "instructions": [],
            "enabled_providers": ["review-local"], "autoupdate": False,
            "share": "disabled", "provider": {"review-local": {
                "npm": "@ai-sdk/openai-compatible", "name": "Review relay",
                "options": {"baseURL": url, "apiKey": token},
                "models": {model: {"name": model, "limit": {"context": 131072, "output": output_limit}}},
            }},
        }
        cfg = root / "opencode.json"
        cfg.write_text(json.dumps(config), encoding="utf-8")
        env = {"PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
               "XDG_CONFIG_HOME": name, "XDG_CACHE_HOME": str(root / "cache"),
               "XDG_DATA_HOME": str(root / "data"), "XDG_STATE_HOME": str(root / "state"),
               "OPENCODE_CONFIG": str(cfg), "OPENCODE_DISABLE_AUTOUPDATE": "true",
               "OPENCODE_DISABLE_DEFAULT_PLUGINS": "true", "OPENCODE_DISABLE_MODELS_FETCH": "true",
               "OPENCODE_DISABLE_CLAUDE_CODE": "true", "OPENCODE_DISABLE_EXTERNAL_SKILLS": "true"}
        try:
            result = subprocess.run([str(opencode_path), "run", "--pure", "--format", "json",
                                     "--title", "PhenoPaper independent notebook quality",
                                     "--model", f"review-local/{model}", "Request the prepared review result."],
                                    cwd=name, env=env, capture_output=True, timeout=timeout, check=False)
        except subprocess.TimeoutExpired as exc:
            if revision:
                if isinstance(outcome.get("revision_error"), RevisionConnectionRefused):
                    raise outcome["revision_error"]
                raise RevisionUnavailable("GLM OpenCode relay could not complete") from None
            local_timeout = exc
        except OSError:
            if revision:
                raise RevisionUnavailable("GLM OpenCode relay could not complete") from None
            raise
        else:
            try:
                events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith(b"{")]
            except (ValueError, UnicodeError):
                events = []
            delivered = "".join(e.get("part", {}).get("text", "") for e in events if e.get("type") == "text")
            if result.returncode or outcome["error"] or not delivered or delivered.strip() != (outcome["answer"] or "").strip():
                if revision:
                    if outcome["revision_error"] is not None:
                        raise outcome["revision_error"]
                    raise RevisionUnavailable("GLM OpenCode relay could not deliver a verified response")
                raise ValueError("OpenCode review did not complete: " + (outcome["error"] or "check isolated provider setup"))
            payload = revision_json(delivered.strip()) if revision else review_json(delivered)
            print(f"OpenCode delivered verified output: model={model}", file=sys.stderr, flush=True)
            return payload

    # Exiting the relay joins its request handler. Recover only a complete
    # answer already returned by the one authenticated provider request.
    # Do not parse partial CLI stdout, resend, or infer an unknown outcome.
    if outcome["used"] and outcome["answer"] and not outcome["error"]:
        value = review_json(outcome["answer"])
        print("Recovered the completed Console review after the local relay timed out.", file=sys.stderr, flush=True)
        return value
    raise local_timeout

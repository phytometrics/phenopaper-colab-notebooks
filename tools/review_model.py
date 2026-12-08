"""Run one isolated OpenCode turn through a bounded, tool-free DGX relay."""
from contextlib import contextmanager
from decimal import Decimal, ROUND_CEILING
import fcntl
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import secrets
import subprocess
import tempfile
import threading
from urllib import request

OPENAI = "https://api.openai.com/v1/chat/completions"
GLM = "http://127.0.0.1:8020/v1/chat/completions"
MAX_OUTPUT = 4096
MAX_RESPONSE = 1_000_000


def reserve(ledger, amount, cap):
    # Reserve before sending. A timeout still counts and must never resubmit itself.
    with open(ledger, "a+", encoding="ascii", opener=lambda path, flags: os.open(path, flags | os.O_NOFOLLOW, 0o600)) as stream:
        if os.fstat(stream.fileno()).st_mode & 0o077:
            raise ValueError("Review budget ledger must be owner-only")
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        used = sum(int(line) for line in stream)
        if amount < 1 or used + amount > cap:
            raise ValueError("Pilot review budget exhausted")
        stream.write(f"{amount}\n")
        stream.flush()
        os.fsync(stream.fileno())


def reserve_amount(prompt, image_count, input_price, output_price):
    # UTF-8 byte count bounds text tokens. Images are resized to at most
    # 512x512 and budgeted at 4096 tokens each, comfortably above current
    # supported OpenAI vision tiling/patch charges. Prices are USD/M tokens.
    units = (Decimal(len(prompt.encode()) + 256 + 4096 * image_count) * input_price
             + Decimal(MAX_OUTPUT) * output_price)
    return int(units.to_integral_value(rounding=ROUND_CEILING))


def complete(model, prompt, images, key, *, glm=False, budget=None):
    body = {"model": model, "messages": [{"role": "user", "content": [
        {"type": "text", "text": prompt},
        *({"type": "image_url", "image_url": {"url": image}} for image in images),
    ]}], "stream": False}
    body["max_tokens" if glm else "max_completion_tokens"] = MAX_OUTPUT
    if not glm:
        ledger, input_price, output_price = budget
        reserve(ledger, reserve_amount(prompt, len(images), input_price, output_price), 5_000_000)
    msg = request.Request(GLM if glm else OPENAI, data=json.dumps(body).encode(),
                          headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    class NoRedirect(request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None
    opener = request.build_opener(request.ProxyHandler({}), NoRedirect())
    with opener.open(msg, timeout=110) as response:
        raw = response.read(MAX_RESPONSE + 1)
    if len(raw) > MAX_RESPONSE:
        raise ValueError("Oversized model response")
    result = json.loads(raw)
    served = result.get("model")
    if not glm and (not isinstance(served, str) or (served != model and not served.startswith(model + "-"))):
        raise ValueError("Unexpected OpenAI response model")
    choice = result["choices"][0]
    if choice["finish_reason"] != "stop" or not isinstance(choice["message"].get("content"), str):
        raise ValueError("Incomplete or unsupported model response")
    return choice["message"]["content"]


@contextmanager
def relay(model, generate):
    """The child receives no credentials or source files. Only the parent sends vetted inputs."""
    outcome = {"used": False, "answer": None, "error": None}
    token = secrets.token_urlsafe(24)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            size = int(self.headers.get("Content-Length", "0"))
            if (self.headers.get("Authorization") != "Bearer " + token
                    or self.path != "/v1/chat/completions" or outcome["used"] or not 0 < size <= 128_000):
                self.send_error(409)
                return
            self.rfile.read(size)
            outcome["used"] = True
            try:
                answer = generate()
            except Exception as error:
                outcome["error"] = str(error) if isinstance(error, ValueError) else type(error).__name__
                self.send_error(502)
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
            self.wfile.write(raw)

    server = HTTPServer(("127.0.0.1", 0), Handler)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/v1", token, outcome
    finally:
        server.shutdown()
        server.server_close()
        worker.join()


def opencode(opencode_path, model, generate):
    with tempfile.TemporaryDirectory(prefix="phenopaper-review-") as name, relay(model, generate) as (url, token, outcome):
        root = Path(name)
        config = {
            "permission": {"*": "deny"}, "plugin": [], "mcp": {}, "instructions": [],
            "enabled_providers": ["review-local"], "autoupdate": False,
            "share": "disabled", "provider": {"review-local": {
                "npm": "@ai-sdk/openai-compatible", "name": "Review relay",
                "options": {"baseURL": url, "apiKey": token},
                "models": {model: {"name": model, "limit": {"context": 131072, "output": MAX_OUTPUT}}},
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
        result = subprocess.run([str(opencode_path), "run", "--pure", "--format", "json",
                                 "--title", "PhenoPaper independent notebook quality",
                                 "--model", f"review-local/{model}", "Request the prepared review result."],
                                cwd=name, env=env, capture_output=True, timeout=145, check=False)
        try:
            events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith(b"{")]
        except (ValueError, UnicodeError):
            events = []
        delivered = "".join(e.get("part", {}).get("text", "") for e in events if e.get("type") == "text")
        if result.returncode or outcome["error"] or not delivered or delivered.strip() != (outcome["answer"] or "").strip():
            raise ValueError("OpenCode review did not complete: " + (outcome["error"] or "check isolated provider setup"))
        value = json.loads(delivered)
        if not isinstance(value, dict):
            raise ValueError("Model result must be a JSON object")
        return value

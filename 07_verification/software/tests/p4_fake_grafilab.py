"""PASS_D70_P4: fake OpenAI-compatible server shaped like the Grafilab facts in DECISIONS D87/D88.

    python p4_fake_grafilab.py <port>

GET  /v1/models                → model list (incl. gemini/gemini-3.6-flash and an embedding model)
POST /v1/chat/completions      → next scripted reply (default "ok")
POST /_ctl  {"queue":[...], "default": "..."}   script the next replies
GET  /_log                     → every request seen (method, path, headers, body), then clears it

Reply modes: "ok:<text>", "http:<code>" (Grafilab-style error JSON), "http:500:noretry" (x-should-retry: false),
"empty" (content ""), "null" (content null), "reasoning" (reasoning_content only, finish_reason length),
"stall:<s>" (sleep, then ok), "redirect:<url>" (302 to another URL).
Every response carries X-Request-Id req-<n>.
"""
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOG, LOCK = [], threading.Lock()
SCRIPT = {"queue": [], "default": "ok:Block DEMO-A1: irrigate. Reason: soil moisture 24.0% < 30% threshold."}
N = [0]
ERR = {401: ("invalid_api_key", "Invalid API key"), 403: ("billing_currency_unset", "Billing currency not set"),
       404: ("model_not_found", "Model not found"), 429: ("insufficient_quota", "Insufficient balance"),
       500: ("server_error", "Gateway error")}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj, extra=None):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        with LOCK:
            N[0] += 1
            rid = f"req-{N[0]}"
        self.send_header("X-Request-Id", rid)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(b)

    def _record(self, body):
        with LOCK:
            LOG.append({"method": self.command, "path": self.path, "headers": dict(self.headers.items()),
                        "body": body, "t": time.time()})

    def do_GET(self):
        if self.path == "/_log":
            with LOCK:
                out = list(LOG)
                LOG.clear()
            return self._send(200, out)
        self._record(None)
        if self.path == "/v1/models":
            return self._send(200, {"object": "list", "data": [
                {"id": "gemini/gemini-3.6-flash", "object": "model"}, {"id": "grafilab/qwen3.6-flash", "object": "model"},
                {"id": "openai/text-embedding-3-small", "object": "model", "type": "embedding"}]})
        self._send(404, {"error": {"code": "not_found"}})

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path == "/_ctl":
            c = json.loads(raw)
            with LOCK:
                SCRIPT["queue"] = list(c.get("queue", []))
                if "default" in c:
                    SCRIPT["default"] = c["default"]
            return self._send(200, {"ok": True})
        try:
            body = json.loads(raw)
        except ValueError:
            body = raw.decode(errors="replace")
        self._record(body)
        if self.path != "/v1/chat/completions":
            return self._send(404, {"error": {"code": "not_found"}})
        with LOCK:
            mode = SCRIPT["queue"].pop(0) if SCRIPT["queue"] else SCRIPT["default"]
        if mode.startswith("stall:"):
            time.sleep(float(mode.split(":")[1]))
            mode = SCRIPT["default"]
        if mode.startswith("redirect:"):
            self.send_response(302)
            self.send_header("Location", mode.split(":", 1)[1])
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if mode.startswith("http:"):
            parts = mode.split(":")
            code = int(parts[1])
            ec, msg = ERR.get(code, ("http_error", "error"))
            extra = {"x-should-retry": "false"} if "noretry" in parts else None
            return self._send(code, {"error": {"code": ec, "message": msg, "type": ec}}, extra)
        msg = {"role": "assistant"}
        fin = "stop"
        if mode == "empty":
            msg["content"] = ""
        elif mode == "null":
            msg["content"] = None
        elif mode == "reasoning":
            msg["content"] = None
            msg["reasoning_content"] = "Thinking about the irrigation facts..."
            fin = "length"
        else:
            msg["content"] = mode.split(":", 1)[1]
        self._send(200, {"id": "chatcmpl-x", "object": "chat.completion", "model": body.get("model"),
                         "choices": [{"index": 0, "message": msg, "finish_reason": fin}],
                         "usage": {"prompt_tokens": 50, "completion_tokens": 20, "total_tokens": 70}})


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()

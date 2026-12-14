"""PASS_D70_P8: transport + grafilab_check.py with D98-tokenised fake replies (local fake only, fake key).

    python p8_transport.py <03_software/src> <free port>

Updates p7_transport_tok.py to the D98 tokens ("Reason:" is inside ⟦F3⟧ now) and adds the P7-m-2 recheck: a non-JSON
or non-object 200 at step 1, step 2 and step 3 (one line, no traceback, no key; steps 1-2 exit 1, step 3 exit 0).
Never touches a non-localhost host.
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from http.server import ThreadingHTTPServer

src, port = sys.argv[1], int(sys.argv[2])
here = os.path.dirname(os.path.abspath(__file__))
FAKE = f"http://127.0.0.1:{port}"
KEY = "sk-grafilab-P8FAKEKEY-0123456789abcdef"
spec = importlib.util.spec_from_file_location("fake", os.path.join(here, "p4_fake_grafilab.py"))
fake = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fake)
MODELS_RAW = {"body": None}           # when set, GET /v1/models answers 200 with this raw body


class H(fake.H):
    def _raw(self, b, ctype="text/html"):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path == "/v1/models" and MODELS_RAW["body"] is not None:
            self._record(None)
            return self._raw(MODELS_RAW["body"].encode())
        return super().do_GET()

    def do_POST(self):
        if self.path == "/v1/chat/completions":
            with fake.LOCK:
                mode = fake.SCRIPT["queue"][0] if fake.SCRIPT["queue"] else ""
            if mode.startswith(("raw:", "list:", "json:")):
                raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                with fake.LOCK:
                    fake.SCRIPT["queue"].pop(0)
                self._record(json.loads(raw))
                if mode.startswith("raw:"):
                    return self._raw(mode[4:].encode())
                if mode.startswith("json:"):
                    return self._raw(mode[5:].encode(), "application/json")
                return self._send(200, {"choices": [{"message": {"content": [{"type": "text", "text": mode[5:]}]},
                                                     "finish_reason": "stop"}]})
        return super().do_POST()


srv = ThreadingHTTPServer(("127.0.0.1", port), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
os.environ["SAWIT_RUNTIME_DIR"] = tempfile.mkdtemp(prefix="p8llm_")
for k in list(os.environ):
    if k.startswith("SAWIT_LLM_"):
        del os.environ[k]
os.environ.update(SAWIT_LLM_API_KEY=KEY, SAWIT_LLM_BASE_URL=FAKE + "/v1")
sys.path.insert(0, src)
from app import nlp  # noqa: E402

rows = []


def chk(name, cond, ev):
    rows.append((name, "PASS" if cond else "**FAIL**", ev))


def ctl(queue, default=None):
    body = {"queue": queue}
    if default is not None:
        body["default"] = default
    urllib.request.urlopen(urllib.request.Request(f"{FAKE}/_ctl", data=json.dumps(body).encode(), method="POST",
                                                  headers={"Content-Type": "application/json"})).read()


def fake_log():
    return json.loads(urllib.request.urlopen(f"{FAKE}/_log").read())


R = "Soil moisture 24.0% < 30% threshold (water deficit lowers yield [CARR2011])"
SOIL = {"kind": "soil_recommendation", "block": "DEMO-A1", "action": "irrigate", "rules": ["MOIST_LOW"],
        "reasons": [R], "counterfactual": "Would be OK if moisture ≥ 30%",
        "confidence": 0.92, "simulated": False, "readings": {"soil_moisture_pct": 24.0}, "model_agrees": None}
_n = [0]


def facts():
    _n[0] += 1
    return {**SOIL, "confidence": round(0.5 + _n[0] / 1000, 3)}


def reset():
    nlp._state.update(credits_until=0.0, last_error=None, last_request_id=None)
    nlp._recent.clear()
    MODELS_RAW["body"] = None
    fake_log()


TOK = "ok:For block ⟦F1⟧: please ⟦F2⟧.\n⟦F3⟧.\n⟦F4⟧."
WANT = f"For block DEMO-A1: irrigate. Reason: {R}. Would be OK if moisture ≥ 30%."

reset()
ctl(["http:429"], TOK)
nlp.summarise(facts())
nlp._state["credits_until"] = time.monotonic() - 1
fake_log()
r = nlp.summarise(facts())
chk("after 429 back-off: calls again, D98 reply accepted + normalised", r["status"] == "ok" and len(fake_log()) == 1
    and r["text"] == WANT and r["source"].startswith("llm:"), f"{r['status']}, {r['source']}, {r['text'][:70]!r}")
reset()
ctl(["http:500"], TOK)
r = nlp.summarise(facts())
n = len(fake_log())
chk("500 then 200: retried once", r["status"] == "ok" and n == 2 and r["text"] == WANT, f"{n} calls, {r['status']}")
reset()
ctl([], TOK)
r = nlp.summarise(facts())
lg = fake_log()
body = json.dumps(lg[0]["body"], ensure_ascii=False) if lg else ""
chk("request body: tokens + hints, no values", "⟦F1⟧" in body and all(v not in body for v in
    ("DEMO-A1", "24.0", "irrigate", "CARR2011", "Would be OK")), f"{len(body)} chars")
chk("key only in the Authorization header", KEY not in body and lg and
    lg[0]["headers"].get("Authorization") == f"Bearer {KEY}", "ok")
reset()
ctl([], "ok:For block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧ then.")
r = nlp.summarise(facts())
chk("tokenised reply with a time word → template", r["source"] == "template" and "⟦" not in r["text"], r["status"])
reset()
ctl([], "ok:For block ⟦F1⟧: ⟦F2⟧. ⟦F4⟧. ⟦F3⟧.")
r = nlp.summarise(facts())
chk("reordered reply → template", r["source"] == "template", r["status"])
reset()
ctl(["list:Block ⟦F1⟧: ⟦F2⟧. ⟦F3⟧. ⟦F4⟧."])
r = nlp.summarise(facts())
chk("content as a list of parts → template", r["source"] == "template", r["status"])
reset()
ctl(["raw:<html>gateway</html>"])
r = nlp.summarise(facts())
chk("app: non-JSON 200 → template, error recorded, no key in status", r["source"] == "template"
    and KEY not in json.dumps(r) and KEY not in json.dumps(nlp.status()), r["status"])

# ---- grafilab_check.py
tool = os.path.join(src, "tools", "grafilab_check.py")
PY = sys.executable


def run_tool(queue, default="ok:OK", models_raw=None):
    reset()
    MODELS_RAW["body"] = models_raw
    ctl(queue, default)
    env = {k: v for k, v in os.environ.items() if not k.startswith("SAWIT_")}
    env.update(SAWIT_LLM_API_KEY=KEY, SAWIT_LLM_BASE_URL=FAKE + "/v1",
               SAWIT_RUNTIME_DIR=tempfile.mkdtemp(prefix="p8gc_"))
    p = subprocess.run([PY, tool], env=env, capture_output=True, text=True, timeout=90, cwd=src)
    return p.returncode, p.stdout + p.stderr, fake_log()


cases = [
    ("step 3 accepted (D98 reply, normalised)", ["ok:OK", TOK],
     lambda rc, o: rc == 0 and "accepted; shown as" in o and "Reason: Soil moisture" in o),
    ("step 3 plain text rejected, exit 0", ["ok:OK", "ok:Block DEMO-A1: irrigate."],
     lambda rc, o: rc == 0 and "REJECTED" in o),
    ("step 3 reordered tokens rejected, exit 0", ["ok:OK", "ok:Block ⟦F1⟧: ⟦F2⟧. ⟦F4⟧. ⟦F3⟧."],
     lambda rc, o: rc == 0 and "out of template order" in o),
    ("step 3 HTTP 429, exit 0", ["ok:OK", "http:429"], lambda rc, o: rc == 0 and "HTTP 429" in o),
    ("step 3 HTTP 500 no-retry, exit 0", ["ok:OK", "http:500:noretry"], lambda rc, o: rc == 0 and "HTTP 500" in o),
    ("step 3 empty content, exit 0", ["ok:OK", "empty"], lambda rc, o: rc == 0 and "REJECTED (empty)" in o),
    ("step 3 content list, exit 0", ["ok:OK", "list:x"], lambda rc, o: rc == 0 and "REJECTED" in o),
    ("step 3 non-JSON 200 (P7-m-2), exit 0, no traceback", ["ok:OK", "raw:<html>gateway</html>"],
     lambda rc, o: rc == 0 and "Traceback" not in o and "unexpected reply" in o),
    ("step 3 JSON list 200, exit 0", ["ok:OK", "json:[1,2]"], lambda rc, o: rc == 0 and "Traceback" not in o),
    ("step 3 JSON choices=null, exit 0", ["ok:OK", 'json:{"choices": null}'],
     lambda rc, o: rc == 0 and "Traceback" not in o),
    ("step 2 non-JSON 200 → exit 1, one line", ["raw:<html>portal</html>"],
     lambda rc, o: rc == 1 and "Traceback" not in o and "unexpected reply" in o and "app prompt" not in o),
    ("step 2 JSON list 200 → exit 1", ["json:[]"], lambda rc, o: rc == 1 and "Traceback" not in o),
    ("step 2 truncated JSON 200 → exit 1", ['json:{"choices": ['], lambda rc, o: rc == 1 and "Traceback" not in o),
    ("step 1 non-JSON 200 (captive portal) → exit 1", [], lambda rc, o: rc == 1 and "Traceback" not in o
     and "unexpected reply" in o),
    ("step 2 HTTP 401 → exit 1, step 3 not run", ["http:401"], lambda rc, o: rc == 1 and "app prompt" not in o),
]
for name, q, ok in cases:
    rc, o, lg = run_tool(q, models_raw="<html>Login to Wi-Fi</html>" if name.startswith("step 1") else None)
    posts = [x for x in lg if x["method"] == "POST"]
    s3 = json.dumps(posts[1]["body"], ensure_ascii=False) if len(posts) > 1 else ""
    leak = KEY in o or KEY[-12:] in o or "P8FAKEKEY" in o
    vals = any(v in s3 for v in ("DEMO-A1", "24.0", "CARR2011"))
    last = [ln for ln in o.strip().splitlines() if ln.strip()][-1][:140] if o.strip() else ""
    chk(f"grafilab_check: {name}", ok(rc, o) and not leak and not vals,
        f"exit {rc}, key in output {leak}, values in step-3 body {vals}, last line {last!r}")

srv.shutdown()
print("| check | result | evidence |\n|---|---|---|")
for r_ in rows:
    print(f"| {r_[0]} | {r_[1]} | {str(r_[2]).replace('|', '/')} |")
print(f"\n{sum(1 for r_ in rows if r_[1] == 'PASS')}/{len(rows)} pass")

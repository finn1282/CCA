"""PASS_D70_P5: recheck of P4-m-1 (transport) and P4-m-2/m-3 (empty env, /meta label) against the D94 fixes.

    python p5_transport.py <03_software/src> <free port>

Runs a fake Grafilab (p4_fake_grafilab.py handler + 307/308 and a no-code 403) in a thread on 127.0.0.1, calls
nlp.summarise() in-process with a fake key, runs tools/grafilab_check.py against the same fake as a subprocess, and
checks config/`/meta` in fresh subprocesses. Never touches the real API or any non-localhost host.
"""
import importlib.util
import io
import json
import logging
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
KEY = "sk-grafilab-P5FAKEKEY-0123456789abcdef"
PY = sys.executable

spec = importlib.util.spec_from_file_location("fake", os.path.join(here, "p4_fake_grafilab.py"))
fake = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fake)


class H(fake.H):
    def do_POST(self):
        if self.path == "/v1/chat/completions":
            with fake.LOCK:
                mode = fake.SCRIPT["queue"][0] if fake.SCRIPT["queue"] else ""
            if mode.startswith(("r307:", "r308:", "403plain")):
                raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                with fake.LOCK:
                    fake.SCRIPT["queue"].pop(0)
                self._record(json.loads(raw))
                if mode == "403plain":                       # WAF / CDN HTML page, no Grafilab error code
                    b = b"<html>Access denied</html>"
                    self.send_response(403)
                    self.send_header("Content-Type", "text/html")
                    self.send_header("Content-Length", str(len(b)))
                    self.end_headers()
                    self.wfile.write(b)
                    return
                self.send_response(int(mode[1:4]))
                self.send_header("Location", mode.split(":", 1)[1])
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
        return super().do_POST()

    def do_GET(self):
        with fake.LOCK:
            mode = fake.SCRIPT["queue"][0] if fake.SCRIPT["queue"] else ""
        if self.path == "/v1/models" and mode.startswith("r302:"):
            with fake.LOCK:
                fake.SCRIPT["queue"].pop(0)
            self._record(None)
            self.send_response(302)
            self.send_header("Location", mode.split(":", 1)[1])
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        return super().do_GET()


srv = ThreadingHTTPServer(("127.0.0.1", port), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()

os.environ["SAWIT_RUNTIME_DIR"] = tempfile.mkdtemp(prefix="p5llm_")
for k in list(os.environ):
    if k.startswith("SAWIT_LLM_"):
        del os.environ[k]
sys.path.insert(0, src)
from app import nlp, config  # noqa: E402

logbuf = io.StringIO()
logging.getLogger().addHandler(logging.StreamHandler(logbuf))
logging.getLogger().setLevel(logging.DEBUG)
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
    return [x for x in json.loads(urllib.request.urlopen(f"{FAKE}/_log").read())]


SOIL = {"kind": "soil_recommendation", "block": "DEMO-A1", "action": "irrigate", "rules": ["MOIST_LOW"],
        "reasons": ["Soil moisture 24.0% < 30% threshold"], "counterfactual": "Would be OK if moisture ≥ 30%",
        "confidence": 0.92, "simulated": False, "readings": {"soil_moisture_pct": 24.0}, "model_agrees": None}
_n = [0]


def facts():
    _n[0] += 1
    return {**SOIL, "confidence": round(0.5 + _n[0] / 1000, 3)}


def reset():
    nlp._state.update(credits_until=0.0, last_error=None, last_request_id=None)
    nlp._recent.clear()
    fake_log()


GOOD = "ok:Block DEMO-A1 is dry at 24% moisture, below 30%. Irrigate the block."

# --- empty env = unset for the LLM settings (P4-m-2 on the LLM side)
os.environ["SAWIT_LLM_API_KEY"] = KEY
for v in ("SAWIT_LLM_BASE_URL", "SAWIT_LLM_MODEL", "SAWIT_LLM_TEMPERATURE", "SAWIT_LLM_TOP_P", "SAWIT_LLM_TIMEOUT_S",
          "SAWIT_LLM_MAX_TOKENS"):
    os.environ[v] = "  "
s = nlp.settings()
chk("empty LLM env values = defaults", s["base"] == "https://llm.grafilab.ai/v1" and s["model"] ==
    "gemini/gemini-3.6-flash" and s["temperature"] == 0.2 and s["top_p"] == 0.95, f"base={s['base']} model={s['model']}"
    f" T={s['temperature']} top_p={s['top_p']} timeout={s['timeout']} max_tokens={s['max_tokens']}")
for v in ("SAWIT_LLM_BASE_URL", "SAWIT_LLM_MODEL", "SAWIT_LLM_TEMPERATURE", "SAWIT_LLM_TOP_P", "SAWIT_LLM_TIMEOUT_S",
          "SAWIT_LLM_MAX_TOKENS"):
    del os.environ[v]
os.environ["SAWIT_LLM_API_KEY"] = "   "
chk("blank key = no key (template, no call)", not nlp.enabled(), f"enabled={nlp.enabled()}")
os.environ["SAWIT_LLM_API_KEY"] = KEY

# --- base URL policy: nothing sent unless https (http only for localhost / 127.0.0.1)
for base, ok in (("http://llm.grafilab.ai/v1", False), ("http://localhost@evil.example/v1", False),
                 ("http://127.0.0.1.evil.example/v1", False), ("ftp://llm.grafilab.ai/v1", False),
                 ("https:///v1", False), ("llm.grafilab.ai/v1", False), ("https://llm.grafilab.ai/v1", True),
                 ("http://localhost:9/v1", True), (FAKE + "/v1", True)):
    chk(f"base_url_ok({base})", nlp.base_url_ok(base) == ok, f"{nlp.base_url_ok(base)} (expected {ok})")
os.environ["SAWIT_LLM_BASE_URL"] = "http://llm.grafilab.ai/v1"
t0 = time.monotonic()
r = nlp.summarise(facts())
chk("plain-http remote base: template, nothing sent", r["source"] == "template" and r["status"] ==
    "error:base_url_not_https" and time.monotonic() - t0 < 0.2, f"status {r['status']} in {time.monotonic()-t0:.3f} s")
os.environ["SAWIT_LLM_BASE_URL"] = FAKE + "/v1"

# --- request headers
reset()
ctl([], GOOD)
r = nlp.summarise(facts())
lg = fake_log()
hd = {k.lower(): v for k, v in (lg[0]["headers"] if lg else {}).items()}
chk("User-Agent SawitSense/0.2.6", hd.get("user-agent") == "SawitSense/0.2.6" and config.APP_VERSION == "0.2.6",
    f"UA {hd.get('user-agent')!r}; Authorization Bearer <key>={hd.get('authorization') == f'Bearer {KEY}'}; "
    f"status {r['status']}")

# --- redirects refused, key not forwarded (301/302/303/307/308)
for mode in ("redirect:", "r307:", "r308:"):
    reset()
    target = f"http://localhost:{port}/v1/chat/completions"
    ctl([mode + target], GOOD)
    r = nlp.summarise(facts())
    lg = fake_log()
    fwd = [x for x in lg if x["headers"].get("Host", "").startswith("localhost")]
    code = {"redirect:": 302, "r307:": 307, "r308:": 308}[mode]
    chk(f"{code} redirect refused", len(lg) == 1 and not fwd and r["source"] == "template"
        and "Redirect" in r["status"], f"{len(lg)} request(s), forwarded to new host: {bool(fwd)}, status {r['status']}")

# --- 403 without a Grafilab code
reset()
ctl(["403plain"], GOOD)
r = nlp.summarise(facts())
chk("403 HTML (WAF) → http_403, not billing", r["status"] == "error:http_403", r["status"])

# --- 429 → no retry, 10-min back-off, chip "credits"
reset()
ctl(["http:429"], GOOD)
r = nlp.summarise(facts())
lg = fake_log()
until = nlp._state["credits_until"] - time.monotonic()
st = nlp.status()
chk("429: 1 call, no retry, back-off 600 s, state credits", r["status"] == "credits" and len(lg) == 1
    and 595 < until <= 600 and st["state"] == "credits", f"{len(lg)} call, back-off {until:.0f} s, state {st['state']}")
r = nlp.summarise(facts())
chk("429 back-off: next summary makes no call", r["status"] == "credits" and not fake_log(), r["status"])
js = open(os.path.join(src, "static", "app.js"), encoding="utf-8").read()
chk("dashboard chip text for state credits", 'nl.state === "credits" ? "summaries: TEMPLATE (LLM credits)"' in js,
    "app.js maps state 'credits' → 'summaries: TEMPLATE (LLM credits)'")
nlp._state["credits_until"] = time.monotonic() - 1
ctl([], GOOD)
r = nlp.summarise(facts())
chk("after back-off: calls again", r["status"] == "ok" and len(fake_log()) == 1, r["status"])

# --- 500
reset()
ctl(["http:500"], GOOD)
r = nlp.summarise(facts())
n = len(fake_log())
chk("500 then 200: retried once", r["status"] == "ok" and n == 2, f"{n} calls, {r['status']}")
reset()
ctl(["http:500", "http:500"], GOOD)
r = nlp.summarise(facts())
n = len(fake_log())
chk("500 twice: template, no 3rd call", r["status"] == "error:server_error" and n == 2, f"{n} calls, {r['status']}")
reset()
ctl(["http:500:noretry"], GOOD)
r = nlp.summarise(facts())
n = len(fake_log())
chk("500 + x-should-retry:false: no retry", r["status"] == "error:server_error" and n == 1, f"{n} call, {r['status']}")

# --- empty / null / reasoning-only
for mode in ("empty", "null", "reasoning", "ok:   ", "ok:​"):
    reset()
    ctl([mode], GOOD)
    r = nlp.summarise(facts())
    chk(f"content {mode!r} → template", r["source"] == "template", f"source {r['source']}, status {r['status']}, "
        f"text shown {r['text'][:40]!r}")

# --- key never in logs / status
out = logbuf.getvalue()
chk("key not in log / status", KEY not in out and KEY not in json.dumps(nlp.status()), f"{len(out.splitlines())} log lines")

# --- grafilab_check.py against the fake (subprocess)
tool = os.path.join(src, "tools", "grafilab_check.py")


def run_tool(env_extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith("SAWIT_")}
    env.update(env_extra)
    p = subprocess.run([PY, tool], env=env, capture_output=True, text=True, timeout=60, cwd=src)
    return p.returncode, p.stdout + p.stderr


reset()
ctl([], "ok:OK")
rc, o = run_tool({"SAWIT_LLM_API_KEY": KEY, "SAWIT_LLM_BASE_URL": FAKE + "/v1"})
uas = {x["headers"].get("User-Agent") for x in fake_log()}
chk("grafilab_check: ok path, UA", rc == 0 and uas == {"SawitSense/0.2.6"} and KEY not in o, f"exit {rc}, UAs {uas}")
reset()
ctl([f"r302:http://localhost:{port}/v1/models"])
rc, o = run_tool({"SAWIT_LLM_API_KEY": KEY, "SAWIT_LLM_BASE_URL": FAKE + "/v1"})
lg = fake_log()
chk("grafilab_check: redirect refused", rc != 0 and len(lg) == 1 and "refused" in o, f"exit {rc}, {len(lg)} request, "
    f"out: {o.strip().splitlines()[-1][:110]!r}")
rc, o = run_tool({"SAWIT_LLM_API_KEY": KEY, "SAWIT_LLM_BASE_URL": "http://llm.grafilab.ai/v1"})
chk("grafilab_check: http remote base refused", rc == 2 and "not https" in o, f"exit {rc}")
rc, o = run_tool({"SAWIT_LLM_API_KEY": ""})
chk("grafilab_check: empty key", rc == 2 and "not set" in o, f"exit {rc}")
reset()
ctl(["403plain"], "ok:OK")
rc, o = run_tool({"SAWIT_LLM_API_KEY": KEY, "SAWIT_LLM_BASE_URL": FAKE + "/v1"})
chk("grafilab_check: 403 without code → firewall hint (not billing)", rc != 0 and "NOT the billing" in o,
    f"exit {rc}")

# --- P4-m-2 / m-3 in fresh processes (config is read at import)
probe = r"""
import json, os, sys
sys.path.insert(0, sys.argv[1])
from fastapi.testclient import TestClient
from app import config as C
from app.main import app
c = TestClient(app)
r = c.post("/api/v1/readings", headers={"X-Device-Id": "soilnode-01", "X-Device-Key": "demo-soil-key"},
           json={"device_id": "soilnode-01", "block_id": "DEMO-A1", "seq": 1, "soil_moisture_pct": 24.0,
                 "soil_ph": 5.0, "tds_ppm": 500, "soil_temp_c": 28.0})
if C.CLOUD:                                   # /meta, /models need the admin token in cloud mode
    m, mod = {}, {"status": None}
else:
    m = c.get("/api/v1/meta").json()["ripeness_model"]
    mod = [x for x in c.get("/api/v1/models").json()["models"] if x["id"] == "M1"][0]
print(json.dumps({"keys": sorted(C.DEVICE_KEYS), "runtime": str(C.RUNTIME_DIR), "post": r.status_code,
                  "meta_status": m.get("status"), "meta_prov": m.get("provisional"), "models_status": mod["status"]}))
"""


def probe_env(extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith("SAWIT_")}
    env.update({"SAWIT_RUNTIME_DIR": tempfile.mkdtemp(prefix="p5cfg_")}, **extra)
    p = subprocess.run([PY, "-c", probe, src], env=env, capture_output=True, text=True, timeout=120, cwd=src)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        return {"error": (p.stdout + p.stderr)[-400:]}


d = probe_env({"SAWIT_DEVICE_KEYS": "", "SAWIT_MODE": "", "SAWIT_ADMIN_TOKEN": "", "SAWIT_M1_LABEL": "",
               "SAWIT_MODEL": "", "SAWIT_DRONE_MODEL": "", "SAWIT_PRELOAD_MODELS": ""})
chk("empty device keys/mode/... = unset → demo keys, local POST 200", d.get("post") == 200 and
    "soilnode-01" in d.get("keys", []), json.dumps(d))
chk("/meta effective M1 label (default)", d.get("meta_status") == "PROVISIONAL" and d.get("meta_prov") is True and
    d.get("models_status") == "PROVISIONAL", f"/meta status {d.get('meta_status')}, provisional {d.get('meta_prov')}"
    f"; /models {d.get('models_status')}")
d = probe_env({"SAWIT_M1_LABEL": "REAL_DATA"})
chk("/meta follows SAWIT_M1_LABEL=REAL_DATA", d.get("meta_status") == "REAL DATA" and d.get("meta_prov") is False
    and d.get("models_status") == "REAL DATA", json.dumps({k: d.get(k) for k in ("meta_status", "meta_prov",
                                                                                  "models_status")}))
d = probe_env({"SAWIT_DEVICE_KEYS": "   ", "SAWIT_MODE": "cloud"})
chk("cloud + blank device keys → fail closed", d.get("post") == 401 and d.get("keys") == [], json.dumps(
    {k: d.get(k) for k in ("keys", "post")}))

srv.shutdown()
print("| check | result | evidence |\n|---|---|---|")
for n_, v, e in rows:
    print(f"| {n_} | {v} | {e.replace('|', '/')} |")
print(f"\n{sum(v == 'PASS' for _, v, _ in rows)}/{len(rows)} pass")

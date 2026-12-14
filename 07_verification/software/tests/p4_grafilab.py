"""PASS_D70_P4: Grafilab client (nlp.py) vs DECISIONS D87/D88, against p4_fake_grafilab.py (never the real API).

    python p4_grafilab.py <03_software/src> <fake port>
Runs nlp.summarise() in-process with a scratch runtime dir, scripts the fake server, and prints a Markdown table.
"""
import io
import json
import logging
import os
import sys
import tempfile
import time
import urllib.request

src, port = sys.argv[1], int(sys.argv[2])
FAKE = f"http://127.0.0.1:{port}"
KEY = "sk-grafilab-P4FAKEKEY-0123456789abcdef"
os.environ["SAWIT_RUNTIME_DIR"] = tempfile.mkdtemp(prefix="p4llm_")
for k in list(os.environ):
    if k.startswith("SAWIT_LLM_"):
        del os.environ[k]
sys.path.insert(0, src)
from app import nlp, db  # noqa: E402

logbuf = io.StringIO()
h = logging.StreamHandler(logbuf)
h.setLevel(logging.DEBUG)
logging.getLogger().addHandler(h)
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
    return json.loads(urllib.request.urlopen(f"{FAKE}/_log").read())


SOIL = {"kind": "soil_recommendation", "block": "DEMO-A1", "action": "irrigate", "rules": ["MOIST_LOW"],
        "reasons": ["Soil moisture 24.0% < 30% threshold"], "counterfactual": "Would be OK if moisture ≥ 30%",
        "confidence": 0.92, "simulated": False, "readings": {"soil_moisture_pct": 24.0}, "model_agrees": None}
_n = [0]


def facts():
    _n[0] += 1                                     # fresh facts → no cache / rejected-cache hit
    return {**SOIL, "confidence": round(0.5 + _n[0] / 1000, 3)}


def reset():
    nlp._state.update(credits_until=0.0, last_error=None, last_request_id=None)
    nlp._recent.clear()
    fake_log()


GOOD = "ok:Block DEMO-A1 is dry at 24% moisture, below 30%. Irrigate the block."

# 1. no key → template only, no HTTP
ctl([], GOOD)
fake_log()
r = nlp.summarise(facts())
chk("no key: template only", not nlp.enabled() and r["source"] == "template" and r["status"] == "disabled"
    and not fake_log(), f"enabled={nlp.enabled()} source={r['source']} status={r['status']}")
st = nlp.status()
chk("no key: status", st["label"] == "TEMPLATE" and st["state"] == "off" and st["model"] is None, json.dumps(
    {k: st[k] for k in ("enabled", "label", "state", "model")}))

# defaults with only a key set
os.environ["SAWIT_LLM_API_KEY"] = KEY
s = nlp.settings()
chk("defaults (D87/D88)", s["base"] == "https://llm.grafilab.ai/v1" and s["model"] == "gemini/gemini-3.6-flash"
    and s["temperature"] == 0.2 and s["top_p"] == 0.95, f"base={s['base']} model={s['model']} T={s['temperature']} "
    f"top_p={s['top_p']} max_tokens={s['max_tokens']} timeout={s['timeout']}")
os.environ["SAWIT_LLM_BASE_URL"] = FAKE + "/v1"

# 2. exact request
reset()
ctl([], GOOD)
f = facts()
r = nlp.summarise(f)
lg = fake_log()
req = lg[0] if lg else {}
hd = {k.lower(): v for k, v in req.get("headers", {}).items()}
b = req.get("body") or {}
chk("request path/method", len(lg) == 1 and req["method"] == "POST" and req["path"] == "/v1/chat/completions",
    f"{len(lg)} call(s), {req.get('method')} {req.get('path')}")
chk("auth header", hd.get("authorization") == f"Bearer {KEY}" and hd.get("content-type") == "application/json",
    f"Authorization: Bearer <key {len(KEY)} chars>, Content-Type {hd.get('content-type')}, UA {hd.get('user-agent')}")
chk("body fields", b.get("model") == "gemini/gemini-3.6-flash" and b.get("temperature") == 0.2 and
    b.get("top_p") == 0.95 and b.get("max_tokens") == 400 and b.get("stream") is False and
    [m["role"] for m in b.get("messages", [])] == ["system", "user"] and json.loads(b["messages"][1]["content"]) == f,
    json.dumps({k: b.get(k) for k in ("model", "temperature", "top_p", "max_tokens", "stream")}) +
    f", messages roles {[m['role'] for m in b.get('messages', [])]}, user = facts JSON")
chk("good reply used", r["source"] == "llm:gemini/gemini-3.6-flash" and r["status"] == "ok", f"{r['source']} {r['status']}")
r2 = nlp.summarise(f)
chk("cache hit, no 2nd call", r2["status"] == "cached" and not fake_log(), r2["status"])

# 3. error paths
for code, exp in ((401, "invalid_api_key"), (403, "billing_currency_unset"), (404, "model_not_found")):
    reset()
    ctl([f"http:{code}"], GOOD)
    t0 = time.monotonic()
    r = nlp.summarise(facts())
    lg = fake_log()
    chk(f"HTTP {code}", r["source"] == "template" and r["status"] == f"error:{exp}" and len(lg) == 1
        and nlp._state["last_request_id"] is not None and nlp._state["credits_until"] == 0.0,
        f"status {r['status']}, {len(lg)} call, X-Request-Id {nlp._state['last_request_id']}, {time.monotonic()-t0:.2f} s")

reset()
ctl(["http:429"], GOOD)
r = nlp.summarise(facts())
lg = fake_log()
until = nlp._state["credits_until"] - time.monotonic()
st = nlp.status()
chk("HTTP 429: no retry, credits back-off", r["status"] == "credits" and len(lg) == 1 and 595 < until <= 600
    and st["state"] == "credits" and st["label"] == "AI-PHRASED",
    f"status {r['status']}, {len(lg)} call, back-off {until:.0f} s, /models nlp.state={st['state']}")
r = nlp.summarise(facts())
chk("429 back-off: next summary makes no call", r["status"] == "credits" and not fake_log(), r["status"])
nlp._state["credits_until"] = time.monotonic() - 1          # simulate 10 min passing
ctl([], GOOD)
r = nlp.summarise(facts())
chk("after back-off: calls again", r["status"] == "ok" and len(fake_log()) == 1 and nlp.status()["state"] == "on",
    r["status"])

reset()
ctl(["http:500"], GOOD)
r = nlp.summarise(facts())
lg = fake_log()
chk("HTTP 500 then 200: one retry", r["status"] == "ok" and len(lg) == 2, f"status {r['status']}, {len(lg)} calls")
reset()
ctl(["http:500", "http:500"], GOOD)
r = nlp.summarise(facts())
lg = fake_log()
chk("HTTP 500 twice: template, no 3rd call", r["status"] == "error:server_error" and len(lg) == 2,
    f"status {r['status']}, {len(lg)} calls")
reset()
ctl(["http:500:noretry"], GOOD)
r = nlp.summarise(facts())
lg = fake_log()
chk("HTTP 500 + x-should-retry:false: no retry", r["status"] == "error:server_error" and len(lg) == 1,
    f"status {r['status']}, {len(lg)} call")
reset()
os.environ["SAWIT_LLM_TIMEOUT_S"] = "2"
ctl(["http:500", "stall:3"], GOOD)                         # the retry would run past the 2 s deadline
t0 = time.monotonic()
r = nlp.summarise(facts())
dt = time.monotonic() - t0
chk("500 retry stays inside the deadline", dt < 2.3 and r["source"] == "template", f"status {r['status']} in {dt:.2f} s "
    f"(deadline 2 s)")
time.sleep(2.5)                                            # let the stalled HTTP thread finish (m-2 busy)
del os.environ["SAWIT_LLM_TIMEOUT_S"]
fake_log()

for mode, exp in (("empty", "empty:"), ("null", "empty:"), ("reasoning", "empty:length")):
    reset()
    ctl([mode], GOOD)
    r = nlp.summarise(facts())
    chk(f"content {mode} → template", r["source"] == "template" and r["status"].startswith(exp), r["status"])

reset()
ctl(["ok:Do not irrigate DEMO-A1."], GOOD)
r = nlp.summarise(facts())
chk("guard-rejected reply → template", r["source"] == "template" and r["status"].startswith("guard-rejected"),
    r["status"])

# 4. redirect: does the key follow a 302 to another host?
reset()
ctl([f"redirect:http://localhost:{port}/v1/chat/completions"], GOOD)
r = nlp.summarise(facts())
lg = fake_log()
fwd = [x for x in lg if x["headers"].get("Host", "").startswith("localhost")]
chk("302 redirect (observation)", True, f"{len(lg)} request(s); redirected request method "
    f"{fwd[0]['method'] if fwd else '-'}, Authorization forwarded to the new host: "
    f"{'YES' if fwd and 'Authorization' in fwd[0]['headers'] else 'no'}; status {r['status']}")

# 5. key never in logs / status / summaries
st = json.dumps(nlp.status())
out = logbuf.getvalue()
rows_db = json.dumps([dict(x) for x in db.q("SELECT * FROM summaries")])
chk("key not in logs/status/summary cache", KEY not in out and KEY[12:] not in out and KEY not in st and
    KEY not in rows_db, f"log lines {len(out.splitlines())}; status keys {sorted(json.loads(st))}")
print("| check | result | evidence |\n|---|---|---|")
for n, v, e in rows:
    print(f"| {n} | {v} | {e} |")
print(f"\n{sum(v == 'PASS' for _, v, _ in rows)}/{len(rows)} pass")
print("\nLog lines (key redacted check above):\n```\n" + "\n".join(
    line for line in out.splitlines() if "sawitsense" in line or "LLM" in line)[:3000] + "\n```")

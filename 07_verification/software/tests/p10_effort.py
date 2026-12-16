"""PASS_D70_P10a: SAWIT_LLM_REASONING_EFFORT, the HTTP 400 retry, finish_reason "length" and the D102 defaults, against
a local fake OpenAI-compatible server (no real key, no network beyond 127.0.0.1). Also grafilab_check.py (#3).

Usage: python p10_effort.py <path to 03_software/src> [port]
"""
import io
import json
import logging
import os
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SRC = sys.argv[1]
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8884
sys.path.insert(0, SRC)
os.environ["SAWIT_RUNTIME_DIR"] = tempfile.mkdtemp(prefix="p10e_")
for k in list(os.environ):
    if k.startswith("SAWIT_LLM_"):
        del os.environ[k]
FAKE_KEY = "sk-fake-p10-7f3c1e9a"
from app import nlp  # noqa: E402

S = {"mode": "ok", "bodies": [], "delay": 0.0, "content": None, "finish": "stop", "auth": []}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj, extra=None):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("X-Request-Id", f"req-{len(S['bodies'])}")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        self._send(200, {"data": [{"id": "gemini/gemini-3.6-flash"}, {"id": "other/model"}]})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        S["bodies"].append(body)
        S["auth"].append(self.headers.get("Authorization"))
        time.sleep(S["delay"])
        m = S["mode"]
        has = "reasoning_effort" in body
        if m == "reject_effort" and has:
            return self._send(400, {"error": {"code": "invalid_request_error",
                                              "message": "Unrecognized request argument: reasoning_effort"}})
        if m == "400_generic_then_ok" and has:
            return self._send(400, {"error": {"code": "bad_request", "message": "invalid request"}})
        if m == "400_always":
            return self._send(400, {"error": {"code": "bad_request"}})
        if m == "400_then_500":
            if len(S["bodies"]) == 1:
                return self._send(400, {"error": {"code": "invalid_request_error"}})
            return self._send(500, {"error": {"code": "server_error"}})
        content = S["content"]
        if content is None:
            content = nlp.tokenise(FACTS).text
        self._send(200, {"choices": [{"message": {"role": "assistant", "content": content},
                                      "finish_reason": S["finish"]}],
                         "usage": {"prompt_tokens": 400, "completion_tokens": 30, "total_tokens": 430}})


FACTS = {"kind": "soil_recommendation", "block": "DEMO-A1", "action": "irrigate", "rules": ["MOIST_LOW"],
         "reasons": ["Soil moisture 24.0% < 30% threshold"], "counterfactual": "Would be OK if moisture ≥ 30%",
         "simulated": False, "model_agrees": None}
srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()

logbuf = io.StringIO()
lh = logging.StreamHandler(logbuf)
lh.setLevel(logging.DEBUG)
logging.getLogger().addHandler(lh)
logging.getLogger().setLevel(logging.DEBUG)

rows = []


def chk(name, ok, evd=""):
    rows.append((name, bool(ok), str(evd)))


def reset(mode="ok", content=None, finish="stop", delay=0.0, **env):
    S.update(mode=mode, bodies=[], content=content, finish=finish, delay=delay, auth=[])
    for k in list(os.environ):
        if k.startswith("SAWIT_LLM_"):
            del os.environ[k]
    os.environ["SAWIT_LLM_API_KEY"] = FAKE_KEY
    os.environ["SAWIT_LLM_BASE_URL"] = f"http://127.0.0.1:{PORT}/v1"
    for k, v in env.items():
        os.environ[k] = v
    nlp._state.update(effort_refused=False, credits_until=0.0, last_error=None)
    nlp._recent.clear()
    nlp._rejected.clear()
    for k in nlp.STATS:
        nlp.STATS[k] = 0


# 1. defaults (D102 / D104)
reset()
s = nlp.settings()
chk("defaults: max_tokens 1500, timeout 12, reasoning_effort minimal",
    s["max_tokens"] == 1500 and s["timeout"] == 12.0 and s["reasoning_effort"] == "minimal", {k: s[k] for k in ("max_tokens", "timeout", "reasoning_effort")})
reset(SAWIT_LLM_MAX_TOKENS="", SAWIT_LLM_TIMEOUT_S="  ", SAWIT_LLM_REASONING_EFFORT="")
s = nlp.settings()
chk("empty env values = defaults", s["max_tokens"] == 1500 and s["timeout"] == 12.0 and s["reasoning_effort"] == "minimal", s["reasoning_effort"])
reset()
text, st = nlp._llm(FACTS)
b = S["bodies"][0]
chk("default request body: reasoning_effort minimal, max_tokens 1500, stream false",
    b.get("reasoning_effort") == "minimal" and b.get("max_tokens") == 1500 and b.get("stream") is False and st == "ok",
    {k: b.get(k) for k in ("reasoning_effort", "max_tokens", "temperature", "top_p")})

# 2. effort values
for val, sent in (("off", None), ("OFF", None), (" Off ", None), ("low", "low"), ("high", "high"), ("none", "none"),
                  ("default", None)):
    reset(SAWIT_LLM_REASONING_EFFORT=val)
    nlp._llm(FACTS)
    got = S["bodies"][0].get("reasoning_effort") if S["bodies"] else "NO REQUEST"
    chk(f"SAWIT_LLM_REASONING_EFFORT={val!r} -> field {sent!r}", got == sent, got)

# 3. provider refuses the field: one retry without it, then never sent again
reset(mode="reject_effort")
text, st = nlp._llm(FACTS)
b1, b2 = (S["bodies"] + [{}, {}])[:2]
chk("400 on reasoning_effort -> exactly one retry without the field, reply used",
    len(S["bodies"]) == 2 and "reasoning_effort" in b1 and "reasoning_effort" not in b2 and st == "ok" and text,
    f"{len(S['bodies'])} requests, status {st}, retries {nlp.STATS['retries']}")
chk("retry body otherwise identical (messages, max_tokens)", {k: v for k, v in b1.items() if k != "reasoning_effort"} == b2)
S["bodies"].clear()
text, st = nlp._llm(dict(FACTS, confidence=0.5))
chk("next call: field not sent, single request", len(S["bodies"]) == 1 and "reasoning_effort" not in S["bodies"][0] and st == "ok",
    f"{len(S['bodies'])} requests")
chk("P10a-m-2 fixed: status() reasoning_effort_sent false after the provider named the field",
    nlp.status().get("reasoning_effort_sent") is False, nlp.status().get("reasoning_effort_sent"))
reset()
chk("status() reasoning_effort_sent true by default (key set)", nlp.status().get("reasoning_effort_sent") is True,
    nlp.status().get("reasoning_effort_sent"))
reset(SAWIT_LLM_REASONING_EFFORT="off")
chk("status() reasoning_effort_sent false when off", nlp.status().get("reasoning_effort_sent") is False, "")
reset(mode="400_generic_then_ok")
text, st = nlp._llm(FACTS)
chk("400 NOT naming the field, retry without it succeeds -> reply used, field then dropped (probe)",
    len(S["bodies"]) == 2 and st == "ok" and nlp._state["effort_refused"] is True and nlp.status()["reasoning_effort_sent"] is False,
    f"{len(S['bodies'])} req, {st}, refused {nlp._state['effort_refused']}")

# 4. 400 for another reason while the field is sent: retried once without the field, then error; field disabled
reset(mode="400_always")
text, st = nlp._llm(FACTS)
chk("400 (not about the field) with field sent -> 2 requests, then error -> template", len(S["bodies"]) == 2 and text is None and st.startswith("error:"), f"{len(S['bodies'])} req, {st}")
chk("P10a-m-2 fixed: ... and the field stays ON (400 had another cause, retry failed)",
    nlp._state["effort_refused"] is False and nlp.status()["reasoning_effort_sent"] is True, nlp._state["effort_refused"])
S["bodies"].clear()
nlp._llm(dict(FACTS, confidence=0.3))
chk("... next call still sends reasoning_effort", S["bodies"] and "reasoning_effort" in S["bodies"][0], "")
reset(mode="400_always", SAWIT_LLM_REASONING_EFFORT="off")
text, st = nlp._llm(FACTS)
chk("400 with field not sent -> no retry", len(S["bodies"]) == 1 and st.startswith("error:"), f"{len(S['bodies'])} req, {st}")
reset(mode="400_then_500")
text, st = nlp._llm(FACTS)
chk("400 then 500 on the retry -> stop (no third request)", len(S["bodies"]) == 2 and text is None, f"{len(S['bodies'])} req, {st}")

# 5. deadline: no 400 retry with < 0.5 s left
reset(mode="reject_effort", delay=0.8, SAWIT_LLM_TIMEOUT_S="1.2")
t0 = time.monotonic()
text, st = nlp._llm(FACTS)
dt = time.monotonic() - t0
chk("400 with < 0.5 s left -> no retry, template, within deadline", len(S["bodies"]) == 1 and text is None and dt < 1.4, f"{len(S['bodies'])} req, {st}, {dt:.2f} s")

# 6. finish_reason "length"
reset(finish="length")
text, st = nlp._llm(FACTS)
chk("finish_reason length + valid placeholder text -> empty:length (never checked)", text is None and st == "empty:length", st)
reset(finish="length", content="")
text, st = nlp._llm(FACTS)
chk("finish_reason length + empty content -> empty:length", text is None and st == "empty:length", st)
reset(finish="length")
r = nlp.summarise(dict(FACTS, confidence=0.61))
chk("summarise: cut-off reply -> template, source template, status empty:length",
    r["source"] == "template" and r["status"] == "empty:length" and r["text"] == nlp.template(dict(FACTS, confidence=0.61)), r["status"])
S["bodies"].clear()
S["finish"] = "stop"
r = nlp.summarise(dict(FACTS, confidence=0.61))
chk("cut-off is not cached as a rejection: next request calls again and is accepted", r["source"].startswith("llm:") and len(S["bodies"]) == 1, r["status"])
reset(finish="stop")
r = nlp.summarise(dict(FACTS, confidence=0.62))
chk("finish_reason stop -> accepted (AI-PHRASED)", r["source"].startswith("llm:"), r["status"])
reset(finish=None)
text, st = nlp._llm(FACTS)
chk("finish_reason missing -> treated as complete", st == "ok", st)
reset(finish="content_filter")
text, st = nlp._llm(FACTS)
chk("finish_reason content_filter with text -> checked by the guard like any reply (observation)", st == "ok", st)

# 7. key hygiene
chk("Authorization header carries the fake key (sanity)", all(a == f"Bearer {FAKE_KEY}" for a in S["auth"]), "")
chk("fake key never in logs", FAKE_KEY not in logbuf.getvalue(), f"{len(logbuf.getvalue())} log chars")
chk("fake key never in status()", FAKE_KEY not in json.dumps(nlp.status()))

# 8. grafilab_check.py against the fake (#3)
def gc(extra_env):
    env = {k: v for k, v in os.environ.items() if not k.startswith("SAWIT_LLM_")}
    env.update(SAWIT_LLM_API_KEY=FAKE_KEY, SAWIT_LLM_BASE_URL=f"http://127.0.0.1:{PORT}/v1", **extra_env)
    p = subprocess.run([sys.executable, os.path.join(SRC, "tools", "grafilab_check.py")], cwd=SRC, env=env,
                       capture_output=True, text=True, timeout=60)
    return p.returncode, p.stdout + p.stderr


reset()
rc, outp = gc({"SAWIT_LLM_MAX_TOKENS": "777"})
mt = [b.get("max_tokens") for b in S["bodies"]]
chk("grafilab_check: SAWIT_LLM_MAX_TOKENS=777 used in steps 2 and 3", mt == [777, 777] and rc == 0, f"rc {rc}, max_tokens {mt}")
chk("grafilab_check: step 3 = the app's body (reasoning_effort minimal, app messages)",
    S["bodies"][1].get("reasoning_effort") == "minimal" and S["bodies"][1]["messages"] == nlp.prompt_messages({
        "kind": "soil_recommendation", "block": "DEMO-A1", "action": "irrigate", "rules": ["MOIST_LOW"],
        "reasons": ["Soil moisture 24.0% < 30% threshold"], "counterfactual": "Would be OK if moisture ≥ 30%",
        "simulated": False, "model_agrees": None}), S["bodies"][1].get("reasoning_effort"))
chk("grafilab_check prints finish_reason in steps 2 and 3", outp.count("finish_reason") >= 2, "")
chk("grafilab_check never prints the key", FAKE_KEY not in outp, "")
reset()
rc, outp = gc({})
chk("grafilab_check default max_tokens 1500", [b.get("max_tokens") for b in S["bodies"]] == [1500, 1500], [b.get("max_tokens") for b in S["bodies"]])
reset(finish="length")
rc, outp = gc({})
chk("grafilab_check: cut-off -> NOTE printed", "cut off" in outp, [l for l in outp.splitlines() if "finish_reason" in l or "NOTE" in l][:3])
chk("P10a-m-3 fixed: grafilab_check cut-off -> 'the app shows the template', no 'accepted'",
    "the app shows the template" in outp and "placeholder check: accepted" not in outp,
    [l.strip()[:90] for l in outp.splitlines() if "placeholder check" in l])
reset(mode="reject_effort")
rc, outp = gc({})
chk("grafilab_check: step 3 HTTP 400 with effort -> NOTE, exit code unchanged (0)", "NOTE: HTTP 400" in outp and rc == 0, f"rc {rc}")
reset()
rc, outp = gc({"SAWIT_LLM_REASONING_EFFORT": "off"})
chk("grafilab_check: effort off -> 'reasoning_effort not sent'", "reasoning_effort not sent" in outp and "reasoning_effort" not in S["bodies"][1], "")
srv.shutdown()

print(f"PROMPT_VERSION = {nlp.PROMPT_VERSION!r}; fake server 127.0.0.1:{PORT}\n")
print("| check | result | evidence |\n|---|---|---|")
for n, ok, e in rows:
    print(f"| {n} | {'PASS' if ok else '**FAIL**'} | {e.replace('|', '/')[:220]} |")
print(f"\n{sum(1 for r in rows if r[1])}/{len(rows)} pass")

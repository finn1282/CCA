"""Grafilab key + model check (D87/D88). Stdlib only; never prints the key.

Run it on a network that reaches grafilab.ai (the campus network blocks it: use a phone hotspot), BEFORE adding
the key to Azure, and again afterwards if something looks wrong:

    cd 03_software/src
    export SAWIT_LLM_API_KEY='sk-grafilab-…'          # or put it in the git-ignored 03_software/.env
    ../.venv/bin/python tools/grafilab_check.py      # add --env-file ../.env to read the .env instead

Steps: (1) GET <base>/models and print the text/chat model IDs; (2) one tiny chat completion with
SAWIT_LLM_MODEL (default gemini/gemini-3.6-flash) and print HTTP status, X-Request-Id, latency and the reply.
Exit code 0 only if both steps succeed with a non-empty reply. (3) Informational (D97): one real app prompt (a
soil summary with its facts as placeholders ⟦F1⟧ …, the app's own request body incl. SAWIT_LLM_MAX_TOKENS and
SAWIT_LLM_REASONING_EFFORT) with its finish_reason, and whether the app's placeholder check would accept the reply;
a rejection is safe (the app shows the template) and does not change the exit code. A non-JSON or unexpected
200 (gateway / captive-portal page) prints one line, never a traceback or the key: steps 1-2 then exit 1, step 3
stays informational (P7-m-2).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

try:                                                  # same version string as the app (User-Agent, P4-m-1)
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from app.config import APP_VERSION
except Exception:  # noqa: BLE001
    APP_VERSION = "0.2.6"
USER_AGENT = f"SawitSense/{APP_VERSION}"
DEFAULT_BASE_URL = "https://llm.grafilab.ai/v1"
DEFAULT_MODEL = "gemini/gemini-3.6-flash"
HINTS = {401: "invalid key, or the key has an IP allowlist that blocks this network (turn it off, or add the "
              "App Service outbound IPs)",
         403: "billing currency not set: set the profile country/currency in the Grafilab console",
         "403-other": "403 without Grafilab's billing_currency_unset code: a firewall / CDN on this network, or a "
                      "wrong SAWIT_LLM_BASE_URL, blocked the request (it is NOT the billing setting); try another "
                      "network and check the base URL",
         404: "model not found for this account's currency: pick an ID from the list above and set SAWIT_LLM_MODEL",
         429: "out of balance (prepaid credits): top up; the app shows templates until then",
         500: "Grafilab gateway error: try again later"}


def _max_tokens() -> int:
    """Change list #3 (D102): the same reply budget as the app (SAWIT_LLM_MAX_TOKENS, default 1500). A hard-coded 400
    made step 3 report REJECTED only because the reasoning model was cut off (finish_reason "length")."""
    try:
        return int((os.getenv("SAWIT_LLM_MAX_TOKENS") or "").strip() or 1500)
    except ValueError:
        return 1500


def _env_file(path: str) -> None:
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("'\""))


class RedirectRefused(urllib.error.URLError):
    pass


class BadBody(ValueError):
    """P7-m-2: a 200 whose body is not a JSON object (a gateway / captive-portal HTML page, a list, truncated JSON)."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """P4-m-1: never follow a redirect (urllib would re-send the Bearer key to the new host)."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RedirectRefused(f"redirect {code} to another URL refused (key not forwarded)")


_OPENER = urllib.request.build_opener(_NoRedirect)


def base_url_ok(base: str) -> bool:
    u = urlsplit(base or "")
    return u.scheme == "https" and bool(u.hostname) or (u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1"))


def _hint(status: int, payload: dict) -> str:
    err = payload.get("error") if isinstance(payload, dict) else None
    code = (err.get("code") or err.get("type")) if isinstance(err, dict) else None
    if status == 403 and code != "billing_currency_unset":
        return HINTS["403-other"]
    return HINTS.get(status, "-")


def _call(url: str, key: str, body: dict | None = None, timeout: float = 20.0):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET",
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                                          "User-Agent": USER_AGENT})
    t0 = time.monotonic()
    try:
        with _OPENER.open(req, timeout=timeout) as r:
            rid, raw = r.headers.get("X-Request-Id"), r.read(2_000_000)
            try:
                payload = json.loads(raw)
            except ValueError:
                payload = None
            if not isinstance(payload, dict):
                kind = "not JSON" if payload is None else f"JSON {type(payload).__name__}, not an object"
                raise BadBody(f"HTTP {r.status} body is {kind} ({len(raw)} bytes, X-Request-Id {rid})")
            return r.status, rid, time.monotonic() - t0, payload
    except urllib.error.HTTPError as e:
        try:
            payload = json.loads(e.read(20_000) or b"{}")
        except ValueError:
            payload = {}
        if not isinstance(payload, dict):
            payload = {}
        return e.code, e.headers.get("X-Request-Id") if e.headers else None, time.monotonic() - t0, payload


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--env-file", help="read KEY=VALUE lines (e.g. ../.env) before the environment defaults")
    a = ap.parse_args()
    if a.env_file:
        _env_file(a.env_file)
    base = (os.getenv("SAWIT_LLM_BASE_URL") or DEFAULT_BASE_URL).strip().rstrip("/")
    model = (os.getenv("SAWIT_LLM_MODEL") or DEFAULT_MODEL).strip()
    key = (os.getenv("SAWIT_LLM_API_KEY") or "").strip()
    if not key:
        print("SAWIT_LLM_API_KEY is not set (export it, or use --env-file ../.env). Nothing called.")
        return 2
    if not base_url_ok(base):
        print(f"SAWIT_LLM_BASE_URL {base!r} is not https (plain http only for localhost). Nothing called.")
        return 2
    print(f"base  {base}\nmodel {model}\nkey   set ({len(key)} characters, not shown)\n")

    try:
        st, rid, dt, j = _call(f"{base}/models", key)
    except RedirectRefused as e:
        print(f"GET /models: {e}. Check SAWIT_LLM_BASE_URL (default {DEFAULT_BASE_URL}).")
        return 1
    except BadBody as e:
        print(f"GET /models: unexpected reply: {e}. A proxy / captive portal on this network, or a wrong "
              "SAWIT_LLM_BASE_URL, answered instead of Grafilab.")
        return 1
    except (urllib.error.URLError, OSError) as e:
        print(f"GET /models: network error ({e.__class__.__name__}: {getattr(e, 'reason', e)}). "
              "On campus grafilab.ai is blocked: use a phone hotspot.")
        return 1
    print(f"1) GET /models -> HTTP {st}, X-Request-Id {rid}, {dt * 1000:.0f} ms")
    if st != 200:
        print(f"   error {json.dumps(j.get('error', j))[:300]}\n   hint: {_hint(st, j)}")
        return 1
    ids = []
    data = j.get("data") if isinstance(j.get("data"), list) else []
    for m in data:
        if not isinstance(m, dict):
            continue
        mid = m.get("id")
        kind = " ".join(str(m.get(k)) for k in ("type", "object", "mode", "modality") if m.get(k) and m.get(k) != "model")
        if mid and not any(w in (mid + " " + kind).lower() for w in ("embed", "image", "audio", "tts", "whisper",
                                                                     "rerank", "video")):
            ids.append(mid)
    print(f"   {len(ids)} text/chat model IDs (of {len(data)}):")
    for mid in sorted(ids):
        print(f"   {'*' if mid == model else ' '} {mid}")
    if model not in ids:
        print(f"   NOTE: {model} is not in this list; set SAWIT_LLM_MODEL to one of the IDs above.")

    body = {"model": model, "stream": False, "temperature": 0.2, "top_p": 0.95, "max_tokens": _max_tokens(),
            "messages": [{"role": "system", "content": "Reply with one short sentence."},
                         {"role": "user", "content": "Say that block DEMO-A1 needs irrigation."}]}
    try:
        st, rid, dt, j = _call(f"{base}/chat/completions", key, body, timeout=30)
    except BadBody as e:
        print(f"\n2) POST /chat/completions: unexpected reply: {e}. Not a Grafilab chat completion; check the "
              "network (proxy / captive portal) and SAWIT_LLM_BASE_URL.")
        return 1
    except (urllib.error.URLError, OSError) as e:
        print(f"\n2) POST /chat/completions: network or redirect error ({e.__class__.__name__}: "
              f"{getattr(e, 'reason', e)}). On campus grafilab.ai is blocked: use a phone hotspot.")
        return 1
    print(f"\n2) POST /chat/completions ({model}) -> HTTP {st}, X-Request-Id {rid}, {dt:.2f} s")
    if st != 200:
        print(f"   error {json.dumps(j.get('error', j))[:300]}\n   hint: {_hint(st, j)}")
        return 1
    ch = _first_choice(j)
    content = (ch.get("message") or {}).get("content") if isinstance(ch.get("message"), dict) else None
    print(f"   finish_reason {ch.get('finish_reason')}, usage {j.get('usage')}")
    print(f"   reply: {content!r}")
    if not (isinstance(content, str) and content.strip()):
        print("   EMPTY content (a reasoning model may have used the whole budget): the app would show the template. "
              f"max_tokens was {_max_tokens()}; try a larger SAWIT_LLM_MAX_TOKENS or another model.")
        return 1
    print("\nOK: the key, the model and the endpoint work. The app's own timeout is SAWIT_LLM_TIMEOUT_S "
          f"(default 12 s, D102); this call took {dt:.2f} s.")
    _token_round_trip(base, key, model)
    return 0


def _first_choice(j: dict) -> dict:
    ch = j.get("choices")
    ch = ch[0] if isinstance(ch, list) and ch else {}
    return ch if isinstance(ch, dict) else {}


def _token_round_trip(base: str, key: str, model: str) -> None:
    """Step 3 (D97, informational): does this model keep the placeholders? Never changes the exit code: any
    failure (network, non-JSON or unexpected 200, odd content) prints one line, no traceback, never the key."""
    try:
        _token_round_trip_inner(base, key, model)
    except Exception as e:  # noqa: BLE001 — P7-m-2: informational step, never a traceback
        print(f"\n3) app placeholder check skipped ({e.__class__.__name__}); informational only, exit code unchanged")


def _token_round_trip_inner(base: str, key: str, model: str) -> None:
    from app import nlp
    facts = {"kind": "soil_recommendation", "block": "DEMO-A1", "action": "irrigate", "rules": ["MOIST_LOW"],
             "reasons": ["Soil moisture 24.0% < 30% threshold"], "counterfactual": "Would be OK if moisture ≥ 30%",
             "simulated": False, "model_agrees": None}
    body = nlp.request_body({**nlp.settings(), "model": model, "max_tokens": _max_tokens()}, facts)  # = the app's
    try:
        st, rid, dt, j = _call(f"{base}/chat/completions", key, body, timeout=30)
    except BadBody as e:
        print(f"\n3) app prompt: unexpected reply ({e}); the app would show the template (safe). "
              "Informational only, exit code unchanged.")
        return
    except (urllib.error.URLError, OSError) as e:
        print(f"\n3) app prompt: network error ({e.__class__.__name__})")
        return
    ch = _first_choice(j) if st == 200 else {}
    msg = ch.get("message")
    content = msg.get("content") if isinstance(msg, dict) else None
    print(f"\n3) app prompt (placeholders) -> HTTP {st}, X-Request-Id {rid}, {dt:.2f} s, max_tokens {_max_tokens()}, "
          f"reasoning_effort {body.get('reasoning_effort', 'not sent')}")
    if st == 400 and "reasoning_effort" in body:
        print("   NOTE: HTTP 400 with reasoning_effort: the app retries once without it and stops sending it only "
              "if that retry succeeds or the 400 names the field (see /models nlp.reasoning_effort_sent); or set "
              "SAWIT_LLM_REASONING_EFFORT=off")
    print(f"   finish_reason {ch.get('finish_reason')}, usage {j.get('usage') if isinstance(j, dict) else None}")
    if ch.get("finish_reason") == "length":
        print("   NOTE: the reply was cut off at max_tokens (the app treats it as cut off and shows the template); "
              "raise SAWIT_LLM_MAX_TOKENS.")
    print(f"   sent:  {nlp.tokenise(facts).text!r}")
    print(f"   reply: {content!r}")
    if ch.get("finish_reason") == "length":       # P10a-m-3: the app never checks a cut-off reply
        print("   cut off: the app shows the template (the placeholder check is not run on a partial reply).")
        return
    norm, why = nlp.check(content if isinstance(content, str) else "", facts)
    if why:
        print(f"   placeholder check: REJECTED ({why}); the app would show the template (safe).")
    else:
        print(f"   placeholder check: accepted; shown as: {nlp.fill(norm, nlp.tokenise(facts).values)!r}")


if __name__ == "__main__":
    sys.exit(main())

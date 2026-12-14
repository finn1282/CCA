"""Grafilab key + model check (D87/D88). Stdlib only; never prints the key.

Run it on a network that reaches grafilab.ai (the campus network blocks it: use a phone hotspot), BEFORE adding
the key to Azure, and again afterwards if something looks wrong:

    cd 03_software/src
    export SAWIT_LLM_API_KEY='sk-grafilab-…'          # or put it in the git-ignored 03_software/.env
    ../.venv/bin/python tools/grafilab_check.py      # add --env-file ../.env to read the .env instead

Steps: (1) GET <base>/models and print the text/chat model IDs; (2) one tiny chat completion with
SAWIT_LLM_MODEL (default gemini/gemini-3.6-flash) and print HTTP status, X-Request-Id, latency and the reply.
Exit code 0 only if both steps succeed with a non-empty reply.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "https://llm.grafilab.ai/v1"
DEFAULT_MODEL = "gemini/gemini-3.6-flash"
HINTS = {401: "invalid key, or the key has an IP allowlist that blocks this network (turn it off, or add the "
              "App Service outbound IPs)",
         403: "billing currency not set: set the profile country/currency in the Grafilab console",
         404: "model not found for this account's currency: pick an ID from the list above and set SAWIT_LLM_MODEL",
         429: "out of balance (prepaid credits): top up; the app shows templates until then",
         500: "Grafilab gateway error: try again later"}


def _env_file(path: str) -> None:
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("'\""))


def _call(url: str, key: str, body: dict | None = None, timeout: float = 20.0):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET",
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.headers.get("X-Request-Id"), time.monotonic() - t0, json.loads(r.read(2_000_000))
    except urllib.error.HTTPError as e:
        try:
            payload = json.loads(e.read(20_000) or b"{}")
        except ValueError:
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
    print(f"base  {base}\nmodel {model}\nkey   set ({len(key)} characters, not shown)\n")

    try:
        st, rid, dt, j = _call(f"{base}/models", key)
    except (urllib.error.URLError, OSError) as e:
        print(f"GET /models: network error ({e.__class__.__name__}: {getattr(e, 'reason', e)}). "
              "On campus grafilab.ai is blocked: use a phone hotspot.")
        return 1
    print(f"1) GET /models -> HTTP {st}, X-Request-Id {rid}, {dt * 1000:.0f} ms")
    if st != 200:
        print(f"   error {json.dumps(j.get('error', j))[:300]}\n   hint: {HINTS.get(st, '-')}")
        return 1
    ids = []
    for m in j.get("data", []):
        mid = m.get("id")
        kind = " ".join(str(m.get(k)) for k in ("type", "object", "mode", "modality") if m.get(k) and m.get(k) != "model")
        if mid and not any(w in (mid + " " + kind).lower() for w in ("embed", "image", "audio", "tts", "whisper",
                                                                     "rerank", "video")):
            ids.append(mid)
    print(f"   {len(ids)} text/chat model IDs (of {len(j.get('data', []))}):")
    for mid in sorted(ids):
        print(f"   {'*' if mid == model else ' '} {mid}")
    if model not in ids:
        print(f"   NOTE: {model} is not in this list; set SAWIT_LLM_MODEL to one of the IDs above.")

    body = {"model": model, "stream": False, "temperature": 0.2, "top_p": 0.95, "max_tokens": 400,
            "messages": [{"role": "system", "content": "Reply with one short sentence."},
                         {"role": "user", "content": "Say that block DEMO-A1 needs irrigation."}]}
    st, rid, dt, j = _call(f"{base}/chat/completions", key, body, timeout=30)
    print(f"\n2) POST /chat/completions ({model}) -> HTTP {st}, X-Request-Id {rid}, {dt:.2f} s")
    if st != 200:
        print(f"   error {json.dumps(j.get('error', j))[:300]}\n   hint: {HINTS.get(st, '-')}")
        return 1
    ch = (j.get("choices") or [{}])[0]
    content = (ch.get("message") or {}).get("content")
    print(f"   finish_reason {ch.get('finish_reason')}, usage {j.get('usage')}")
    print(f"   reply: {content!r}")
    if not (isinstance(content, str) and content.strip()):
        print("   EMPTY content (a reasoning model may have used the whole budget): the app would show the template. "
              "Try SAWIT_LLM_MAX_TOKENS=800 or another model.")
        return 1
    print("\nOK: the key, the model and the endpoint work. The app's own timeout is SAWIT_LLM_TIMEOUT_S "
          f"(default 6 s); this call took {dt:.2f} s.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

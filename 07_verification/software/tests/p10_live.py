"""PASS_D70_P10a: a few LIVE Grafilab calls through the app's own client (nlp._llm -> nlp.check -> nlp.fill), app
defaults (1500 tokens, 12 s, reasoning_effort minimal). Reads ONLY SAWIT_LLM_API_KEY (and BASE_URL / MODEL if set)
from the git-ignored 03_software/.env into the process environment; the key is never printed, and every output line
is checked for it before printing. At most MAX_CALLS calls.

Usage: python p10_live.py <path to 03_software/src> <path to 03_software/.env>
"""
import os
import sys
import time

here = os.path.dirname(os.path.abspath(__file__))
SRC, ENV = sys.argv[1], sys.argv[2]
MAX_CALLS = 18
g = {"__name__": "p8"}
head = open(os.path.join(here, "p8_token_adv8.py"), encoding="utf-8").read().split("\ndef run(", 1)[0]
sys.argv = [sys.argv[0], SRC]
exec(compile(head, "p8_token_adv8.py(head)", "exec"), g)
nlp, FIX = g["nlp"], g["FIX"]
for line in open(ENV, encoding="utf-8"):
    line = line.strip()
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        if k.strip() in ("SAWIT_LLM_API_KEY", "SAWIT_LLM_BASE_URL", "SAWIT_LLM_MODEL"):
            os.environ[k.strip()] = v.strip().strip('"').strip("'")
KEY = os.environ.get("SAWIT_LLM_API_KEY", "")
assert KEY, "no key"


def say(s):
    s = str(s)
    if KEY and KEY in s:
        s = s.replace(KEY, "<redacted>")
    print(s)


s = nlp.settings()
say(f"model {s['model']}, max_tokens {s['max_tokens']}, timeout {s['timeout']}, reasoning_effort {s['reasoning_effort']}, "
    f"PROMPT_VERSION {nlp.PROMPT_VERSION}\n")
order = ["SOIL", "SOIL2", "SOILS", "SOILAP", "OK", "OKR", "CAL", "UNRIPE", "OVER", "UNRIPER", "D1", "D0", "REV", "EST",
         "EST0", "ESTB", "SOIL", "EST"]
say("| # | fixture | status | s | check | reply (raw) | shown |\n|---|---|---|---|---|---|---|")
acc = rej = other = 0
for i, name in enumerate(order[:MAX_CALLS], 1):
    f = dict(FIX[name])
    t0 = time.monotonic()
    text, st = nlp._llm(f)
    dt = time.monotonic() - t0
    if text is None:
        other += 1
        say(f"| {i} | {name} | {st} | {dt:.1f} | - | - | (template) |")
        continue
    norm, why = nlp.check(text, f)
    shown = nlp.fill(norm, nlp.tokenise(f).values) if why is None else ""
    acc += why is None
    rej += why is not None
    r = text.replace("\n", "\\n").replace("|", "/")
    say(f"| {i} | {name} | {st} | {dt:.1f} | {why or 'ACCEPTED'} | `{r}` | {('`' + shown.replace('|', '/') + '`') if shown else '(template)'} |")
    time.sleep(0.5)
say(f"\nCalls {min(len(order), MAX_CALLS)}: accepted {acc}, rejected {rej}, no reply {other}. "
    f"STATS retries {nlp.STATS['retries']}, empty {nlp.STATS['empty']}, errors {nlp.STATS['errors']}, "
    f"effort_refused {nlp._state['effort_refused']}")

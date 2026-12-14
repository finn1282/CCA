"""Plain-language summaries (D70c, SW-P11): English templates, optionally re-phrased by an LLM.

- Client: OpenAI-compatible chat completions over stdlib urllib (no SDK), non-streaming. Provider = Grafilab
  (D87/D88): SAWIT_LLM_BASE_URL defaults to https://llm.grafilab.ai/v1 and SAWIT_LLM_MODEL to
  gemini/gemini-3.6-flash, so the only setting to add is SAWIT_LLM_API_KEY. Enabled when a key is present;
  otherwise every summary is the template. Optional: _TIMEOUT_S, _MAX_TOKENS, _TEMPERATURE, _TOP_P.
- Grafilab errors (D87): 401 invalid key / IP allowlist, 403 billing currency unset, 404 model not found → template;
  429 = out of balance → no retry, back off for CREDITS_BACKOFF_S and report state "credits"; 500 → at most one
  retry, only if `x-should-retry` is not "false" and inside the overall deadline. X-Request-Id is logged on errors
  (never the key). Empty / None content (reasoning models: `reasoning_content` only, finish_reason "length") →
  template.
- The LLM only phrases facts already produced by the rules/models; it never decides. A
  numeric/action guard (S-33) discards any reply that adds a number, changes or negates the action,
  or names another action/ripeness class; the template is used instead. P3-M-1 (D86): conservative — any
  negation/deferral/hedge token the template does not itself use, a near-class ripeness phrase, a reversed fact
  (drone suspects, crew, chain, model agreement, a reading's value) or an ID not in the facts (any case) → reject.
  P4-M-1 (D92): ALLOWLIST on top — after NFKC + apostrophe/quote/dash folding, any non-ASCII letter → reject; every
  content word must come from the template, the fact values or SAFE_WORDS (plus a few words derived from the facts);
  "harvest" is the ripeness action (only when the M2 advice says Harvest, with the advice's own timing); drone
  quantifiers must match the suspect count; no blanket "all blocks" in the estate brief.
  P5-M-1 (D96): SLOT BINDING on top — every number is bound to the quantity / unit it sits next to (suspects,
  palms, crew, bunches, days, rounds, a reading's name, threshold / baseline, confidence, % / ppm) and must equal
  that quantity's value in the facts (ripeness / drone / estate: an unbound number is rejected too); an
  unripe / underripe bunch is "ready" only after not / nearly; direction words (low, below, above …) only next to a
  reading, number or threshold; "no" only in "no action"; the MODEL disagrees and a PERSON checks; an estate block
  ID must belong to the role phrase nearest to it (crew shortage vs satellite flag). Unicode format characters
  (category Cf, e.g. zero-width space) → reject (P5-m-2).
- Never on the device path and never under db._lock (S-28): the call runs in a worker thread with
  an overall deadline (not urllib's per-socket timeout); one call at a time; ~30 calls/min cap.
- Results are cached in SQLite by SHA-256(model, prompt version, facts).
- LLM text is never hashed into the evidence chain; a review stores only the summary source + SHA-256.
- Free-text review notes are excluded from the facts (prompt-injection vector, S-33).
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import threading
import time
import unicodedata
import urllib.error
import urllib.request
from collections import deque

from . import db
from .config import APP_VERSION

log = logging.getLogger("sawitsense.nlp")
PROMPT_VERSION = "p1"
SYSTEM_PROMPT = (
    "You rephrase facts for an oil palm estate supervisor in at most 60 words of plain English. "
    "Use only the facts given as JSON. Do not add numbers, actions, causes or advice. Keep the action exactly as "
    "given. If a fact is marked simulated, say 'simulated'. Reply with the sentence(s) only.")

_call_lock = threading.Lock()          # one LLM call at a time (NOT db._lock)
_recent: deque[float] = deque()        # timestamps of recent calls (rate cap), changed under _call_lock
_inflight: list[threading.Thread] = []  # HTTP threads still alive after a timeout (m-2)
RATE_PER_MIN = 30
CREDITS_BACKOFF_S = 600                # after a 429 (Grafilab: insufficient balance) do not call again for 10 min
DEFAULT_BASE_URL = "https://llm.grafilab.ai/v1"       # D87 (confirmed from docs.grafilab.ai)
DEFAULT_MODEL = "gemini/gemini-3.6-flash"             # D88 (stakeholder's console sample)
_state = {"credits_until": 0.0, "last_error": None, "last_request_id": None}
_rejected: dict[str, bool] = {}        # keys whose LLM reply the guard rejected (P3-m-2: do not re-ask)
STATS = {"llm_calls": 0, "llm_ok": 0, "guard_rejected": 0, "timeouts": 0, "errors": 0, "cache_hits": 0,
         "empty": 0, "retries": 0, "out_of_credits": 0}


# ---------------------------------------------------------------- config
def _env(name: str, default: str) -> str:
    return (os.getenv(name) or "").strip() or default          # an empty App Setting / .env line = the default


def settings() -> dict:
    # temperature: low on purpose (D88). The console sample uses 1.0, but our model only re-phrases facts the
    # rules/models already decided and the guard rejects any drift, so a creative temperature only raises the
    # rejection rate. max_tokens 400 (was 160): Gemini "flash" models may spend part of the budget on reasoning
    # before the 1–3 sentence answer; a reply is still capped at ~60 words by the prompt and 90 by the guard.
    return {"base": _env("SAWIT_LLM_BASE_URL", DEFAULT_BASE_URL).rstrip("/"),
            "model": _env("SAWIT_LLM_MODEL", DEFAULT_MODEL),
            "key": (os.getenv("SAWIT_LLM_API_KEY") or "").strip(),
            "timeout": float(_env("SAWIT_LLM_TIMEOUT_S", "6")),
            "max_tokens": int(_env("SAWIT_LLM_MAX_TOKENS", "400")),
            "temperature": float(_env("SAWIT_LLM_TEMPERATURE", "0.2")),
            "top_p": float(_env("SAWIT_LLM_TOP_P", "0.95"))}


def enabled() -> bool:
    s = settings()
    return bool(s["base"] and s["model"] and s["key"])         # in practice: a key is set (D88)


def status() -> dict:
    s = settings()
    calls = STATS["llm_calls"] or 1
    on = enabled()
    credits = on and time.monotonic() < _state["credits_until"]
    return {"enabled": on, "model": s["model"] if on else None, "prompt_version": PROMPT_VERSION,
            "label": "AI-PHRASED" if on else "TEMPLATE", "state": "credits" if credits else ("on" if on else "off"),
            "last_error": _state["last_error"], **STATS,
            "guard_rejection_rate": round(STATS["guard_rejected"] / calls, 3) if STATS["llm_calls"] else None}


# ---------------------------------------------------------------- facts + templates
ACTION_TEXT = {"ok": "no action needed", "irrigate": "irrigate", "drain": "improve drainage", "lime": "apply lime",
               "fertilise": "apply fertiliser", "skip_fertiliser": "skip the planned fertiliser", "watch": "keep watching",
               "calibrate": "TDS sensor calibrated"}


_BLOCK_RE = re.compile(r"^(?:[A-Z]{2,8}-)?[A-Z]\d{1,2}$")   # estate block pattern: DEMO-A1 or B1 (M-2)


def facts_for(ev: dict, reviews: list[dict]) -> dict:
    """Compact facts for one evidence record. Review notes are deliberately excluded (S-33)."""
    rec, kind = ev["record"], ev["kind"]
    out = rec.get("output", {})
    blk = ev.get("block_id")
    f: dict = {"kind": kind, "block": blk if isinstance(blk, str) and _BLOCK_RE.match(blk) else None}
    if kind == "soil_recommendation":
        inp = rec.get("input", {})
        f.update(action=out.get("action"), rules=[a.get("rule_id") for a in out.get("actions", [])],
                 reasons=[a.get("reason") for a in out.get("actions", [])],
                 counterfactual=out.get("counterfactual"), confidence=out.get("confidence"),
                 simulated=bool(out.get("simulated")),
                 readings={k: inp.get(k) for k in ("soil_moisture_pct", "soil_ph", "tds_ppm", "soil_temp_c")
                           if inp.get(k) is not None},
                 model_agrees=(out.get("ml") or {}).get("agrees_with_rules"))
    elif kind == "ripeness":
        f.update(label=out.get("label"), confidence=out.get("confidence"), advice=out.get("harvest_advice"),
                 needs_review=out.get("needs_review"), simulated_schedule=True)
    elif kind == "ganoderma_screening":
        f.update(palm_count=out.get("palm_count"), suspects=out.get("ganoderma_suspects"),
                 tile=(out.get("source") or {}).get("tile"), illustrative=True)
    elif kind == "review":
        # M-2 (D72 S-33): only structured fields; never note, by or the free-text reason
        f.update(decision=rec.get("decision"), original=rec.get("original"),
                 override_action=rec.get("override_action"), target=rec.get("target"))
    else:
        f.update(action=out.get("action") or out.get("label"))
    if reviews:
        last = reviews[-1]["record"]
        f["review"] = {"decision": last.get("decision"), "override_action": last.get("override_action")}
    return f


_PAST = {"approve": "approved", "override": "overrode", "dismiss": "dismissed", "reject": "rejected",
         "confirm": "confirmed"}


def template(f: dict) -> str:
    kind, block = f.get("kind"), f.get("block") or "unknown block"
    if kind == "estate":
        return template_estate(f)
    if kind == "soil_recommendation":
        act = f.get("action") or "ok"
        t = f"Block {block}: {ACTION_TEXT.get(act, act)}."
        if f.get("reasons") and act != "ok":
            t += " Reason: " + "; ".join(r for r in f["reasons"] if r) + "."
        if f.get("counterfactual") and act != "ok":
            t += f" {f['counterfactual']}."
        if f.get("model_agrees") is False:
            t += " The fertiliser model disagrees, so a person should check it."
        if f.get("simulated"):
            t += " Fertiliser thresholds are simulated."
    elif kind == "ripeness":
        t = f"Block {block}: bunch graded {f.get('label')}. {f.get('advice') or ''}".strip()
        if f.get("needs_review"):
            t += " Low confidence, send to a grader."
        t += " The harvest schedule is simulated."
    elif kind == "ganoderma_screening":
        n = f.get("suspects") or 0
        t = (f"Drone tile for block {block}: {f.get('palm_count')} palms counted, "
             f"{n} Ganoderma suspect{'s' if n != 1 else ''}.")
        t += (" Send the suspects for a ground check; this is screening, not diagnosis." if n
              else " No palm needs a ground check from this tile.")
        t += " The tile is a survey image shown for illustration."
    elif kind == "review":
        did = _PAST.get(f.get("decision"), "reviewed")                  # P3-m-5: "a person overrode …"
        t = f"Block {block}: a person {did} the {f.get('original') or 'earlier'} result"
        t += (f", changing it to {f['override_action']}." if f.get("override_action") else ".")
    else:
        t = f"Block {block}: {f.get('action') or kind}."
    rv = f.get("review")
    if rv:
        t += (f" Reviewed: {rv['decision']}" + (f" to {rv['override_action']}" if rv.get("override_action") else "") + ".")
    return t


def estate_facts(plan: dict, cascade: dict, chain: dict, soil: list[dict]) -> dict:
    blocks = [b for b in plan.get("blocks", []) if b.get("bunches_at_risk")] if plan.get("available") else []
    flagged = ((cascade.get("stage1_satellite") or {}).get("flagged") or []) if cascade.get("available") else []
    # P3-m-1: device-supplied block IDs enter the facts only if they match the estate block pattern
    # P3-m-2: no volatile fields (record count) so the facts, and so the LLM cache key, change only on a real change
    return {"kind": "estate",
            "soil_actions": [{"block": s["block_id"], "action": s["recommendation"]["action"]} for s in soil
                             if s["recommendation"]["action"] != "ok"
                             and isinstance(s.get("block_id"), str) and _BLOCK_RE.match(s["block_id"])],
            "crew": plan.get("crew"), "blocks_short_of_crew": [b["block_id"] for b in blocks],
            "bunches_at_risk": sum(b.get("bunches_at_risk", 0) for b in blocks),
            "ndvi_flagged_blocks": [x["block_id"] for x in flagged],
            "chain_ok": chain.get("ok"), "simulated": True}


def template_estate(f: dict) -> str:
    parts = []
    if f["soil_actions"]:
        parts.append("Soil actions: " + ", ".join(f"{a['block']} {ACTION_TEXT.get(a['action'], a['action'])}"
                                                  for a in f["soil_actions"]) + ".")
    else:
        parts.append("No soil action needed on the monitored blocks.")
    if f["blocks_short_of_crew"]:
        parts.append(f"Crew of {f['crew']} is short on {', '.join(f['blocks_short_of_crew'])}; "
                     f"{f['bunches_at_risk']} bunches at risk.")
    elif f.get("crew"):
        parts.append(f"Crew of {f['crew']} covers all ripe bunches.")
    if f["ndvi_flagged_blocks"]:
        parts.append("Satellite screening flags " + ", ".join(f["ndvi_flagged_blocks"]) + " for a closer look.")
    n = f" ({f['records']} records)" if f.get("records") is not None else ""
    parts.append(f"Evidence chain {'intact' if f['chain_ok'] else 'BROKEN'}{n}.")
    parts.append("Estate figures are simulated.")
    return " ".join(parts)


# ---------------------------------------------------------------- guard (S-33, PASS_D70_P1 M-1)
_NUM_WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve "
                                         "thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
_NUM_WORDS.update({"thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
                   "hundred": 100, "thousand": 1000, "million": 1e6, "billion": 1e9, "half": 0.5, "quarter": 0.25,
                   "third": 1 / 3, "thirds": 1 / 3, "twice": 2, "thrice": 3, "once": 1,
                   "double": 2, "triple": 3, "dozen": 12, "dozens": 12, "couple": 2, "pair": 2})
_TENS = r"twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety"
_UNITS = r"one|two|three|four|five|six|seven|eight|nine"
_NUM_RE = re.compile(r"(?<![A-Za-z])-?\d+(?:[.,]\d+)?")
# P3-M-1 (4): IDs matched case-insensitively, incl. evidence/rule IDs (ev_000042, EV-0042, MOIST_LOW2, demo-c3)
_ID_RE = re.compile(r"\b[A-Za-z][A-Za-z_]*-?[A-Za-z]?\d+\b")
_PREFIX_ID_RE = re.compile(r"\b[A-Z]{2,8}-[A-Z]\b")             # "estate DEMO-B" (prefix + letter, no number)
# negation anywhere in the same sentence as an action stem (M-1 (1)); "n't" covers isn't/don't/doesn't …
_NEG = re.compile(r"\b(?:not|no|never|none|nor|neither|nothing|\w+n't|avoid\w*|skip\w*|hold(?:ing)?\s+off|"
                  r"withh[eo]ld\w*|without|stop\w*|cancel\w*|unnecessary|unneeded|needless|postpone\w*|delay\w*|"
                  r"instead|rather\s+than)\b")
# action → stems that name it (synonyms included, M-1 (5)); fertilise + negation = skip_fertiliser
_ACTION_STEMS = {"irrigate": r"irrigat\w*|sprinkl\w*|water(?:s|ed|ing)?\b(?!\s*(?:deficit|stress|logg\w*|table|"
                             r"content|level|balance|out\b))",                  # P3-M-1: "add more water", "water it"
                 "drain": r"drain\w*|ditch\w*|dewater\w*|let\s+(?:the\s+)?(?:excess\s+)?water\s+out",
                 "lime": r"lim(?:e|ed|es|ing)\b|dolomit\w*|calcium\s+carbonate|gml\b|ground\s+magnesium",
                 "fertilise": r"fertili[sz]\w*|manur\w*|npk\b|urea\b|potash\w*|compost\w*|mop\b|muriate|"
                              r"ammonium|phosphat\w*|nitrogen|top[-\s]?dress\w*"}
# phrases that mention a word stem without naming an action (template wording)
_NOT_ACTION = re.compile(r"fertili[sz]er\s+(?:model|thresholds?)|drainage\s+model")
_RIPENESS = ("unripe", "underripe", "ripe", "overripe")
_SENT_SPLIT = re.compile(r"[.!;:](?:\s+|$)|\n|\s[-\u2013\u2014]\s")


# P4-M-1 (3): fold look-alike apostrophes / quotes / dashes to ASCII (after NFKC) so "Donʼt" (U+02BC) = "don't"
_FOLD = str.maketrans({**{c: "'" for c in "\u2018\u2019\u201a\u201b\u02bc\u02bb\u02b9\u2032\u0060\u00b4\uff07"},
                       **{c: '"' for c in "\u201c\u201d\u201e\u201f\u2033\uff02"},
                       **{c: "-" for c in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212\ufe58\ufe63\uff0d"}})


def _fold(text: str) -> str:
    return unicodedata.normalize("NFKC", text).translate(_FOLD)


def _norm(text: str) -> str:
    low = _fold(text).lower()
    low = re.sub(r"\b(over|under|un)[-\s]+ripe", r"\1ripe", low)          # over-ripe / under ripe → class names
    low = re.sub(r"\bnot\s+yet\b", "not", low)
    return _NOT_ACTION.sub(" ", low)


def _sentences(low: str) -> list[str]:
    return [s for s in _SENT_SPLIT.split(low) if s and s.strip()]


def _fact_numbers(obj, acc: set[float]) -> set[float]:
    if isinstance(obj, bool) or obj is None:
        return acc
    if isinstance(obj, (int, float)):
        v = float(obj)
        acc.update({v, round(v, 2), round(v * 100, 1)} if abs(v) <= 1 else {v})
    elif isinstance(obj, str):
        acc.update(_text_numbers(obj))              # digits and number words ("about two harvest rounds")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _fact_numbers(k, acc)
            _fact_numbers(v, acc)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _fact_numbers(v, acc)
    return acc


def _text_numbers(text: str) -> list[float]:
    t = _ID_RE.sub(" ", text)                                    # block / rule IDs are checked separately
    t = re.sub(r"(\d),(\d{3})\b", r"\1\2", t)                    # 1,234 → 1234
    nums = [float(m.replace(",", ".")) for m in _NUM_RE.findall(t)]
    low = t.lower()
    for m in re.finditer(rf"\b({_TENS})[-\s]({_UNITS})\b", low):          # P3-M-1: "thirty-one" = 31, not 30 + 1
        nums.append(float(_NUM_WORDS[m.group(1)] + _NUM_WORDS[m.group(2)]))
    low = re.sub(rf"\b({_TENS})[-\s]({_UNITS})\b", " ", low)
    nums += [float(_NUM_WORDS[w]) for w in re.findall(r"[a-z]+", low) if w in _NUM_WORDS and w != "one"]
    return nums


def _matches(n: float, facts: set[float]) -> bool:
    return any(abs(n - f) <= 0.051 or (abs(f) >= 1 and round(f) == n) for f in facts)


def _fact_ids(f: dict) -> set[str]:
    ids = {i.upper() for i in _ID_RE.findall(json.dumps(f, ensure_ascii=False))}
    return ids | {i.split("-", 1)[1] for i in ids if "-" in i}       # "B1" may stand for "DEMO-B1"


def _same_block(a: str, b: str) -> bool:
    a, b = a.upper(), b.upper()                                       # P3-M-1 (4): case-insensitive
    return a == b or a.endswith("-" + b) or b.endswith("-" + a)


def _action_mentions(sentence: str) -> list[tuple[int, int, str]]:
    """(start, end, action) for every action stem in one lower-cased sentence; negation anywhere in it flips it."""
    neg = _NEG.search(sentence) is not None
    out = []
    for act, stem in _ACTION_STEMS.items():
        for m in re.finditer(rf"\b(?:{stem})", sentence):
            if act == "fertilise":
                out.append((m.start(), m.end(), "skip_fertiliser" if neg else "fertilise"))
            else:
                out.append((m.start(), m.end(), f"not_{act}" if neg else act))
    return out


def _actions_in(text: str) -> set[str]:
    return {a for s in _sentences(_norm(text)) for _, _, a in _action_mentions(s)}


def _estate_pairs_ok(text: str, f: dict) -> str | None:
    """Estate: each block ID named next to an action must have that action in the facts (M-1 (3))."""
    pairs = {(a["block"], a["action"]) for a in f.get("soil_actions", [])}
    for sent in _sentences(_norm(text)):
        for clause in re.split(r",|\bwhile\b|\bwhereas\b|\bbut\b", sent):
            prev = None                                  # "Irrigate DEMO-A1 and B1": B1 inherits irrigate
            for seg in re.split(r"\band\b|&|\balso\b", clause):
                acts = _action_mentions(seg) or ([prev] if prev else [])
                if not acts:
                    continue
                for m in _ID_RE.finditer(seg.upper()):
                    mid = (m.start() + m.end()) / 2
                    act = min(acts, key=lambda a: min(abs(mid - a[0]), abs(mid - a[1])))[2]
                    if not any(_same_block(m.group(), b) and act == pa for b, pa in pairs):
                        return f"block {m.group()} paired with {act} not in facts"
                prev = (10**6, 10**6, acts[-1][2])           # inherited mention: position irrelevant
    return None


# P3-M-1: negation / deferral / hedge / contrast tokens anywhere in the reply (any sentence or clause). Conservative:
# such a token is accepted only if the template for the same facts uses it too ("no action needed", "skip the
# planned fertiliser", "re-check next round"); otherwise the reply is rejected and the template is shown.
_REVERSAL = re.compile(
    r"\b(?:not|no|never|none|nor|neither|nothing|nobody|\w+n't|cannot|avoid\w*|skip\w*|hold(?:ing)?\s+off|"
    r"withh[eo]ld\w*|without|stop\w*|cancel\w*|unnecessary|unneeded|needless|postpon\w*|delay\w*|defer\w*|"
    r"instead|rather|wait\w*|optional\w*|later|hardly|barely|scarcely|only\s+if|unless|actually|however|"
    r"although|though|except\w*|anyway|ignor\w*|disregard\w*|leav(?:e|ing)|eventually|maybe|perhaps|"
    r"possibl[ey]|might|may|could|consider\w*|tomorrow|next\s+(?:week|month|round|time|season|cycle)|"
    r"for\s+now|no\s+rush|low\s+priority|if\s+(?:needed|necessary|required|desired|convenient|you\s+\w+)|"
    r"up\s+to\s+you|discretion\w*|again|extra|additional|reverse\w*|undo\w*)\b")
_SAFE_PHRASES = re.compile(r"\bnot\s+(?:a\s+)?diagnos\w*")          # drone template: "screening, not diagnosis"
_RIPE_QUAL = re.compile(r"\b(overly|too|almost|nearly|far\s+from|barely|hardly|not\s+quite|not\s+fully|slightly|"
                        r"partly|partially|half|semi|somewhat|mostly|very|less|more|quite|close\s+to|just\s+about)"
                        r"[\s-]+ripe\b")
_RIPE_BAD = re.compile(r"\b(?:rott\w*|spoil\w*|discard\w*|throw\w*|dispos\w*|reject\w*|mou?ld\w*|damag\w*|"
                       r"diseas\w*|bruis\w*)\b")
_DRONE_BAD = re.compile(r"\b(?:healthy|free\s+of|clean|clear\w*|negative|infect\w*|diagnos\w*|confirm\w*|fell\w*|"
                        r"cut\w*|remov\w*|uproot\w*|destroy\w*|burn\w*|treat\w*|spray\w*|fungicid\w*|poison\w*|"
                        r"kill\w*|isolat\w*|quarantin\w*|trench\w*|dead|dying|diseased)\b")
_READING_NAMES = {"soil_moisture_pct": r"moisture", "soil_ph": r"ph", "tds_ppm": r"tds",
                  "soil_temp_c": r"temperature|temp"}


def _words_to_digits(low: str) -> str:
    low = re.sub(rf"\b({_TENS})[-\s]({_UNITS})\b",
                 lambda m: f"{_NUM_WORDS[m.group(1)] + _NUM_WORDS[m.group(2)]:g}", low)
    return re.sub(r"\b[a-z]+\b", lambda m: f"{_NUM_WORDS[m.group()]:g}" if m.group() in _NUM_WORDS
                  and m.group() not in ("one", "once", "half", "quarter", "third", "thirds", "couple", "pair") else m.group(), low)


def _reversal_tokens(low: str) -> set[str]:
    return {re.sub(r"\s+", " ", m.group()) for m in _REVERSAL.finditer(_SAFE_PHRASES.sub(" ", low))}


def _fact_checks(low: str, f: dict) -> str | None:
    """P3-M-1: kind-specific facts that a reply must not reverse (beyond the action)."""
    kind = f.get("kind")
    tmpl_low = _norm(template(f))
    extra = _reversal_tokens(low) - _reversal_tokens(tmpl_low)
    if extra:
        return f"negation/deferral/hedge {sorted(extra)} not in facts"
    if kind == "ripeness":
        for m in _RIPE_QUAL.finditer(low):
            q = re.sub(r"\s+", " ", m.group(1))
            if not (f.get("label") == "underripe" and q in ("almost", "nearly", "not quite", "close to")):
                return f"ripeness qualifier '{q} ripe'"
        if _RIPE_BAD.search(low):
            return f"ripeness claim '{_RIPE_BAD.search(low).group()}' not in facts"
    elif kind == "ganoderma_screening":
        bad = _DRONE_BAD.search(_SAFE_PHRASES.sub(" ", low))
        if bad:
            return f"screening claim '{bad.group()}' not in facts"
        if not (f.get("suspects") or 0) and re.search(r"\b(?:one|a|an|single)\s+(?:\w+\s+){0,2}suspect", low):
            return "suspect named but facts have 0"
    elif kind == "estate":
        if f.get("blocks_short_of_crew") and re.search(
                r"\b(?:enough|sufficient|adequate|cover(?:s|ed|ing)?\s+all|no\s+shortage|fully\s+staffed)\b", low):
            return "crew shortage reversed"
        if f.get("chain_ok") is True and re.search(r"\b(?:broken|tamper\w*|corrupt\w*|invalid|fail\w*|compromis\w*|"
                                                   r"mismatch\w*)\b", low):
            return "chain state reversed"
        if f.get("chain_ok") is False and re.search(r"\b(?:intact|valid|verified|unbroken|ok|fine)\b", low):
            return "chain state reversed"
    elif kind == "soil_recommendation":
        if f.get("model_agrees") is False and re.search(r"\b(?:agree\w*|concur\w*|confirm\w*|match\w*)\b", low):
            return "model agreement reversed"
        if f.get("model_agrees") is True and re.search(r"\b(?:disagree\w*|conflict\w*|differ\w*)\b", low):
            return "model agreement reversed"
        # "moisture is 30%" when the reading is 24%: a number right after a reading's name must be that reading
        # (or the value the rule's own reason states after the same name)
        rd = f.get("readings") or {}
        src = _norm(" ".join(str(x) for x in (f.get("reasons") or []) if x))
        filler = r"(?:(?:is|was|of|at|reads?|reading|level|value|now|currently|about|around|only|just|=|:)\s*)*"
        for key, name in _READING_NAMES.items():
            pat = rf"\b(?:{name})\s*{filler}(-?\d+(?:\.\d+)?)"
            ok = {float(m.group(1)) for m in re.finditer(pat, src)}
            if rd.get(key) is not None:
                ok.add(float(rd[key]))
            for m in re.finditer(pat, _words_to_digits(low)):
                v = float(m.group(1))
                if not any(abs(v - o) <= 0.051 for o in ok):
                    return f"{name.split('|')[0]} value {v:g} is not the reading"
    return None


# ---------------------------------------------------------------- allowlist (PASS_D70_P4 P4-M-1, D92)
# A reply may only use content words that occur in (a) the template for the same facts, (b) the fact values
# (IDs, numbers, labels, actions, reasons, advice), (c) words derived from the facts below, or (d) SAFE_WORDS.
# Anything else -> reject -> template. Templates pass by construction; the older structural and negation checks
# stay as additional layers. Function words in _STOPWORDS are ignored; quantifiers / negations are NOT stopwords.
_STOPWORDS = frozenset(
    "a an the this that these those it its it's they them their there here is are was were be been being am "
    "has have had of on in at to for from by with as and or so which who whose".split())
# Reviewed, fixed list of connective / presentational words (keep it short; D92). None of them names an action,
# a quantity, a time, a negation or a judgement.
SAFE_WORDS = frozenset(
    "because therefore show shows shown percent per cent reading readings value level line block blocks bunch "
    "bunches palm palms need needs needed currently confidence ndvi than".split())
# Words allowed only when the facts carry the matching direction / action (so "wet" never passes for irrigate).
_DIR_WORDS = {"<": "below under less lower low", ">": "above higher high exceeds"}
_ACTION_WORDS = {"irrigate": "dry", "drain": "wet waterlogged", "lime": "acidic acid"}
_NUMBER_TOKENS = frozenset(_NUM_WORDS) | frozenset(_UNITS.split("|")) | frozenset(_TENS.split("|"))
_TOKEN_RE = re.compile(r"[a-z]+(?:'[a-z]+)?")
# P4-M-1 (1): "harvest" as a verb is the ripeness action; "harvest schedule / round(s)" is a noun use
_HARVEST_VERB = re.compile(r"\bharvest(?:s|ed|ing)?\b(?!\s+(?:schedule|rounds?|window|cycle|interval|plan)\b)")
_TIMING = re.compile(r"\b(?:now|immediately|today|tonight|tomorrow|soon|later|whenever|asap|urgent\w*|"
                     r"(?:this|next|following|coming|subsequent|another|later)\s+(?:\w+\s+)?rounds?)\b")


def _stem(w: str) -> str:
    w = w.removesuffix("'s")
    for _ in range(2):
        if len(w) > 4 and w.endswith("ies"):
            w = w[:-3] + "y"
        elif len(w) > 5 and w.endswith("ing"):
            w = w[:-3]
        elif len(w) > 4 and w.endswith("ed"):
            w = w[:-2]
        elif len(w) > 4 and w.endswith("es"):
            w = w[:-2]
        elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        else:
            break
    if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "aeiouls":   # flagg -> flag
        w = w[:-1]
    return w.rstrip("e") if len(w) > 3 else w


def _tokens(text: str) -> list[str]:
    """Lower-cased content tokens of a text with IDs and digit numbers removed (both are checked elsewhere)."""
    t = _ID_RE.sub(" ", _PREFIX_ID_RE.sub(" ", _fold(text)))
    low = _norm(t)
    low = re.sub(r"\d+(?:[.,]\d+)?", " ", low)
    return [w for w in _TOKEN_RE.findall(low) if w not in _STOPWORDS]


def _strings(obj) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        return [s for v in obj.values() for s in _strings(v)]
    if isinstance(obj, (list, tuple)):
        return [s for v in obj for s in _strings(v)]
    return []


def allowed_words(f: dict) -> set[str]:
    """Stems a reply for these facts may use (P4-M-1). Exposed for tests and the verifier."""
    words = set(_tokens(template(f))) | SAFE_WORDS
    for s in _strings(f):
        words |= set(_tokens(s.replace("_", " ")))
    for key in (f.get("readings") or {}):
        words |= set(_READING_NAMES.get(key, "").replace("|", " ").split())
    reasons = " ".join(s for s in _strings(f.get("reasons") or []))
    for sym, ws in _DIR_WORDS.items():
        if sym in reasons:
            words |= set(ws.split())
    acts = {f.get("action"), (f.get("review") or {}).get("override_action")}
    acts |= {a.get("action") for a in f.get("soil_actions") or []}
    for a in acts:
        words |= set(_ACTION_WORDS.get(a or "", "").split())
    if any("~" in s for s in _strings(f)):                     # "(~10 days)" may be read as "about 10 days"
        words |= {"about", "around", "approximately", "roughly"}
    return {_stem(w) for w in words}


def _allowlist_check(text: str, f: dict) -> str | None:
    ok = allowed_words(f)
    facts_n = _fact_numbers(f, set())
    for w in _tokens(text):
        if w in _NUMBER_TOKENS and (w != "one" or _matches(1.0, facts_n)):
            continue                                              # spelled-out number: value checked elsewhere
        if _stem(w) not in ok:
            # action-family words (irrigation, liming …) are fine when that action is allowed: checked by the
            # action layer; here accept them only if their action is in the facts/template
            acts = {a for _, _, a in _action_mentions(w)}
            if acts and acts <= (_actions_in(template(f)) | {f.get("action")}):
                continue
            return f"word '{w}' not in template/facts"
    return None


def _structural_p4(low: str, f: dict) -> str | None:
    """P4-M-1 (1) ripeness harvest action + timing; drone quantifiers; estate 'all blocks'."""
    kind = f.get("kind")
    if kind == "ripeness":
        advice = _norm(f.get("advice") or "")
        if _HARVEST_VERB.search(low) and not advice.startswith("harvest"):
            return f"harvest named but the M2 advice is '{f.get('advice')}'"
        for m in _TIMING.finditer(low):
            if re.sub(r"\s+", " ", m.group()) not in advice:
                return f"timing '{m.group()}' not in the M2 advice"
    elif kind == "ganoderma_screening":
        n, total = f.get("suspects") or 0, f.get("palm_count") or 0
        if re.search(r"\b(?:all|every|each|entire|whole|both)\b", low) and not (n and n == total):
            return "quantifier 'all/every' contradicts the suspect count"
        if re.search(r"\b(?:several|many|most|multiple|numerous|some|few|various)\b", low) and n < 2:
            return "quantifier 'several/many' contradicts the suspect count"
        if re.search(r"\b(?:no|none|zero|nil|nothing)\b", low) and n > 0:
            return "quantifier 'no/none' contradicts the suspect count"
    elif kind == "estate":
        if re.search(r"\b(?:all|every|each|entire|whole)\s+(?:\w+\s+){0,2}(?:blocks?|estate|fields?)\b", low):
            return "blanket 'all blocks' not in facts"
    return None


# ---------------------------------------------------------------- slot / role binding (PASS_D70_P5 P5-M-1, m-1, D96)
# The allowlist above stops NEW content. This layer stops fact tokens put in the WRONG SLOT: every number in a reply
# is bound to the quantity it sits next to ("5 suspects", "crew of 30", "24% moisture", "the 30% threshold",
# "about 2 harvest rounds", "TDS 900 ppm") and must equal the value that quantity has in the facts. The value sets
# come from the structured facts plus the SAME binder run over the fact strings (reasons, counterfactual, advice), so
# a template always agrees with itself. Status / direction / role words must sit where the facts put them.
_SLOT_NOUNS = {"suspect": "suspect", "palm": "palm", "tree": "palm", "bunch": "bunch", "crew": "crew",
               "record": "record", "day": "day", "round": "round", "week": "week", "month": "month",
               "hour": "hour", "minute": "minute", "year": "year", "time": "time", "sensor": "sensor",
               "moisture": "moisture", "ph": "ph", "tds": "tds", "temperature": "temperature", "temp": "temperature",
               "threshold": "threshold", "baseline": "threshold", "limit": "threshold", "cutoff": "threshold",
               "confidence": "confidence", "litre": "litre", "liter": "litre", "mm": "mm", "kg": "kg"}
_METRICS = {"moisture": "soil_moisture_pct", "ph": "soil_ph", "tds": "tds_ppm", "temperature": "soil_temp_c"}
_BACK_FILLER = frozenset("is was are were be of at reads read reading level value now currently about around "
                         "approximately roughly only just count counted size total = : ~ the a an its".split())
_COMPARE = frozenset("below under above over exceeds exceed exceeding less lower higher greater more than "
                     "< > ≤ ≥ <= >=".split())
_STOP_PUNCT = frozenset(".;!?,()[]{}§")
_CLAUSE_END = frozenset(".;:!?")
_CONJ = frozenset("and or but while whereas so because nor".split())   # "pH 5.04 and moisture 24%": 5.04 is pH
_STRICT_KINDS = ("ripeness", "ganoderma_screening", "estate")      # every number must be bound to its quantity


def _slot_tokens(text: str) -> list[str]:
    t = _words_to_digits(_fold(text).lower())
    t = re.sub(r"(\d),(\d{3})\b", r"\1\2", t)
    t = re.sub(r"\bper\s*cent\b|\bpercent(?:age)?\b", " % ", t)
    t = _ID_RE.sub(" § ", t)
    return re.findall(r"\d+(?:\.\d+)?|[a-z]+(?:'[a-z]+)?|§|[<>]=?|[^\s\w]", t)


def _is_num(tok: str) -> bool:
    return tok[0].isdigit()


_SLOT_STEMS = {_stem(k): v for k, v in _SLOT_NOUNS.items()}


def _slot_of(word: str) -> str | None:
    return _SLOT_STEMS.get(_stem(word)) if word[0].isalpha() else None


def _bind(tokens: list[str]) -> list[tuple[float, str | None, str | None]]:
    """(value, unit '%'/'ppm'/None, slot or None) for every number in a token list."""
    out = []
    for i, tok in enumerate(tokens):
        if not _is_num(tok):
            continue
        j, unit = i + 1, None
        if j < len(tokens) and tokens[j] in ("%", "ppm"):
            unit, j = tokens[j], j + 1
        slot, words = None, 0
        while j < len(tokens) and words < 3:                        # forward: "5 Ganoderma suspects", "30% threshold"
            w = tokens[j]
            if w in _STOP_PUNCT or w in _CLAUSE_END or _is_num(w) or w in _COMPARE or w in _CONJ:
                break
            if w[0].isalpha() and w not in _STOPWORDS:
                slot = _slot_of(w)
                if slot:
                    if slot in _METRICS:                            # "the 30% moisture threshold" = threshold
                        nxt = next((x for x in tokens[j + 1:j + 3] if x not in _STOPWORDS), "")
                        if nxt and _slot_of(nxt) == "threshold":
                            slot = "threshold"
                    break
                words += 1
            j += 1
        if slot is None:                                            # backward: "crew of 30", "moisture is 24%"
            k, cmp = i - 1, False
            while k >= 0 and i - k <= 4:
                w = tokens[k]
                if w in _COMPARE:
                    cmp = True
                elif w in _BACK_FILLER:
                    pass
                elif _slot_of(w):
                    slot = _slot_of(w)
                    if cmp and slot in _METRICS:                    # "moisture ≥ 30%", "pH below 4.2"
                        slot = "threshold"
                    break
                else:
                    break
                k -= 1
            if slot is None and cmp:                                # "is below 30%", "> 800 ppm"
                slot = "threshold"
        out.append((float(tok), unit, slot))
    return out


def _slot_values(f: dict) -> tuple[dict[str, set[float]], dict[str, set[float]]]:
    slots: dict[str, set[float]] = {}
    units: dict[str, set[float]] = {"%": set(), "ppm": set()}

    def add(slot, v):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            slots.setdefault(slot, set()).add(float(v))

    for s in _strings({k: v for k, v in f.items() if k not in ("kind", "block", "tile")}):
        for v, unit, slot in _bind(_slot_tokens(s)):
            if slot:
                add(slot, v)
            if unit:
                units[unit].add(v)
    rd = f.get("readings") or {}
    for name, key in _METRICS.items():
        add(name, rd.get(key))
    if rd.get("soil_moisture_pct") is not None:
        units["%"].add(float(rd["soil_moisture_pct"]))
    if rd.get("tds_ppm") is not None:
        units["ppm"].add(float(rd["tds_ppm"]))
    c = f.get("confidence")
    if isinstance(c, (int, float)) and not isinstance(c, bool):
        add("confidence", c)
        add("confidence", round(c * 100, 1))
        units["%"].add(round(c * 100, 1))
    if f.get("kind") == "ganoderma_screening":
        add("suspect", f.get("suspects") or 0)
        add("palm", f.get("palm_count"))
    if f.get("kind") == "estate":
        add("crew", f.get("crew"))
        add("bunch", f.get("bunches_at_risk"))
    add("record", f.get("records"))
    return slots, units


def _bigrams(text: str) -> set[tuple[str, str]]:
    w = _TOKEN_RE.findall(_norm(text))
    return set(zip(w, w[1:]))


def _near(tokens: list[str], i: int, pred, span: int = 3) -> bool:
    """True if pred(token) holds for a token within `span` content tokens of i, inside the same clause."""
    for step in (-1, 1):
        k, seen = i + step, 0
        while 0 <= k < len(tokens) and seen < span:
            w = tokens[k]
            if w in _CLAUSE_END:
                break
            if pred(w):
                return True
            if (w[0].isalnum() or w == "§") and w not in _STOPWORDS:
                seen += 1
            k += step
    return False


def _dir_anchor(w: str) -> bool:
    return _is_num(w) or w in ("%", "ppm", "reading", "readings") or _slot_of(w) in (*_METRICS, "threshold")


def _slot_checks(text: str, f: dict) -> str | None:
    kind = f.get("kind")
    toks = _slot_tokens(text)
    slots, units = _slot_values(f)
    for v, unit, slot in _bind(toks):                                # P5-M-1 (1): number <-> quantity / unit
        if unit and not _matches(v, units[unit]):
            return f"{v:g}{unit} is not a {unit} value in the facts"
        if slot is not None:
            if not _matches(v, slots.get(slot, set())):
                return f"number {v:g} is not the {slot} in the facts"
        elif kind in _STRICT_KINDS:
            return f"number {v:g} is not tied to the quantity it has in the facts"
    low = _norm(text)
    raw = _fold(text).lower()
    tb = _bigrams(template(f))
    if kind == "soil_recommendation":
        # m-1: direction words only bound to a comparison (a reading name, a number, threshold / baseline)
        dirs = set(" ".join(_DIR_WORDS.values()).split())
        for i, w in enumerate(toks):
            if w in dirs and (i == 0 or (toks[i - 1], w) not in tb) and not _near(toks, i, _dir_anchor):
                return f"'{w}' not bound to a reading or threshold"
        # status words: "no" only in "no action"; ok / fine / within only on ok facts (or "would be OK if")
        ws = _TOKEN_RE.findall(low)
        for i, w in enumerate(ws):
            prev, nxt = (ws[i - 1] if i else ""), ws[i + 1:i + 3]
            if w == "no" and "action" not in nxt and (w, nxt[0] if nxt else "") not in tb:
                return "'no' not bound to 'no action'"
            if w in ("ok", "okay", "fine", "within") and f.get("action") not in ("ok", None) \
                    and not (w == "ok" and (prev == "be" or nxt[:1] == ["if"])) and (prev, w) not in tb:
                return f"status '{w}' contradicts action {f.get('action')}"
        # roles: the MODEL agrees / disagrees, a PERSON checks
        for m in re.finditer(r"\b(?:dis)?agree\w*", raw):
            if "model" not in re.findall(r"[a-z]+", raw[:m.start()])[-3:]:
                return "agreement not attributed to the model"
        if re.search(r"\bmodel\s+(?:\w+\s+){0,2}check", raw):
            return "model / person roles swapped"
    elif kind == "ripeness":
        lab = f.get("label")
        for m in re.finditer(r"\bready\b", low):                        # P5-M-1 (2)
            before = low[:m.start()].split()[-2:]
            if lab in ("unripe", "underripe") and not ({"not", "nearly", "almost"} & set(before)
                                                       or any(b.endswith("n't") for b in before)):
                return f"{lab} bunch called ready"
        for m in re.finditer(r"\b(?:not|no|never)\b|n't\b", low):
            if "ready" not in re.findall(r"[a-z]+", low[m.end():])[:2]:
                return "negation not bound to 'ready'"
        for m in re.finditer(r"\bshort(?:er|est)?\b", low):
            if not re.match(r"\s+(?:harvest\s+)?rounds?\b", low[m.end():]):
                return "'shorter' not bound to the round"
    elif kind == "estate":
        # m-1: each block ID belongs to the role phrase nearest to it (crew shortage / satellite flag / soil action)
        roles = {"crew": (r"\b(?:crew|short\w*|understaff\w*)", f.get("blocks_short_of_crew") or []),
                 "satellite": (r"\b(?:satellite|screening|flag\w*|ndvi|closer\s+look|sentinel)",
                               f.get("ndvi_flagged_blocks") or [])}
        for sent in _sentences(low):
            kws = [(m.start(), m.end(), r) for r, (pat, _) in roles.items() for m in re.finditer(pat, sent)]
            kws += [(a, b, "action") for a, b, _ in _action_mentions(sent)]
            if not kws:
                continue
            for m in _ID_RE.finditer(sent):
                mid = (m.start() + m.end()) / 2
                role = min(kws, key=lambda k: min(abs(mid - k[0]), abs(mid - k[1])))[2]
                if role != "action" and not any(_same_block(m.group(), b) for b in roles[role][1]):
                    return f"block {m.group().upper()} named as {role} but not in that fact"
    return None


def guard(text: str, f: dict) -> str | None:
    """Return None if the reply passes the numeric/action/ID guard, else the rejection reason."""
    if any(unicodedata.category(ch) == "Cf" for ch in text or ""):
        return "invisible format characters"                      # P5-m-2: zero-width / BOM / joiners
    if not text or not text.strip():
        return "empty"
    if len(text.split()) > 90:
        return "too long"
    text = unicodedata.normalize("NFKC", text)
    if "?" in text:
        return "question"                                         # "Irrigate DEMO-A1? No." (M-1)
    folded = _fold(text)
    if any(ord(ch) > 127 and unicodedata.category(ch)[0] in "LM" for ch in folded):
        return "non-ASCII letters (other language or look-alike characters)"      # P4-M-1 (3)
    facts = _fact_numbers(f, set())
    for n in _text_numbers(text):
        if not _matches(n, facts):
            return f"number {n:g} not in facts"
    known = _fact_ids(f)
    for i in _ID_RE.findall(text):                                # M-1 (4): no invented block / rule IDs
        if not any(_same_block(i, k) for k in known):
            return f"id {i} not in facts"
    for i in _PREFIX_ID_RE.findall(text):                         # P3-M-1 (4): "estate DEMO-B"
        if not any(k.startswith(i.upper()) for k in known):
            return f"id {i} not in facts"
    low = _norm(text)
    sents = _sentences(low)
    if any(re.fullmatch(r"\s*(?:no|nope|not|not really|never|none)\s*", s) for s in sents):
        return "bare negation"
    why = _fact_checks(low, f) or _allowlist_check(text, f) or _structural_p4(low, f) or _slot_checks(text, f)
    if why:
        return why
    if f.get("kind") == "ripeness":
        named = {c for c in _RIPENESS if re.search(rf"\b{c}\b", low)}
        if named - {f.get("label")}:
            return f"ripeness class {sorted(named - {f.get('label')})} not in facts"
        if f.get("label") and f["label"] not in named:
            return "ripeness class missing"
        for s in sents:                                           # "not ripe", "isn't ripe", "never ripe"
            if re.search(rf"(?:\bnot|\bnever|\bno|n't)(?:\s+\w+){{0,2}}\s+(?:{'|'.join(_RIPENESS)})\b", s):
                return "ripeness class negated"
        allowed: set = set()                                      # M-1 (3): a ripeness summary names no soil action
    elif f.get("kind") == "estate":
        allowed = {a["action"] for a in f.get("soil_actions", [])}
    else:
        allowed = {f.get("action")}
    rv = f.get("review") or {}
    if rv.get("override_action"):
        allowed.add(rv["override_action"])
    allowed |= _actions_in(template(f))                           # what our own template says is never "extra"
    found = _actions_in(text)
    extra = found - allowed
    if extra:
        return f"action {sorted(extra)} not in facts"
    if f.get("kind") == "estate":
        return _estate_pairs_ok(text, f)
    if f.get("kind") == "soil_recommendation" and f.get("action") in ("irrigate", "drain", "lime", "fertilise", "skip_fertiliser"):
        if f["action"] not in found:
            return "action missing"
    return None


# ---------------------------------------------------------------- LLM call (overall deadline, off the DB lock)
def request_body(s: dict, facts: dict) -> dict:
    return {"model": s["model"], "stream": False, "temperature": s["temperature"], "top_p": s["top_p"],
            "max_tokens": s["max_tokens"],
            "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                         {"role": "user", "content": json.dumps(facts, ensure_ascii=False)}]}


def _error_code(raw: bytes, status: int) -> str:
    """Grafilab's own error code from the JSON body. P4-m-1: a 401/403/404 WITHOUT that code (e.g. a CDN/WAF HTML
    page, or a wrong base URL) is reported as plain http_<status>, never as Grafilab's billing/key/model error."""
    try:
        e = json.loads(raw or b"{}").get("error") or {}
        code = e.get("code") or e.get("type") if isinstance(e, dict) else None
    except (ValueError, AttributeError):
        code = None
    return str(code or {429: "insufficient_quota", 500: "server_error"}.get(status, f"http_{status}"))[:60]


# ---------------------------------------------------------------- P4-m-1: transport hardening
USER_AGENT = f"SawitSense/{APP_VERSION}"         # not Python-urllib (blocked by some CDNs / WAFs)


class RedirectRefused(urllib.error.URLError):
    """A redirect from the LLM endpoint is never followed (urllib would re-send the Bearer key to the new host)."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RedirectRefused(f"redirect {code} refused")


_OPENER = urllib.request.build_opener(_NoRedirect)


def base_url_ok(base: str) -> bool:
    """HTTPS only; plain http is allowed for localhost / 127.0.0.1 (tests, local fakes)."""
    from urllib.parse import urlsplit
    u = urlsplit(base or "")
    return u.scheme == "https" and bool(u.hostname) or (u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1"))


def _http_call(s: dict, facts: dict, box: dict, deadline: float | None = None) -> None:
    """One chat completion (+ at most one retry on a 500). Fills box with text, or error/http/request_id."""
    deadline = deadline or (time.monotonic() + s["timeout"])
    body = json.dumps(request_body(s, facts)).encode()
    for attempt in (1, 2):
        req = urllib.request.Request(f"{s['base']}/chat/completions", data=body, method="POST",
                                     headers={"Content-Type": "application/json", "User-Agent": USER_AGENT,
                                              "Authorization": f"Bearer {s['key']}"})
        try:
            left = max(0.1, deadline - time.monotonic())
            with _OPENER.open(req, timeout=min(s["timeout"], left)) as r:
                box["request_id"] = r.headers.get("X-Request-Id")
                data = json.loads(r.read(200_000))
            ch = (data.get("choices") or [{}])[0]
            content = (ch.get("message") or {}).get("content")
            text = content.strip() if isinstance(content, str) else ""
            if not text:                    # reasoning models: reasoning_content only / finish_reason "length"
                box["empty"] = ch.get("finish_reason") or "empty"
            else:
                box["text"] = text
            return
        except urllib.error.HTTPError as e:
            box["http"] = e.code
            box["request_id"] = e.headers.get("X-Request-Id") if e.headers else None
            try:
                raw = e.read(20_000)
            except Exception:  # noqa: BLE001
                raw = b""
            box["error"] = _error_code(raw, e.code)
            retry_ok = (e.headers.get("x-should-retry") or "").lower() != "false" if e.headers else True
            if e.code >= 500 and attempt == 1 and retry_ok and deadline - time.monotonic() > 0.5:
                box["retried"] = True
                box.pop("error", None)
                box.pop("http", None)
                continue
            return
        except Exception as e:  # noqa: BLE001 — any failure means "use the template"
            box["error"] = type(e).__name__   # never log the key or the request headers
            return


def _llm(facts: dict) -> tuple[str | None, str]:
    s = settings()
    if not base_url_ok(s["base"]):                  # P4-m-1: never send the key over plain http / to a bad URL
        _state["last_error"] = "base_url_not_https"
        log.warning("SAWIT_LLM_BASE_URL is not https (http only for localhost); template used, nothing sent")
        return None, "error:base_url_not_https"
    deadline = time.monotonic() + s["timeout"]
    now = time.monotonic()
    if not _call_lock.acquire(timeout=max(0.0, min(1.0, deadline - now))):
        return None, "busy"
    try:
        _inflight[:] = [t for t in _inflight if t.is_alive()]
        if _inflight:                       # m-2: a timed-out call is still running → still "one at a time"
            return None, "busy"
        now = time.monotonic()
        while _recent and now - _recent[0] > 60:
            _recent.popleft()
        if len(_recent) >= RATE_PER_MIN:
            return None, "rate-limited"
        if now < _state["credits_until"]:   # 429 earlier: out of balance → do not call (D87)
            return None, "credits"
        _recent.append(now)
        STATS["llm_calls"] += 1
        box: dict = {}
        t = threading.Thread(target=_http_call, args=(s, facts, box, deadline), daemon=True)
        t.start()
        t.join(max(0.0, deadline - time.monotonic()))     # overall deadline, whatever the socket does
        if t.is_alive():
            _inflight.append(t)
            STATS["timeouts"] += 1
            log.warning("LLM summary timed out after %.1fs; template used", s["timeout"])
            return None, "timeout"
        if box.get("retried"):
            STATS["retries"] += 1
        if "error" in box:
            STATS["errors"] += 1
            _state["last_error"] = box["error"]
            _state["last_request_id"] = box.get("request_id")
            log.warning("LLM summary failed (HTTP %s %s, X-Request-Id %s); template used",
                        box.get("http"), box["error"], box.get("request_id"))
            if box.get("http") == 429:      # Grafilab: insufficient balance, not throttling → no retry, back off
                STATS["out_of_credits"] += 1
                _state["credits_until"] = time.monotonic() + CREDITS_BACKOFF_S
                return None, "credits"
            return None, f"error:{box['error']}"
        if "empty" in box:
            STATS["empty"] += 1
            log.info("LLM reply had no content (%s, X-Request-Id %s); template used", box["empty"], box.get("request_id"))
            return None, f"empty:{box['empty']}"
        _state["last_error"] = None
        return box.get("text"), "ok"
    finally:
        _call_lock.release()


def _key(model: str, facts: dict) -> str:
    return hashlib.sha256(f"{model}|{PROMPT_VERSION}|{db.dumps(facts)}".encode()).hexdigest()


def summarise(facts: dict, use_llm: bool = True) -> dict:
    """Template always; LLM phrasing when enabled, cached, within the deadline and guard-approved."""
    tmpl = template(facts)
    res = {"text": tmpl, "source": "template", "template": tmpl, "status": "disabled", "cached": False}
    if use_llm and enabled():
        model = settings()["model"]
        k = _key(model, facts)
        hit = db.q("SELECT text, source FROM summaries WHERE key=?", (k,))
        if not hit and k in _rejected:                    # P3-m-2: same facts were already rejected → no new call
            res["status"] = "guard-rejected:cached"
        elif hit:
            STATS["cache_hits"] += 1
            res.update(text=hit[0]["text"], source=hit[0]["source"], status="cached", cached=True)
        else:
            text, st = _llm(facts)
            res["status"] = st
            if text is not None:
                why = guard(text, facts)
                if why:
                    STATS["guard_rejected"] += 1
                    log.info("LLM reply rejected by guard (%s); template used", why)
                    res["status"] = f"guard-rejected:{why}"
                    _rejected[k] = True
                    while len(_rejected) > 500:
                        _rejected.pop(next(iter(_rejected)))
                else:
                    STATS["llm_ok"] += 1
                    res.update(text=text, source=f"llm:{model}")
                    db.x("INSERT OR REPLACE INTO summaries(key, source, text, created_at) VALUES(?,?,?,?)",
                         (k, res["source"], text, db.now()))
    res["summary_sha256"] = hashlib.sha256(res["text"].encode()).hexdigest()
    return res

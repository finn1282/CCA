"""Plain-language summaries (D70c, SW-P11): English templates, optionally re-phrased by an LLM.

- Client: OpenAI-compatible chat completions over stdlib urllib (no SDK). Configured by env vars
  SAWIT_LLM_BASE_URL, SAWIT_LLM_MODEL, SAWIT_LLM_API_KEY (+ _TIMEOUT_S, _MAX_TOKENS). Enabled only
  when all three are set; otherwise every summary is the template.
- The LLM only phrases facts already produced by the rules/models; it never decides. A
  numeric/action guard (S-33) discards any reply that adds a number, changes or negates the action,
  or names another action/ripeness class; the template is used instead.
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
import urllib.error
import urllib.request
from collections import deque

from . import db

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
STATS = {"llm_calls": 0, "llm_ok": 0, "guard_rejected": 0, "timeouts": 0, "errors": 0, "cache_hits": 0}


# ---------------------------------------------------------------- config
def settings() -> dict:
    return {"base": os.getenv("SAWIT_LLM_BASE_URL", "").strip().rstrip("/"),
            "model": os.getenv("SAWIT_LLM_MODEL", "").strip(),
            "key": os.getenv("SAWIT_LLM_API_KEY", "").strip(),
            "timeout": float(os.getenv("SAWIT_LLM_TIMEOUT_S", "6") or 6),
            "max_tokens": int(os.getenv("SAWIT_LLM_MAX_TOKENS", "160") or 160)}


def enabled() -> bool:
    s = settings()
    return bool(s["base"] and s["model"] and s["key"])


def status() -> dict:
    s = settings()
    calls = STATS["llm_calls"] or 1
    return {"enabled": enabled(), "model": s["model"] or None, "prompt_version": PROMPT_VERSION,
            "label": "AI-PHRASED" if enabled() else "TEMPLATE", **STATS,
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
        t = f"Block {block}: a person {f.get('decision') or 'reviewed'} the {f.get('original') or 'earlier'} result"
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
    return {"kind": "estate",
            "soil_actions": [{"block": s["block_id"], "action": s["recommendation"]["action"]} for s in soil
                             if s["recommendation"]["action"] != "ok"],
            "crew": plan.get("crew"), "blocks_short_of_crew": [b["block_id"] for b in blocks],
            "bunches_at_risk": sum(b.get("bunches_at_risk", 0) for b in blocks),
            "ndvi_flagged_blocks": [x["block_id"] for x in flagged],
            "chain_ok": chain.get("ok"), "records": chain.get("checked"), "simulated": True}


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
    parts.append(f"Evidence chain {'intact' if f['chain_ok'] else 'BROKEN'} ({f['records']} records).")
    parts.append("Estate figures are simulated.")
    return " ".join(parts)


# ---------------------------------------------------------------- guard (S-33, PASS_D70_P1 M-1)
_NUM_WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve "
                                         "thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
_NUM_WORDS.update({"thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
                   "hundred": 100, "thousand": 1000, "half": 0.5, "quarter": 0.25, "twice": 2, "thrice": 3,
                   "double": 2, "triple": 3, "dozen": 12, "dozens": 12, "couple": 2, "pair": 2})
_NUM_RE = re.compile(r"(?<![A-Za-z])-?\d+(?:[.,]\d+)?")
_ID_RE = re.compile(r"\b[A-Z]+-?[A-Z]?\d+\b")
# negation anywhere in the same sentence as an action stem (M-1 (1)); "n't" covers isn't/don't/doesn't …
_NEG = re.compile(r"\b(?:not|no|never|none|nor|neither|nothing|\w+n't|avoid\w*|skip\w*|hold(?:ing)?\s+off|"
                  r"withh[eo]ld\w*|without|stop\w*|cancel\w*|unnecessary|unneeded|needless|postpone\w*|delay\w*|"
                  r"instead|rather\s+than)\b")
# action → stems that name it (synonyms included, M-1 (5)); fertilise + negation = skip_fertiliser
_ACTION_STEMS = {"irrigate": r"irrigat\w*|water(?:ing)?\s+(?:the\s+)?(?:block|palms|soil)|sprinkl\w*",
                 "drain": r"drain\w*",
                 "lime": r"lim(?:e|ed|es|ing)\b|dolomit\w*|calcium\s+carbonate|gml\b|ground\s+magnesium",
                 "fertilise": r"fertili[sz]\w*|manur\w*|npk\b|urea\b|potash\w*|compost\w*|mop\b|muriate|"
                              r"ammonium|phosphat\w*|nitrogen|top[-\s]?dress\w*"}
# phrases that mention a word stem without naming an action (template wording)
_NOT_ACTION = re.compile(r"fertili[sz]er\s+(?:model|thresholds?)|drainage\s+model")
_RIPENESS = ("unripe", "underripe", "ripe", "overripe")
_SENT_SPLIT = re.compile(r"[.!;:](?:\s+|$)|\n|\s[-\u2013\u2014]\s")


def _norm(text: str) -> str:
    low = text.lower().replace("\u2019", "'")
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
        for m in _NUM_RE.findall(_ID_RE.sub(" ", obj)):
            acc.add(float(m.replace(",", ".")))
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
    nums += [float(_NUM_WORDS[w]) for w in re.findall(r"[a-z]+", t.lower()) if w in _NUM_WORDS and w != "one"]
    return nums


def _matches(n: float, facts: set[float]) -> bool:
    return any(abs(n - f) <= 0.051 or (abs(f) >= 1 and round(f) == n) for f in facts)


def _fact_ids(f: dict) -> set[str]:
    ids = set(_ID_RE.findall(json.dumps(f, ensure_ascii=False)))
    return ids | {i.split("-", 1)[1] for i in ids if "-" in i}       # "B1" may stand for "DEMO-B1"


def _same_block(a: str, b: str) -> bool:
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


def guard(text: str, f: dict) -> str | None:
    """Return None if the reply passes the numeric/action/ID guard, else the rejection reason."""
    if not text or not text.strip():
        return "empty"
    if len(text.split()) > 90:
        return "too long"
    if "?" in text:
        return "question"                                         # "Irrigate DEMO-A1? No." (M-1)
    facts = _fact_numbers(f, set())
    for n in _text_numbers(text):
        if not _matches(n, facts):
            return f"number {n:g} not in facts"
    known = _fact_ids(f)
    for i in _ID_RE.findall(text):                                # M-1 (4): no invented block / rule IDs
        if not any(_same_block(i, k) for k in known):
            return f"id {i} not in facts"
    low = _norm(text)
    sents = _sentences(low)
    if any(re.fullmatch(r"\s*(?:no|nope|not really|never|none)\s*", s) for s in sents):
        return "bare negation"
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
def _http_call(s: dict, facts: dict, box: dict) -> None:
    body = json.dumps({"model": s["model"], "temperature": 0.2, "max_tokens": s["max_tokens"],
                       "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                                    {"role": "user", "content": json.dumps(facts, ensure_ascii=False)}]}).encode()
    req = urllib.request.Request(f"{s['base']}/chat/completions", data=body, method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {s['key']}"})
    try:
        with urllib.request.urlopen(req, timeout=s["timeout"]) as r:
            data = json.loads(r.read(200_000))
        box["text"] = str(data["choices"][0]["message"]["content"]).strip()
    except Exception as e:  # noqa: BLE001 — any failure means "use the template"
        box["error"] = type(e).__name__   # never log the key or the request headers


def _llm(facts: dict) -> tuple[str | None, str]:
    s = settings()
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
        _recent.append(now)
        STATS["llm_calls"] += 1
        box: dict = {}
        t = threading.Thread(target=_http_call, args=(s, facts, box), daemon=True)
        t.start()
        t.join(max(0.0, deadline - time.monotonic()))     # overall deadline, whatever the socket does
        if t.is_alive():
            _inflight.append(t)
            STATS["timeouts"] += 1
            log.warning("LLM summary timed out after %.1fs; template used", s["timeout"])
            return None, "timeout"
        if "error" in box:
            STATS["errors"] += 1
            log.warning("LLM summary failed (%s); template used", box["error"])
            return None, f"error:{box['error']}"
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
        if hit:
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
                else:
                    STATS["llm_ok"] += 1
                    res.update(text=text, source=f"llm:{model}")
                    db.x("INSERT OR REPLACE INTO summaries(key, source, text, created_at) VALUES(?,?,?,?)",
                         (k, res["source"], text, db.now()))
    res["summary_sha256"] = hashlib.sha256(res["text"].encode()).hexdigest()
    return res

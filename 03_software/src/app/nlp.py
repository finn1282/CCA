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
- The LLM only phrases facts already produced by the rules/models; it never decides and never sees a value.
  PLACEHOLDER-LOCKED PHRASING (D97, tightened by D98): every template is built from self-contained fact phrases;
  facts that belong together are ONE fact (an estate role with all its blocks and their counts, e.g. "Crew of 30
  is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk)"; an action with its human review;
  the drone counts with the next step; "Reason: …" with its reasons). A few words are allowed only right before
  one token ("needs" before an unreviewed soil action, "graded" before the ripeness grade). The LLM gets the template with each fact
  replaced by an opaque token ⟦F1⟧, ⟦F2⟧ … plus a short hint per token, never the values, and may only reword the
  connecting text. check() first normalises layout (markdown bullets / bold / headers, one known preamble, a
  leading "Please", line breaks, en / em dashes) and then accepts a reply only if every token appears exactly once,
  unchanged and IN TEMPLATE ORDER (D98: no reordering), every full stop the template puts between two tokens is
  kept (D99: no ";", ",", ":", "(", "and", "plus", "with" … can continue an open fact with the next one), no unknown
  token appears, and the text outside the tokens is
  plain ASCII made only of the audited CONNECTIVES (articles, present-tense linking verbs, place prepositions,
  additive conjunctions; no causal, inferential, negating, contrastive, limiting or role words), LEAD_IN words only
  before the first token and only those of the summary's kind (D99: "drone"/"tile" only on drone summaries, "block"/
  "from" only on record summaries, "bunch" only on ripeness; "summary"/"update" only as the opening label), "needs" only right before an unreviewed soil action, and plain punctuation: no digits,
  IDs or Unicode format characters (Cf), within length bounds. Only then does fill() put the real values into the
  normalised text, which is what is shown. Any failure → the template (source "template"). The LLM cannot write,
  move or re-link a fact: it can only choose neutral words between whole facts that stay in the template's order.
- D104 (change list #1, within the D103 limits): a few label words leave the tokens only as FIXED TEMPLATE TEXT
  ("Reason: ⟦F3⟧", "Would be OK if ⟦F4⟧", "Soil actions: ⟦F1⟧", "Satellite screening flags ⟦F3⟧"): shown to the
  model so it sees the grammar, required verbatim right before their token (first letter's case only), and the shown
  label is the template's. Per fact, only listed words may stand right before it (Fact.before: an instruction only
  after "needs to", an advice / review flag / next step / chain status after punctuation only, P9-m-2), "note" once
  and "also" twice per reply, no repeated 3-word filler, no facts run together, no ellipsis as a full stop (P9-m-1).
  "here" / "there" / "note" are no longer general connectives. The first letter of a value follows its place in the
  sentence (case only, never an ID / acronym / status word). Cut-off replies (finish_reason "length") are never
  checked; reasoning_effort "minimal" by default (the estate "⟦F3⟧ missing" on Azure was a reasoning cut-off).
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
from dataclasses import dataclass, field

from . import db
from .config import APP_VERSION

log = logging.getLogger("sawitsense.nlp")
PROMPT_VERSION = "p4-d104"             # D104 labels / per-fact words / effort; D99 (P8-m-2): bump on every prompt/check change → new cache keys and a
                                       # checkable version (/api/v1/models → nlp.prompt_version, /api/v1/meta).
                                       # p1 = D70 free text, p2-tokens = D97, p3-d99 = D98 order + D99 full stops,
                                       # p4-d104 = D104 fixed labels outside the tokens, words allowed per fact
SYSTEM_PROMPT = (
    "You polish a short status message for an oil palm estate supervisor so it reads like a short note from a "
    "colleague. The message contains placeholders written like \u27e6F1\u27e7. Each placeholder stands for a fixed "
    "fact that is filled in later; the JSON field 'placeholders' says what each one is ('is'), what kind of phrase it "
    "is ('form'), its fixed words if any ('fixed_words') and which plain words may stand before it ('words_before', "
    "placed before its fixed words if it has any; an empty list means only punctuation). Rules: keep EVERY placeholder exactly once, written exactly as given, in the order given; do not "
    "change, split, translate or invent placeholders. Some placeholders have fixed words right before them in the "
    "message (such as 'Reason:', 'Would be OK if', 'Soil actions:', 'Satellite screening flags'): keep those words "
    "exactly and directly before their placeholder, with nothing between them; you may only change the case of their "
    "first letter. You may "
    "only reword the plain words between placeholders, using only these connecting words: {words} (and, before the "
    "first placeholder only: {lead}), and before each placeholder only its 'words_before'. Never write numbers, "
    "names, IDs, actions, conditions, negations, judgements or any other word of your own, and do not start "
    "sentences with filler such as 'Here is' or 'This is'. Most sentences need no added words; never repeat the "
    "same connecting words in two sentences; use 'note' at most once and 'also' at most twice. Wherever the message has a full stop between two "
    "placeholders, keep a full stop there: never join those sentences with a comma, semicolon, colon, dash, bracket, "
    "ellipsis or connecting word. If a sentence already reads well, leave it as it is. Reply with the message only, "
    "at most 60 words.")
# D104: reasoning budget. Gemini flash models spent ~1,400 hidden reasoning tokens on one summary (live test 16 Dec:
# cut off at 1500 → template; the estate brief's "⟦F3⟧ missing" on Azure was such a cut-off). With
# reasoning_effort "minimal" the same prompt took ~30 tokens and 1.6-2 s. Set SAWIT_LLM_REASONING_EFFORT=off to not
# send the field; a provider that refuses it (HTTP 400) is retried once without it, and then never sent again.
DEFAULT_REASONING_EFFORT = "minimal"

_call_lock = threading.Lock()          # one LLM call at a time (NOT db._lock)
_recent: deque[float] = deque()        # timestamps of recent calls (rate cap), changed under _call_lock
_inflight: list[threading.Thread] = []  # HTTP threads still alive after a timeout (m-2)
RATE_PER_MIN = 30
CREDITS_BACKOFF_S = 600                # after a 429 (Grafilab: insufficient balance) do not call again for 10 min
DEFAULT_BASE_URL = "https://llm.grafilab.ai/v1"       # D87 (confirmed from docs.grafilab.ai)
DEFAULT_MODEL = "gemini/gemini-3.6-flash"             # D88 (stakeholder's console sample)
_state = {"credits_until": 0.0, "last_error": None, "last_request_id": None, "effort_refused": False}
_rejected: dict[str, bool] = {}        # keys whose LLM reply the guard rejected (P3-m-2: do not re-ask)
STATS = {"llm_calls": 0, "llm_ok": 0, "guard_rejected": 0, "timeouts": 0, "errors": 0, "cache_hits": 0,
         "empty": 0, "retries": 0, "out_of_credits": 0}


# ---------------------------------------------------------------- config
def _env(name: str, default: str) -> str:
    return (os.getenv(name) or "").strip() or default          # an empty App Setting / .env line = the default


def settings() -> dict:
    # temperature: low on purpose (D88). The console sample uses 1.0, but our model only re-phrases facts the
    # rules/models already decided and the guard rejects any drift, so a creative temperature only raises the
    # rejection rate. max_tokens 1500 / timeout 12 s (D102, change list #2; was 400 / 6 s): Gemini "flash" models
    # spend the output budget on hidden reasoning up to ≈ max_tokens − 30, so at 400 the reply was cut off
    # (finish_reason "length") and every summary fell back to the template; at 1200–2500 replies came back whole in
    # 6–11 s. A reply is still capped at ~60 words by the prompt and by the guard's word bound.
    return {"base": _env("SAWIT_LLM_BASE_URL", DEFAULT_BASE_URL).rstrip("/"),
            "model": _env("SAWIT_LLM_MODEL", DEFAULT_MODEL),
            "key": (os.getenv("SAWIT_LLM_API_KEY") or "").strip(),
            "timeout": float(_env("SAWIT_LLM_TIMEOUT_S", "12")),
            "max_tokens": int(_env("SAWIT_LLM_MAX_TOKENS", "1500")),
            "temperature": float(_env("SAWIT_LLM_TEMPERATURE", "0.2")),
            "top_p": float(_env("SAWIT_LLM_TOP_P", "0.95")),
            "reasoning_effort": _env("SAWIT_LLM_REASONING_EFFORT", DEFAULT_REASONING_EFFORT).lower()}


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
            "reasoning_effort_sent": on and _send_effort(s),   # P10a-m-2: false once the provider refused the field
            "guard_rejection_rate": round(STATS["guard_rejected"] / calls, 3) if STATS["llm_calls"] else None}


# ---------------------------------------------------------------- facts + templates
ACTION_TEXT = {"ok": "no action needed", "irrigate": "irrigate", "drain": "improve drainage", "lime": "apply lime",
               "fertilise": "apply fertiliser", "skip_fertiliser": "skip the planned fertiliser", "watch": "keep watching",
               "calibrate": "TDS sensor calibrated"}


# D98 (4) / P7-m-1: "needs" is allowed ONLY right before the recommended-action token of an unreviewed soil
# recommendation whose action is a real task ("Block ⟦F1⟧ needs to ⟦F2⟧" = what the template already says). It is
# rejected before "no action needed", a reviewed / overridden action, the calibration note ("needs to TDS sensor
# calibrated" would claim it is still to do), a reason, a counterfactual, a cross-check, a status or any estate fact,
# so it can never attach "necessity" to another fact.
NEEDS_LEAD = frozenset({"needs"})
# "graded" only right before the ripeness-grade token: it can only call the grade a grade (it cannot label an
# advice, a review flag or a status as "graded …", P7 A10). The human review travels inside that token.
GRADED_LEAD = frozenset({"graded"})
_NEEDS_OK = frozenset({"irrigate", "drain", "lime", "fertilise", "skip_fertiliser", "watch"})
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


@dataclass(frozen=True)
class Fact:
    """One fact inside a template (D97). In the template it is its text; in the LLM prompt it is an opaque token
    ⟦Fn⟧ that the model must copy unchanged. Each fact is a self-contained phrase (a count WITH its noun, a block
    WITH its role, a reading WITH its threshold), so moving it around cannot change what it says.
    D98: the reply must keep every token in template order, so no fact can be moved next to another one.
    D104 (change list #1, D103 limits): `label` = fixed template words that belong to the fact but are shown to the
    model OUTSIDE the token ("Reason: ⟦F3⟧", "Would be OK if ⟦F4⟧", "Soil actions: ⟦F1⟧"), so it can see the grammar;
    the reply must carry the label exactly, directly before the token (only its first letter may change case, to fit
    the sentence), so a label is always template text, never model text. `before` = if set, the ONLY words allowed
    in the gap right before this fact (plus `lead`), instead of the general connectives: an instruction can follow
    only "needs to", an advice / next step nothing at all, a remark "also / note / that / the" (P9-m-2: no "Note:" /
    "Also," before an action). `form` tells the model what kind of phrase the token is (never its value)."""
    text: str
    hint: str                 # what the token stands for, shown to the LLM instead of the value
    lead: frozenset = frozenset()   # extra words allowed ONLY in the gap right before this token (D98 (4): "needs")
    label: str = ""                 # D104: fixed template words right before the token (shown, must be kept)
    before: frozenset | None = None  # D104: if set, the only words allowed right before the token (+ lead)
    form: str = ""                  # D104: grammatical form of the token, for the prompt


# D104: what may stand right before a fact (on top of punctuation). Fewer words = safer; every set is a subset of the
# audited CONNECTIVES (+ the fact's own lead word), so nothing new is allowed, only taken away per position.
ACTION_BEFORE = frozenset({"to"})                       # "Block ⟦F1⟧ needs to ⟦irrigate⟧" (needs = lead)
STEP_BEFORE = frozenset()                               # advice / review flag / next step / review: punctuation only
REMARK_BEFORE = frozenset({"also", "the"})                  # "Also, the ⟦estate figures are simulated⟧"
CHECK_BEFORE = frozenset({"also", "note", "that", "the"})    # "Note that the ⟦fertiliser model disagrees …⟧"
WORD_MAX = {"note": 1, "also": 2}                            # D104: per reply ("Also note that the …" ×3 live)
CHAIN_BEFORE = frozenset()                              # "Evidence chain intact." ("Plus evidence chain …" = filler)
CAVEAT_BEFORE = frozenset({"also", "note"})             # "Note: ⟦This is screening, not diagnosis⟧"
GRADE_BEFORE = frozenset({"the", "a", "this", "its", "bunch", "is"})   # "the bunch is graded ⟦unripe⟧"
REASON_BEFORE = frozenset()                             # "⟦F2⟧. Reason: ⟦F3⟧" (the label only)
COND_BEFORE = frozenset({"it"})                         # "It would be OK if ⟦pH ≥ 4.2⟧"
FLAGS_BEFORE = frozenset({"also", "the"})               # "Also, the satellite screening flags ⟦…⟧"
_CF_LABEL = "Would be OK if "                           # rules.py builds every non-OK counterfactual with it


def _join(items: list[str]) -> str:
    """'A', 'A and B', 'A, B and C': a list closed with 'and' inside its fact, so nothing outside can extend it."""
    items = [str(x) for x in items]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _review_note(f: dict, kind: str) -> str:
    """D98 (3) / P7-M-2: the human review travels INSIDE the fact it reviewed, so no connective can separate the
    overridden result from the human decision ("… ; the result is ⟦no action needed⟧")."""
    rv = f.get("review")
    if not rv:
        return ""
    o = rv.get("override_action")
    if o:
        o = ACTION_TEXT.get(o, o) if kind == "soil_recommendation" else o
        return f" (reviewed: a person overrode this to {o})"
    did = _PAST.get(rv.get("decision"))
    return f" (reviewed: a person {did} this)" if did else " (reviewed by a person)"


def _parts_record(f: dict) -> list:
    kind = f.get("kind")
    blk = Fact(f.get("block") or "unknown block", "block ID", form="a block name")
    rv = _review_note(f, kind)
    p: list = []
    if kind == "soil_recommendation":
        act = f.get("action") or "ok"
        task = act in _NEEDS_OK and not rv
        p += ["Block ", blk, ": ", Fact(ACTION_TEXT.get(act, act) + rv, "recommended action (with any human review)",
                                        lead=NEEDS_LEAD if task else frozenset(),
                                        before=ACTION_BEFORE if task else STEP_BEFORE,
                                        form="an instruction (verb phrase); reads well after 'needs to'" if task
                                        else "a short result phrase; put it after a colon or a dash"), "."]
        rs = [r for r in (f.get("reasons") or []) if r]
        if rs and act != "ok":                    # D98 (2) / D104: the label is fixed template text before the token
            p += [" ", Fact("; ".join(rs), "reason(s): reading against its threshold",
                            label="Reasons: " if len(rs) > 1 else "Reason: ", before=REASON_BEFORE,
                            form="the reading(s) against threshold(s); keep the fixed label right before it"), "."]
        cf = f.get("counterfactual")
        if cf and act != "ok":
            if cf.startswith(_CF_LABEL) and len(cf) > len(_CF_LABEL):
                p += [" ", Fact(cf[len(_CF_LABEL):], "what would change the result", label=_CF_LABEL,
                                before=COND_BEFORE, form="a condition (reading and threshold) completing the fixed "
                                "words 'Would be OK if'; 'It would be OK if' is fine"), "."]
            else:
                p += [" ", Fact(cf, "what would change the result", before=STEP_BEFORE, form="a full sentence"), "."]
        if f.get("model_agrees") is False:
            p += [" The ", Fact("fertiliser model disagrees, so a person should check it", "model cross-check",
                                before=CHECK_BEFORE, form="a clause that reads as a sentence after 'The'"), "."]
        if f.get("simulated"):
            p += [" ", Fact("Fertiliser thresholds are simulated", "data status", before=REMARK_BEFORE,
                            form="a full sentence"), "."]
    elif kind == "ripeness":
        p += ["Block ", blk, ": bunch graded ", Fact(f"{f.get('label')}{rv}", "ripeness grade (with any human review)",
                                                     lead=GRADED_LEAD, before=GRADE_BEFORE,
                                                     form="a ripeness grade (adjective); reads after 'graded'"), "."]
        if f.get("advice"):
            p += [" ", Fact(f["advice"], "harvest advice", before=STEP_BEFORE, form="a full sentence"), "."]
        if f.get("needs_review"):
            p += [" ", Fact("Low confidence, send to a grader", "review flag", before=STEP_BEFORE,
                            form="a full sentence"), "."]
        p += [" The ", Fact("harvest schedule is simulated", "data status", before=REMARK_BEFORE,
                            form="a clause that reads as a sentence after 'The'"), "."]
    elif kind == "ganoderma_screening":
        n = f.get("suspects") or 0
        # D98 (3): count, suspects and the next step are ONE fact, so the next step cannot be tied to another count
        nxt = (f"send {'it' if n == 1 else 'them'} for a ground check" if n
               else "so no palm needs a ground check from this tile")
        p += ["Drone tile for block ", blk, ": ",
              Fact(f"{f.get('palm_count')} palms counted, {n} Ganoderma suspect{'s' if n != 1 else ''}"
                   f"{': ' if n else ', '}{nxt}{rv}", "palm count, suspect count and next step", before=STEP_BEFORE,
                   form="counts and the next step; put it after a colon or a dash"), "."]
        if n:
            p += [" ", Fact("This is screening, not diagnosis", "caveat", before=CAVEAT_BEFORE,
                            form="a full sentence"), "."]
        p += [" The ", Fact("tile is a survey image shown for illustration", "data status", before=REMARK_BEFORE,
                            form="a clause that reads as a sentence after 'The'"), "."]
    elif kind == "review":
        did = _PAST.get(f.get("decision"), "reviewed")                  # P3-m-5: "a person overrode …"
        chg = f", changing it to {f['override_action']}" if f.get("override_action") else ""
        p += ["Block ", blk, ": ", Fact(f"a person {did} the {f.get('original') or 'earlier'} result{chg}{rv}",
                                        "review decision and change", before=STEP_BEFORE,
                                        form="a clause starting 'a person …'; put it after a colon or a dash"), "."]
    else:
        p += ["Block ", blk, ": ", Fact(str(f.get("action") or kind) + rv, "result", before=STEP_BEFORE,
                                        form="a short result phrase; put it after a colon or a dash"), "."]
    return p


def _parts_estate(f: dict) -> list:
    p: list = []
    if f["soil_actions"]:
        # D98 (3) / P7-M-1: every block with its action = ONE fact; D104: the heading is its fixed label
        items = [f"{a['block']} {ACTION_TEXT.get(a['action'], a['action'])}" for a in f["soil_actions"]]
        p += [Fact(_join(items), "soil actions, each block with its action", label="Soil actions: ",
                   form="a list of blocks, each with its action; keep the fixed label 'Soil actions:' before it"), "."]
    else:
        p += [Fact("No soil action needed on the monitored blocks", "soil status", form="a full sentence"), "."]
    if f["blocks_short_of_crew"]:
        # D98 (3) / P7-M-1: crew size + every short block + its bunches at risk = ONE fact
        per = f.get("crew_short") or []
        if per and all(isinstance(x.get("bunches_at_risk"), int) for x in per):
            lst = _join([f"{x['block']} ({x['bunches_at_risk']} bunches at risk)" for x in per])
            txt = f"Crew of {f['crew']} is short on {lst}"
        else:
            txt = (f"Crew of {f['crew']} is short on {_join(f['blocks_short_of_crew'])}, "
                   f"with {f['bunches_at_risk']} bunches at risk on those blocks")
        p += [" ", Fact(txt, "crew shortage: each short block with its bunches at risk", before=REMARK_BEFORE,
                        form="a full sentence starting with the crew (reads well after 'The')"), "."]
    elif f.get("crew"):
        p += [" ", Fact(f"Crew of {f['crew']} covers all ripe bunches", "crew status", before=REMARK_BEFORE,
                        form="a full sentence starting with the crew (reads well after 'The')"), "."]
    if f["ndvi_flagged_blocks"]:
        p += [" ", Fact(_join(f["ndvi_flagged_blocks"]) + " for a closer look", "satellite flags, each flagged block",
                        label="Satellite screening flags ", before=FLAGS_BEFORE,
                        form="the flagged blocks; completes the fixed words 'Satellite screening flags'"), "."]
    n = f" ({f['records']} records)" if f.get("records") is not None else ""
    p += [" ", Fact(f"Evidence chain {'intact' if f['chain_ok'] else 'BROKEN'}{n}", "evidence chain status",
                    before=CHAIN_BEFORE, form="a short status sentence"), "."]
    p += [" ", Fact("Estate figures are simulated", "data status", before=REMARK_BEFORE, form="a full sentence"), "."]
    return p


def _parts(f: dict) -> list:
    return _parts_estate(f) if f.get("kind") == "estate" else _parts_record(f)


def template(f: dict) -> str:
    """The plain-English summary: always correct, always shown when the LLM is off or its reply is rejected."""
    return "".join(x.label + x.text if isinstance(x, Fact) else x for x in _parts(f))


def template_estate(f: dict) -> str:
    return template({**f, "kind": "estate"})


def _newest_per_block(soil: list[dict]) -> list[dict]:
    """P10b-m-3: one soil recommendation per block, the newest (captured_at, then evidence ID), whatever the device.
    Two devices on one block (soilnode-01 + the simulator's sim-01) gave "DEMO-A1 apply lime and DEMO-A1 apply lime";
    an older non-ok reading from a second device no longer shows once the block's newest reading is ok."""
    best: dict = {}
    for s in soil:
        b = s.get("block_id")
        k = (s.get("captured_at") or "", s.get("evidence_id") or "")
        if b not in best or k > best[b][0]:
            best[b] = (k, s)
    return [x for x in soil if best.get(x.get("block_id"), (None, None))[1] is x]


def estate_facts(plan: dict, cascade: dict, chain: dict, soil: list[dict]) -> dict:
    soil = _newest_per_block(soil)
    blocks = [b for b in plan.get("blocks", []) if b.get("bunches_at_risk")] if plan.get("available") else []
    flagged = ((cascade.get("stage1_satellite") or {}).get("flagged") or []) if cascade.get("available") else []
    # P3-m-1: device-supplied block IDs enter the facts only if they match the estate block pattern
    # P3-m-2: no volatile fields (record count) so the facts, and so the LLM cache key, change only on a real change
    return {"kind": "estate",
            "soil_actions": [{"block": s["block_id"], "action": s["recommendation"]["action"]} for s in soil
                             if s["recommendation"]["action"] != "ok"
                             and isinstance(s.get("block_id"), str) and _BLOCK_RE.match(s["block_id"])],
            "crew": plan.get("crew"), "blocks_short_of_crew": [b["block_id"] for b in blocks],
            "crew_short": [{"block": b["block_id"], "bunches_at_risk": b.get("bunches_at_risk", 0)} for b in blocks],
            "bunches_at_risk": sum(b.get("bunches_at_risk", 0) for b in blocks),
            "ndvi_flagged_blocks": [x["block_id"] for x in flagged],
            "chain_ok": chain.get("ok"), "simulated": True}


# ---------------------------------------------------------------- placeholder-locked phrasing (D97, S-33)
TOKEN_OPEN, TOKEN_CLOSE = "⟦", "⟧"                   # ⟦ ⟧ (mathematical white square brackets)
_TOKEN_RE = re.compile("⟦F(\\d{1,3})⟧")


@dataclass(frozen=True)
class Tokenised:
    text: str                      # the template with every fact replaced by ⟦Fn⟧ (what the LLM sees)
    values: dict                   # "F1" -> the fact's text (never sent)
    hints: dict                    # "F1" -> what it stands for ("block ID") (sent)
    after: dict                    # D98: always {} — strict template order (guard) replaces the old pairwise rule
    leads: dict = field(default_factory=dict)   # "F2" -> extra words allowed right before ⟦F2⟧ (D98 (4))
    labels: dict = field(default_factory=dict)  # "F3" -> fixed label text right before ⟦F3⟧ (D104)
    befores: dict = field(default_factory=dict)  # "F2" -> the only words allowed right before ⟦F2⟧ (D104)
    forms: dict = field(default_factory=dict)   # "F2" -> grammatical form (prompt only, D104)


def tokenise(f: dict) -> Tokenised:
    out, values, hints, leads, labels, befores, forms = [], {}, {}, {}, {}, {}, {}
    for x in _parts(f):
        if isinstance(x, Fact):
            name = f"F{len(values) + 1}"
            values[name], hints[name] = x.text, x.hint
            if x.lead:
                leads[name] = x.lead
            if x.label:
                labels[name] = x.label
            if x.before is not None:
                befores[name] = x.before
            if x.form:
                forms[name] = x.form
            out.append(f"{x.label}{TOKEN_OPEN}{name}{TOKEN_CLOSE}")
        else:
            out.append(x)
    return Tokenised("".join(out), values, hints, {}, leads, labels, befores, forms)


# D104: the first letter of a fact or label follows its place in the sentence ("Also, the crew of 30 …", "It would be
# OK if …"). Only a plain capitalised word is lowered (never an ID, an acronym, "BROKEN" or a proper noun), and only
# its first letter: the words and values stay the same.
_PLAIN_CAP_RE = re.compile(r"[A-Z][a-z]+(?![A-Za-z0-9-])")
_KEEP_CAP = frozenset({"Ganoderma", "Sentinel", "Grafilab"})


def _sentence_start(prev: str) -> bool:
    p = prev.rstrip()
    return not p or p.endswith((".", "!", "?"))


def _fit_case(prev: str, text: str) -> str:
    if not text:
        return text
    p = prev.rstrip()
    if _sentence_start(prev):
        return text[0].upper() + text[1:] if text[0].islower() else text
    if p and (p[-1].isalpha() or p[-1] == ","):
        m = _PLAIN_CAP_RE.match(text)
        if m and m.group() not in _KEEP_CAP:
            return text[0].lower() + text[1:]
    return text


def fill(reply: str, values: dict) -> str:
    """Put the real values back in place of the tokens (only after guard() accepted the reply). D104: a value's first
    letter follows its place in the sentence (case only, see _fit_case); the template itself is unchanged by this."""
    out, pos = [], 0
    for m in _TOKEN_RE.finditer(reply):
        out.append(reply[pos:m.start()])
        out.append(_fit_case("".join(out), values[f"F{m.group(1)}"]))
        pos = m.end()
    out.append(reply[pos:])
    return "".join(out).strip()


# The ONLY words allowed outside the tokens (D98 audit). Tokens keep template order and every fact is a whole,
# self-contained phrase, so a connective can only sit between two facts that already stand in the template's order.
# A word is allowed only if, in that position, it cannot state a cause, an inference, a negation, a contrast, a
# limit, a time / condition or a judgement, and cannot turn into a verb or a label that relabels the next fact.
# Removed in D98 (P7-M-2): because since so given as thus hence therefore while where (cause / inference / contrast),
# result reason reasons recommended recommendation grade graded (role labels that relabel a fact; "Reason:" and
# "graded" now live inside the facts), was were been being had have be (tense: "had irrigate" reads as done),
# they their these those which (back-references that re-attach a fact), by into (cause / means), blocks (a verb:
# "X blocks Y"). Never allowed: not no never instead unless except only already but however … (deny lists below).
CONNECTIVE_AUDIT = {
    # articles / demonstratives / pronouns: point at the next fact, add nothing to it
    "a": "article", "an": "article", "the": "article",
    "this": "demonstrative before a fact ('this ⟦F⟧')", "that": "'Note that ⟦F⟧'; relative use only joins two "
    "self-contained facts in template order", "it": "pronoun subject ('it is ⟦F⟧')",
    "its": "possessive before a fact that names its own subject", "it's": "= 'it is'",
    # linking verbs (present tense only: no past tense that could read as 'already done')
    "is": "copula; between two whole facts it gives ungrammatical text, not a new claim",
    "are": "copula (plural)", "has": "'Block ⟦F1⟧ has ⟦F2⟧' (a count / a bunch)",
    # place / part prepositions without a causal or temporal sense ('by', 'from', 'for', 'as' are causal)
    "of": "part / possession", "on": "place ('on block ⟦F1⟧')", "in": "place ('in block ⟦F1⟧')",
    "at": "place", "to": "'needs to ⟦action⟧', 'changing it to'; no purpose clause can link two facts in order",
    "with": "accompaniment; facts are grouped (D98 (3)) so nothing free-floating can be attached to a block",
    # additive conjunctions (no contrast, no condition)
    "and": "additive", "also": "additive", "plus": "additive",
    # neutral nouns the templates or common rewordings use
    "bunch": "ripeness summaries only (D99): 'Block ⟦F1⟧: bunch ⟦graded …⟧'; the grade itself is inside the token",
    "estate": "scope noun ('estate summary'); not a block, not a status",
}
# D104 (live test 16 Dec: "Here is ⟦Crew of 30 …⟧", "The ⟦F4⟧ is here.", "Note that ⟦Reason: …⟧"): "here", "there" and
# "note" are no longer general connectives. "note" is allowed only right before a remark fact (REMARK_BEFORE /
# CAVEAT_BEFORE: cross-check, data status, caveat, crew, chain), never before an action, advice or next step (P9-m-2).
REMOVED_D104 = frozenset({"here", "there", "note"})
# P10a-m-1: after the LAST fact only punctuation may follow. A trailing "on the estate" / "in this estate" / "today"
# would widen or shift the scope of a block summary, and every template ends with its last fact plus a full stop.
TAIL_BEFORE = frozenset()
CONNECTIVES = frozenset(CONNECTIVE_AUDIT)
# Words allowed ONLY before the first token (the lead-in "For block ⟦F1⟧", "On the drone tile for block ⟦F1⟧",
# "The bunch from block ⟦F1⟧"). Between two facts "for" / "from" can mean "because" / "results from", and "block"
# can be a verb ("X block Y"), so they are not allowed there.
LEAD_IN_AUDIT = {
    "block": "record summaries only: noun before the block-ID token (the first token); between facts it could be the "
             "verb 'block'",
    "drone": "drone summaries only (D99, P8-m-3): 'Drone tile for block ⟦F1⟧'", "tile": "drone summaries only: "
             "'Drone tile for block ⟦F1⟧' (on a soil or ripeness summary it would name a wrong source)",
    "for": "'For block ⟦F1⟧'; between facts 'for' can mean 'because'",
    "from": "record summaries only: 'The bunch from block ⟦F1⟧'; between facts 'from' can state a cause",
    "summary": "label noun, only as the reply's very first word(s) ('Estate summary:', '## Summary', 'Summary for "
               "block ⟦F1⟧'); D99 P8-m-3. Not after 'Here is the' (a second preamble stays rejected)",
    "update": "label noun, only as the reply's very first word(s) ('Estate update:'); it cannot act on a fact",
}
LEAD_IN = frozenset(LEAD_IN_AUDIT)                  # union over all kinds; lead_in_for(kind) is what is allowed
# D99 / P8-m-3: lead-in words and the noun "bunch" depend on the summary kind, so a lead-in cannot name a wrong
# source ("Drone tile for block ⟦F1⟧: ⟦irrigate⟧", P8 L1/L2) and "bunch" cannot label a soil action.
_LEAD_ALL = frozenset({"for"})
# "summary" / "update" only as an opening label: optional "estate", the noun, optional ":" / "." / "-" (then the
# rest of the lead-in is checked as usual). Anywhere else they are rejected.
_LABEL_RE = re.compile(r"^\s*(?:estate\s+)?(?:summary|update)(?:\s*[.:-])?(?:\s+|$)", re.I)
_LABEL_DRONE_RE = re.compile(r"^\s*(?:drone\s+|estate\s+)?(?:summary|update)(?:\s*[.:-])?(?:\s+|$)", re.I)  # D104
_LEAD_RECORD = frozenset({"block", "from"})
_LEAD_KIND = {"ganoderma_screening": frozenset({"drone", "tile"})}
_KIND_ONLY_WORDS = {"bunch": "ripeness"}             # connective -> the only kind it is allowed for


def lead_in_for(kind: str | None) -> frozenset:
    return _LEAD_ALL | (frozenset() if kind == "estate" else _LEAD_RECORD) | _LEAD_KIND.get(kind, frozenset())


def connectives_for(kind: str | None) -> frozenset:
    return CONNECTIVES - {w for w, k in _KIND_ONLY_WORDS.items() if k != kind}
REMOVED_D98 = frozenset(
    "because since so given as thus hence therefore while where result reason reasons recommended recommendation "
    "grade graded was were been being had have be they their these those which by into blocks".split())
# Deny lists for the text outside the tokens. The allowlist above already rejects all of these; the lists give a
# precise reason and stay in force if someone ever widens the allowlist.
_NUM_WORDS = frozenset(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
    "eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion half "
    "quarter third thirds twice thrice once double triple dozen dozens couple pair first second single".split())
_NEG = re.compile(r"\b(?:not|no|never|none|nor|neither|nothing|nobody|\w+n't|cannot|avoid\w*|skip\w*|without|"
                  r"stop\w*|cancel\w*|unnecessary|unneeded|needless|postpon\w*|delay\w*|defer\w*|instead|rather|"
                  r"wait\w*|optional\w*|hardly|barely|scarcely|unless|except\w*|ignor\w*|disregard\w*)\b")
_ACTION_STEMS = re.compile(r"\b(?:irrigat\w*|sprinkl\w*|water\w*|drain\w*|ditch\w*|lim(?:e|ed|es|ing)|dolomit\w*|"
                           r"fertili[sz]\w*|manur\w*|npk|urea|potash|compost\w*|harvest\w*|cut\w*|fell\w*|remov\w*|"
                           r"spray\w*|treat\w*|send\w*|check\w*|calibrat\w*|watch\w*|apply\w*|add\w*|act\w*|"
                           r"action\w*|do|dig\w*|wait\w*|recheck\w*)\b")
_RIPENESS_WORDS = re.compile(r"\b(?:\w*ripe\w*|ready|mature\w*|immature|harvestable|green|rott\w*)\b")
_STATUS_WORDS = re.compile(
    r"\b(?:ok|okay|fine|good|bad|safe|unsafe|healthy|diseased|infected|clean|clear\w*|intact|broken|tamper\w*|"
    r"valid|invalid|verified|confirm\w*|simulated|real|actual|true|false|correct|wrong|normal|abnormal|risk\w*|"
    r"danger\w*|urgent\w*|critical|severe|serious|minor|major|high|medium|low|priority|warning|alert|suspect\w*|"
    r"diagnos\w*|screening|dry|wet|acidic|waterlogged|short\w*|enough|covered|flag\w*|agree\w*|disagree\w*|"
    r"needs?|needed|required|must|should|recommend|advis\w*)\b")
_COMPARE_WORDS = re.compile(r"\b(?:below|under|above|over|exceed\w*|less|lower|higher|greater|more|fewer|than|"
                            r"within|between|outside|beyond|up|down|increas\w*|decreas\w*|rising|falling|vs|versus|"
                            r"threshold\w*|baseline|limit|range)\b")
_QUANTITY_WORDS = re.compile(r"\b(?:all|every\w*|each|any\w*|some\w*|several|many|few|most|both|only|just|whole|"
                             r"entire|nearly|almost|about|around|approximately|roughly|approx|extra|additional|again|"
                             r"palms?|trees?|bunches|suspects?|crew|records?|days?|weeks?|rounds?|hours?|litres?|"
                             r"percent|ppm|kg)\b")
_TIME_COND_WORDS = re.compile(r"\b(?:now|today|tonight|tomorrow|soon|later|immediately|asap|next|previous|last|"
                              r"if|would|could|may|might|can|maybe|perhaps|possibly|whether|or|either|until|then|"
                              r"however|but|although|though|yet|still|actually)\b")
_DENY = (("number word", re.compile(r"\b(?:" + "|".join(sorted(_NUM_WORDS)) + r")\b")),
         ("negation", _NEG), ("action word", _ACTION_STEMS), ("ripeness word", _RIPENESS_WORDS),
         ("status/severity word", _STATUS_WORDS), ("comparison word", _COMPARE_WORDS),
         ("quantity word", _QUANTITY_WORDS), ("time/condition word", _TIME_COND_WORDS))
_ID_RE = re.compile(r"\b[A-Za-z][A-Za-z_]*-?[A-Za-z]?\d+\b")      # block / evidence / rule IDs (DEMO-A1, ev_42)
_PREFIX_ID_RE = re.compile(r"\b[A-Z]{2,8}-[A-Z]\b")               # "estate DEMO-B" (prefix + letter, no number)
_OUTSIDE_OK = re.compile(r"[A-Za-z'\s.,;:()\"-]*")                # letters, spaces and plain punctuation only
_WORD_RE = re.compile(r"[a-z]+(?:'[a-z]+)?")
MAX_REPLY_CHARS = 900

# P4-M-1 (3): fold look-alike apostrophes / quotes / dashes to ASCII (after NFKC) so "Donʼt" (U+02BC) = "don't"
_FOLD = str.maketrans({**{c: "'" for c in "‘’‚‛ʼʻʹ′`´＇"},
                       **{c: '"' for c in "“”„‟″＂"},
                       **{c: "-" for c in "‐‑‒–—―−﹘﹣－"}})


def _fold(text: str) -> str:
    return unicodedata.normalize("NFKC", text).translate(_FOLD)


def deny_reason(word_or_text: str) -> str | None:
    """Which deny list (if any) a piece of free text hits. Exposed for tests and the verifier."""
    low = word_or_text.lower()
    for name, rx in _DENY:
        m = rx.search(low)
        if m:
            return f"{name} '{m.group()}'"
    return None


def _outside_check(gap: str, prev_token: bool, next_token: bool, extra: frozenset = frozenset(),
                   kind: str | None = None, possessive: bool = False, only: frozenset | None = None) -> str | None:
    """Text between (or around) the tokens: connecting words and plain punctuation only. Lead-in words of this kind
    only in the text before the first token; `extra` = the next token's own lead words (D98 (4)); `possessive` =
    the previous token is the block ID, so a leading "'s" is allowed ("Block ⟦F1⟧'s bunch", D99 P8-m-3)."""
    if TOKEN_OPEN in gap or TOKEN_CLOSE in gap or "【" in gap or "〚" in gap:
        return "malformed or altered token"
    t = _fold(gap)
    if possessive and re.match(r"'s(?![A-Za-z])", t):
        t = t[2:]
    if not prev_token:                                            # "Drone summary" only on a drone summary (D104)
        t = (_LABEL_DRONE_RE if kind == "ganoderma_screening" else _LABEL_RE).sub(" ", t, count=1)
    if re.search(r"\d", t):
        return "digit outside the tokens"
    if any(ord(ch) > 127 for ch in t):
        return "non-ASCII text outside the tokens"
    if "?" in t:
        return "question"
    if ".." in t:                                                 # P9-m-1: no ellipsis anywhere outside the tokens
        return "ellipsis outside the tokens"
    if re.search(r"[.,;:]\s*[.,;:]", t):                          # P9 S16 ".:" / ". ," garbling
        return "punctuation run outside the tokens"
    if not _OUTSIDE_OK.fullmatch(t):
        return f"character {next(ch for ch in t if not _OUTSIDE_OK.fullmatch(ch))!r} outside the tokens"
    for m in re.finditer("-", t):                                 # a dash only as a spaced separator: never "-⟦F2⟧"
        left = t[m.start() - 1] if m.start() else ("" if prev_token else " ")
        right = t[m.end()] if m.end() < len(t) else ("" if next_token else " ")
        if not (left.isspace() and right.isspace()):
            return "hyphen attached to a word or a token outside the tokens"
    if _ID_RE.search(t) or _PREFIX_ID_RE.search(t):
        return "ID pattern outside the tokens"
    words = connectives_for(kind)
    allowed = (words if prev_token else words | lead_in_for(kind)) | extra
    if only is not None and prev_token:                           # D104: per-fact list right before this fact
        allowed = (only & (words | {"note"})) | extra
    for w in _WORD_RE.findall(t.lower()):
        if w not in allowed:
            if only is not None and prev_token and not next_token:
                return f"word '{w}' after the last fact (only punctuation may follow it)"
            if only is not None and prev_token and (w in words or w in LEAD_IN):
                return f"word '{w}' not allowed right before this fact"
            if w in LEAD_IN and not prev_token:
                return f"word '{w}' not a lead-in for a {kind or 'record'} summary"
            if w in LEAD_IN:
                return f"word '{w}' allowed only before the first token"
            if w in CONNECTIVES:
                return f"word '{w}' not allowed in a {kind or 'record'} summary"
            return (deny_reason(w) or f"word '{w}'") + " outside the tokens"
    return None


# D99 / P8-m-1: KEEP THE TEMPLATE'S SENTENCE BREAKS. Where the template ends a sentence after a token ("⟦F3⟧. ⟦F4⟧"),
# the reply must also end the sentence before the next token: after the token only closing quotes / brackets and the
# words in SENTENCE_TAIL may come, then a full stop. So no ";", ",", ":", "(", "-", "and", "plus", "with", "that" …
# can continue an OPEN fact (the "Reason(s):" list, the counterfactual's "Would be OK if …" clause, the "Soil
# actions:" list, the crew list) with the next fact, which would read as one more reason, an extra condition or a
# sub-item. After the full stop the usual connectives are allowed ("⟦F4⟧. Also, the ⟦F5⟧").
SENTENCE_TAIL = frozenset()                       # D104: "here"/"there" removed ("⟦F2⟧ here." is filler)


def _sentence_break(gap: str) -> str | None:
    t = _fold(gap)
    if ".." in t:                                                 # P9-m-1: an ellipsis ("...", "…") is not a break
        return "ellipsis instead of a full stop"
    if "." not in t:
        return "sentence break missing (the template ends a sentence here)"
    head = t.split(".", 1)[0]
    rest = re.sub(r"[\s\")']+", " ", head)
    if any(ch in head for ch in ";:,(-") or any(w not in SENTENCE_TAIL for w in _WORD_RE.findall(rest.lower())):
        return "next fact joined onto an open sentence"
    return None


# ---------------------------------------------------------------- D98 (4): normalise before checking (P7-m-1)
# Only layout is removed; never a word that carries meaning. The NORMALISED text is what is checked and what is shown
# (summarise fills it), so anything stripped here never reaches the screen. Strikethrough (~~), HTML, italics with
# "_" and any other markup are NOT stripped: they stay and are rejected ("~~⟦F2⟧~~" would read as "not ⟦F2⟧").
_PREAMBLE_RE = re.compile(
    r"^\s*(?:sure[,.!]?\s+|okay[,.!]?\s+)?here(?:['\u2019]s|\s+is)\s+(?:the|your|a)\s+"
    r"(?:(?:polished|updated|revised|reworded|rephrased|short|final|estate|status)\s+){0,2}"
    r"(?:message|summary|text|version|update)\s*:\s*", re.I)
_HEADER_RE = re.compile(r"^\s{0,3}#{1,6}\s+")
_BULLET_RE = re.compile(r"^\s*(?:[-*+\u2022\u00b7]|\d{1,2}[.)])\s+")
_PLEASE_RE = re.compile(r"(^|[.:;]\s+)please\b,?\s*", re.I)


def normalise(text: str) -> str:
    """Strip markdown headers / bullets / bold, one known preamble ("Here is the message:"), a leading "Please";
    join lines (a line that ends without punctuation gets a full stop); space out en / em dashes; put a space after
    a colon glued to a token; collapse whitespace."""
    t = _PREAMBLE_RE.sub("", text.replace("\r\n", "\n").replace("\r", "\n"), count=1)
    lines = []
    for line in t.split("\n"):
        line = _BULLET_RE.sub("", _HEADER_RE.sub("", line))
        line = line.replace("**", "").replace("__", "").replace("*", "").replace("`", "").strip()
        if line:
            lines.append(line)
    t = " ".join(ln if i == len(lines) - 1 or ln.endswith((".", ",", ";", ":", "-")) else ln + "."
                 for i, ln in enumerate(lines))
    t = _PLEASE_RE.sub(lambda m: m.group(1), t)
    t = re.sub(r"\s*[\u2013\u2014\u2015]\s*", " - ", t)          # en / em dash = a spaced separator
    t = re.sub(r":(?=" + TOKEN_OPEN + ")", ": ", t)                # a glued colon only (a glued , or . stays rejected)
    return re.sub(r"\s+", " ", t).strip()


def check(text: str, f: dict) -> tuple[str | None, str | None]:
    """D97/D98 acceptance test for an LLM reply: (normalised reply to fill, None) if accepted, else (None, reason).
    After normalise(), the reply must contain every token of tokenise(f) exactly once, unchanged and in template
    order, no other token, the template's sentence breaks kept (D99), and outside the tokens only CONNECTIVES (LEAD_IN words only before the first token, a
    token's own lead words only right before it) and plain punctuation. The template text itself is accepted."""
    if not isinstance(text, str) or not text.strip():
        return None, "empty"
    if text == template(f):
        return text, None
    if any(unicodedata.category(ch) == "Cf" for ch in text):
        return None, "invisible format characters"                # zero-width / BOM / joiners (P5-m-2)
    if len(text) > MAX_REPLY_CHARS:
        return None, "too long"
    t = normalise(text)
    if not t:
        return None, "empty"
    tk = tokenise(f)
    names = [f"F{n}" for n in _TOKEN_RE.findall(t)]
    for n in names:
        if n not in tk.values:
            return None, f"unknown token {TOKEN_OPEN}{n}{TOKEN_CLOSE}"
    for n in tk.values:
        c = names.count(n)
        if c != 1:
            return None, f"token {TOKEN_OPEN}{n}{TOKEN_CLOSE} {'missing' if c == 0 else 'repeated'}"
    if names != list(tk.values):                                  # D98 (1): template order, no reordering at all
        i = next(i for i, (a, b) in enumerate(zip(names, tk.values)) if a != b)
        return None, f"token {TOKEN_OPEN}{names[i]}{TOKEN_CLOSE} out of template order"
    gaps = _TOKEN_RE.split(t)[::2]                                 # text before, between and after the tokens
    tgaps = _TOKEN_RE.split(tk.text)[::2]                          # the template's own gaps (same positions)
    free, rebuilt = [], []
    for i, gap in enumerate(gaps):
        if 0 < i < len(gaps) - 1 and not re.search(r"\s", gap):
            return None, "two tokens not separated by a space"
        if 0 < i < len(gaps) - 1 and not gap.strip() and tgaps[i].strip():
            return None, "two facts run together (the template separates them)"   # "Block DEMO-A2 no action needed"
        label = tk.labels.get(names[i], "") if i < len(names) else ""
        if label:                                                  # D104: the fixed label must end this gap
            gap, why = _strip_label(gap, label)
            if why:
                return None, f"{why} before {TOKEN_OPEN}{names[i]}{TOKEN_CLOSE}"
        if 0 < i < len(gaps) - 1 and "." in tgaps[i]:
            why = _sentence_break(gap)                             # D99 / P8-m-1: keep the template's full stop
            if why:
                return None, f"{why} after {TOKEN_OPEN}{names[i - 1]}{TOKEN_CLOSE}"
        extra = tk.leads.get(names[i], frozenset()) if i < len(names) else frozenset()
        only = tk.befores.get(names[i]) if i < len(names) else TAIL_BEFORE   # P10a-m-1: punctuation only at the end
        why = _outside_check(gap, prev_token=i > 0, next_token=i < len(gaps) - 1, extra=extra, kind=f.get("kind"),
                             possessive=i > 0 and tk.hints.get(names[i - 1]) == "block ID", only=only)
        if why:
            return None, why
        free.append(gap)
        rebuilt.append(gap)
        if label:                                                  # the template's label, case fitted to its place
            rebuilt.append(_fit_case("".join(rebuilt), label))
        if i < len(names):
            rebuilt.append(f"{TOKEN_OPEN}{names[i]}{TOKEN_CLOSE}")
    seen = set()                                                   # D104: no repeated multi-word filler
    for g in free[1:]:                                             # ("Also note that the ⟦F2⟧ … Also note that the")
        w = tuple(_WORD_RE.findall(_fold(g).lower()))
        if len(w) >= 3 and w in seen:
            return None, f"repeated filler '{' '.join(w)}'"
        seen.add(w)
    allw = [x for g in free for x in _WORD_RE.findall(_fold(g).lower())]
    for w, mx in WORD_MAX.items():
        if allw.count(w) > mx:
            return None, f"word '{w}' used more than {mx} time{'s' if mx > 1 else ''}"
    n_words = sum(len(_WORD_RE.findall(g.lower())) for g in free)  # labels are template text, not counted
    if n_words > 2 * len(names) + 10:
        return None, "too much free text"
    return "".join(rebuilt), None


def _strip_label(gap: str, label: str) -> tuple[str, str | None]:
    """D104: the gap before a labelled token must END with the template's label, exactly (after layout normalising;
    only the first letter may differ in case), and the label must start a word. Returns the gap without it."""
    want = label.rstrip()
    g = gap.rstrip()
    if len(g) < len(want) or g[len(g) - len(want):][1:] != want[1:] or \
            g[len(g) - len(want)].lower() != want[0].lower():
        return gap, f"fixed label '{want}' missing or changed"
    head = g[:len(g) - len(want)]
    if head and not (head[-1].isspace() or head[-1] in "(\""):     # "⟦F3⟧.Would be OK if" / "XReason:" refused
        return gap, f"fixed label '{want}' joined to the text before it"
    return head, None


def guard(text: str, f: dict) -> str | None:
    """None if check() accepts the reply, else the reason (kept for callers and the verifier's scripts)."""
    return check(text, f)[1]


# ---------------------------------------------------------------- LLM call (overall deadline, off the DB lock)
def prompt_messages(facts: dict) -> list[dict]:
    """System + user message for one summary: the tokenised template and the token hints only, never the values
    (so review notes, IDs and numbers cannot leak into or be altered by the prompt, S-33)."""
    tk = tokenise(facts)
    kind = facts.get("kind")                      # D99: the prompt lists only the words this kind may use
    lead = sorted(lead_in_for(kind)) + ["summary / update as the first word"]
    words = connectives_for(kind)
    ph = {}
    for n, hint in tk.hints.items():              # D104: what it is, its form, the words allowed right before it
        d = {"is": hint}
        if n in tk.forms:
            d["form"] = tk.forms[n]
        if n in tk.labels:
            d["fixed_words"] = tk.labels[n].strip()
        if n in tk.befores:
            d["words_before"] = sorted((tk.befores[n] & (words | {"note"})) | tk.leads.get(n, frozenset()))
        elif n in tk.leads:
            d["words_before"] = sorted(words | tk.leads[n])
        ph[n] = d
    return [{"role": "system", "content": SYSTEM_PROMPT.format(words=", ".join(sorted(words)),
                                                                    lead=", ".join(lead))},
            {"role": "user", "content": json.dumps({"message": tk.text, "placeholders": ph}, ensure_ascii=False)}]


def _send_effort(s: dict) -> bool:
    return s.get("reasoning_effort") not in ("", "off", "none-sent", "default") and not _state["effort_refused"]


def request_body(s: dict, facts: dict, effort: bool = True) -> dict:
    b = {"model": s["model"], "stream": False, "temperature": s["temperature"], "top_p": s["top_p"],
         "max_tokens": s["max_tokens"], "messages": prompt_messages(facts)}
    if effort and _send_effort(s):
        b["reasoning_effort"] = s["reasoning_effort"]
    return b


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
            if box.pop("effort_probe", False):  # P10a-m-2: the retry WITHOUT reasoning_effort was accepted (HTTP 200)
                _state["effort_refused"] = True
                log.warning("LLM provider accepted the request without reasoning_effort; no longer sent")
            if not text:                    # reasoning models: reasoning_content only / finish_reason "length"
                box["empty"] = ch.get("finish_reason") or "empty"
            elif ch.get("finish_reason") == "length":   # D102: cut off at max_tokens → a partial reply, never checked
                box["empty"] = "length"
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
            if e.code == 400 and attempt == 1 and b'"reasoning_effort"' in body and deadline - time.monotonic() > 0.5:
                # D104 / P10a-m-2: retry once without the field. It is switched off for the process only if the 400
                # body names it, or if the retry without it then succeeds; a 400 with another cause changes nothing.
                if b"reasoning_effort" in raw:
                    _state["effort_refused"] = True
                    log.warning("LLM provider refused reasoning_effort (HTTP 400 names it); no longer sent")
                else:
                    box["effort_probe"] = True
                    log.warning("LLM HTTP 400 with reasoning_effort sent; retrying once without it")
                body = json.dumps(request_body(s, facts, effort=False)).encode()
                box["retried"] = True
                box.pop("error", None)
                box.pop("http", None)
                continue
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
                norm, why = check(text, facts)
                if why:
                    STATS["guard_rejected"] += 1
                    log.info("LLM reply rejected by guard (%s); template used", why)
                    res["status"] = f"guard-rejected:{why}"
                    _rejected[k] = True
                    while len(_rejected) > 500:
                        _rejected.pop(next(iter(_rejected)))
                else:
                    STATS["llm_ok"] += 1
                    text = fill(norm, tokenise(facts).values)       # real values back in, only after acceptance
                    res.update(text=text, source=f"llm:{model}")
                    db.x("INSERT OR REPLACE INTO summaries(key, source, text, created_at) VALUES(?,?,?,?)",
                         (k, res["source"], text, db.now()))
    res["summary_sha256"] = hashlib.sha256(res["text"].encode()).hexdigest()
    return res

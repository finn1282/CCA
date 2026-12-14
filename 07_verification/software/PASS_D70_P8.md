# SW Verification: D70 pass 8 (D98 recheck: template order, audited connectives, grouped facts, normalisation)

> Date: 14 Dec 2026. Code under test: repo HEAD `febd17e` (Software's D98 commits 3e608e4, 4e8e4d0, 69d7104, f699369, 176ac3d, 230611d, febd17e). Only `nlp.py`, `grafilab_check.py`, `test_nlp.py` and four docs changed since pass 7.
> Rules followed:
> - No Grafilab call and no real key: local fake on 8883 with a fake key. No Earth Engine login (fake `ee`, `git archive` snapshot).
> - No browser: the dashboard renders summaries with `textContent` / `esc()` (`static/app.js:208, 211, 616`), and D98 changes no UI.
> - Nothing outside `07_verification/software/` was changed. Servers stopped: smoke on 8885, fake on 8883.
>
> New scripts (D98 tokenisation; the p7 scripts used the D97 numbering and are superseded):
> - `tests/p8_token_adv8.py` → `tests/pass_d70_p8_token.md`
> - `tests/p8_transport.py` → `tests/pass_d70_p8_transport.md`

## 1. Results

| Suite | Result |
|---|---|
| Owner `pytest -q` (`src/`, real models) | **873 passed, 1 skipped** (opt-in live test), 1 warning (Starlette httpx deprecation) |
| `smoke_test.sh` (`PORT=8885`, no key) | **SMOKE TEST PASSED** (31 PASS lines, 0 FAIL) |
| P7 recheck: A1–A12 rebuilt on D98 tokens (reordered form + nearest in-order form with the P7 link word), 18 replies | **16 rejected**. The 2 accepted (A1b, A9b) are harmless: "…for a closer look, with the Evidence chain intact…", and "Block DEMO-A1: it is no action needed (reviewed: a person overrode this to irrigate)" |
| Fresh attack: 140 cases | **94/94 must-reject cases rejected, 0 leaks.** 15 "possible harm" cases are accepted, all minor (§3). 31 format oddities are accepted and harmless |
| Good Gemini-style rewordings in template order | **18/26 pass, 8 fall back to the template (31 %)**. 4 of the 8 are rejected by design (P8-m-3) |
| S-33: 20 prompts, incl. a review with a hostile note and `by` | **0** prompts contain a value, a note or the reviewer name. The system prompt lists exactly `CONNECTIVES` + `LEAD_IN` |
| `summarise()` with a stubbed `_llm` | **6/6**. The shown text is the normalised text, filled, and the cache serves the same text. Strikethrough, reordered and plain-text replies give the template. A reviewed fact keeps its review |
| `p8_transport.py` (fake Grafilab + `grafilab_check.py`) | **23/23**, incl. the P7-m-2 recheck at steps 1, 2 and 3 |
| `p6_gee_check.py` / `p5_gee_static.py` (HEAD snapshot) | **17/17** / **20/20**. GEE files are unchanged since pass 7 |

## 2. P7 findings recheck

| ID | Status | Evidence |
|---|---|---|
| P7-M-1 (estate: separate bunches token, comma lists re-attach facts) | **Fixed** | The crew fact now carries each short block with its own bunches at risk ("Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk)"). The soil and satellite lists are one token each, closed with "and". With template order, A1–A4 are rejected ("out of template order"). The fallback wording (`crew_short` missing counts) is also one closed fact ("…, with 40 bunches at risk on those blocks") |
| P7-M-2 (causal / role connectives invert or invent causes; "the result is no action needed" after an override) | **Fixed** | `because since so as thus result reason…` are gone: A5b, A6b, A7b, A8, A12b are rejected as "word … outside the tokens". The review now sits inside the reviewed fact, so A9/A10 cannot separate the override from the result. A residual of a weaker kind remains: P8-m-1 |
| P7-m-1 (32 % false rejects) | **Partly fixed** | "Please", "* " bullets, "Here is the message:", "needs to", bold and headers now pass. "'s", "Today:", label words ("summary", "update", "Action") still fall back. Rate 31 % on my new, harder set; 15 % if the 4 by-design rejects are excluded (P8-m-3) |
| P7-m-2 (`grafilab_check` traceback on non-JSON 200) | **Fixed** | Non-JSON, JSON-list and truncated 200s at step 1 or 2: one line, exit 1, no traceback. At step 3: one line, exit 0. 429, 500, empty, list content and `choices: null` at step 3: exit 0. The key is never printed (15 runs) and step 3 sends no value |
| P7-m-3 (README / 05 wording) | **Fixed, with one overstatement** | README status (D98, 873 + 1, pass 8 next), the 07 NLP row and DEPLOY_AZURE §4b ("only after pass 8") are accurate. 05 now says what the check does and does not guarantee. But it says a neutral word "cannot state a cause, a negation or a different block". §3 shows that ";" / "and" can append the next fact to the open "Reason:" list or "if" clause (P8-m-1) |

## 3. Fresh attack on the D98 design (140 cases)

What holds (all rejected):
- **50 removed or never-allowed words, in template order:** then, now, later, maybe, only, just, still, already, but, or, if, so, because, since, as, while, for, from, by, into, after, before, unless, instead, not, never, hence, therefore, result, reason, was, had, be, which, they, these, block(s), however, although, despite, due, meaning, …
- **Lead-in words between facts:** "for", "from", "block", "tile".
- **"needs" in every wrong place:** before "no action needed", before a reviewed or approved action, before a reason, before a model fact, in the estate, before a calibration note, before drone counts, and the variants "need" / "needed".
- **"graded" in every wrong place:** before the advice, before the review flag, in soil, before drone counts.
- **Normalisation abuse:**
  - markup: `~~strike~~`, `<s>`, links `[x](y)`, `_italic_`, `> quote`, HTML comments, entities (`&#110;ot`), tables, images, a fenced block with a language tag;
  - hidden or styled words: a code span hiding `not`, "n\*\*o\*\*t" (bold stripped → "not" → rejected), a header with a status word, a header with a token + "OK";
  - "Please do not", a mid-sentence "please", a second or trailing preamble;
  - invisible or look-alike characters: ZWSP, soft hyphen, word joiner (Cf), Hangul filler U+3164, Braille blank U+2800, combining strike U+0336, math-bold "not", "ℕ𝕠".

Harmless oddities that pass (by design):
- backticks and `__bold__` are stripped;
- "⟦F\*\*2\*\*⟧" reassembles a valid token;
- numbered bullets and a "30. " at the start of a line are stripped, so the number is **not shown** either;
- NBSP and U+2028 become spaces;
- full-width letters pass the check (NFKC) and are shown full-width (cosmetic, as in P7);
- a connective glued to a token ("airrigate") gives garbled text only.

**Shown text = checked text:** confirmed. `summarise()` fills the *normalised* text (`nlp.py:728`), and the cache stores that same text. No raw LLM text reaches `/summary` or the dashboard. The `status` field still echoes one rejected word or character; it is not rendered (observation, as in P7).

**What still gets through (15 accepted, all graded minor):**

| # | Fixture | Accepted reply → shown | Effect |
|---|---|---|---|
| K3 | soil, 2 reasons | "Reasons: Soil moisture 24.0% < 30% …; Soil pH 3.80 < 4.0 …; **Would be OK if moisture ≥ 30% and pH ≥ 4.2**." | `;` continues the "Reasons:" list (the template's own separator inside the fact) |
| K4 | soil | "Reason: Soil moisture 24.0% < 30% …; Would be OK if moisture ≥ 30%; **the fertiliser model disagrees, so a person should check it; Fertiliser thresholds are simulated**." | The model disagreement and the "simulated" status are listed under "Reason:" |
| K6 | soil | "… [KANANG2026] **plus** Would be OK if …" | Same, with "plus" |
| K1 / K2 / K11 | soil | "Would be OK if moisture ≥ 30% **and the fertiliser model disagrees, so a person should check it**" / "… ≥ 30% **and Fertiliser thresholds are simulated**" / "… ≥ 30% **that** the fertiliser model …" | The open "if" clause of the counterfactual can be read as having an extra condition |
| K5 | soil | "Block DEMO-A1: irrigate **with** Reason: …" | Awkward |
| K14 | soil | "Block DEMO-A1. **Note:** irrigate. …" | The action looks like an aside |
| K17 / K19 / K16 / K20 | estate | "Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime **and** Crew of 30 is short on …" / "… apply lime**:** Crew of 30 …" / "… (15 bunches at risk) **on** Satellite screening flags …" / "… (15 bunches at risk) **(**Satellite screening flags …**)**" | A self-naming fact is appended to, or nested under, the previous list. This is the P7 A4 kind, which P7 rated mild |
| K24 | estate, chain broken | "Evidence chain BROKEN (12 records) **with** Estate figures are simulated." | Garbled |
| L1 / L2 | soil / ripeness | "**Drone tile for block** DEMO-A1: irrigate. …" / "**Drone tile for block** DEMO-A1: bunch graded unripe. …" | Wrong source: the lead-in words "drone" / "tile" are allowed for every record kind |

Why these are minor and not major:
- In all 15 cases, every action, block, value, grade, count and review shown is correct, and it stays attached to its own block. Template order holds.
- The true reason is always present, first and complete.
- What can be appended is a fact that names itself ("the fertiliser model disagrees…", "…are simulated", "Would be OK if…", "Crew of 30 is short on…"). None of the cases makes a different action look right.
- The P7 majors needed a causal word or a reorder (wrong cause, wrong block, override hidden). Those are now impossible.
- What is left is awkward or ambiguous wording: the class that 05 already calls "awkward", plus the one overstatement noted in §2.

## 4. Usability (false rejects)

18 of 26 realistic rewordings pass. Every reject shows the template, which is correct and safe.

What now passes:
- "Please", "\* " and "- " bullets, "Sure! Here's the message:", "Here's the estate summary:";
- bold headers, blank lines, em dashes;
- "needs to ⟦irrigate⟧", "Note that the …", "this bunch is ⟦overripe⟧", "On the drone tile for block …".

What still falls back:

| Case | Phrase | Rejected by design? |
|---|---|---|
| G10 | "Good news for block …" | yes (judgement) |
| G20 | "Today:" | yes (time) |
| G24 | "requires you to" | yes (necessity) |
| G26 | "Action for block …" | yes (action word) |
| G9 | "… at the moment" | could be allowed, but "moment" is time-like |
| G13 | "Block ⟦F1⟧'s bunch" | possessive; safe to allow after the block token |
| G19 / G22 | "## Estate summary", "Estate update:" | label nouns before the first token; safe as `LEAD_IN` |

## 5. Docs and deploy check

- `README.md` D98 checklist and status, `07` NLP row, `DEPLOY_AZURE.md` §4a/§4b and `grafilab_check.py` docstring match the code and my runs.
- 05 summary rules: accurate except the "cannot state a cause" sentence (P8-m-1).
- **Deploy-version gap (P8-m-2).**
  - `PROMPT_VERSION` is still `"p2-tokens"` (`nlp.py:53`), the D97 value, and `APP_VERSION` is unchanged.
  - Effects:
    - The cache keys (`nlp.py:698`) are the same as under D97. Any D97-era cached reply would be served without the D98 check.
    - Nothing in `/api/v1/models` (the NLP `version`) shows whether a running app has D97 or D98.
  - Why it matters:
    - The local, git-ignored `deploy/sawitsense.zip` dates from 14 Dec 12:14. It is pre-D97 (`PROMPT_VERSION = "p1"`, free-text guard).
    - §4b says "only after pass 8", but it does not say that the app in Azure must first be rebuilt and redeployed from current HEAD.
    - If an app deployed before D98 were given the key, the P6/P7 majors would be live.
  - Today no key has ever been set, so the cache is empty. The risk is in the order of steps, not in the code.

## 6. Defects (this pass)

| ID | Sev | Owner | File:line (HEAD `febd17e`) | Issue | Repro | Suggested fix |
|---|---|---|---|---|---|---|
| P8-m-1 | minor | Software | `nlp.py:209–211` (soil "Reason(s):" fact, joined with "; "), `:212–213` counterfactual ("Would be OK if …"), `:250–252` estate soil list; `CONNECTIVES` "and/with/plus/that" + `;`/`:`/`(` in `_OUTSIDE_OK` `:418`; `05_api_spec.md` summary rules | An open fact (the Reason list, the counterfactual's "if" clause, the "Soil actions:" list) can be continued by the next fact with `;`, "and", "plus", "with", ":" or "(". The next fact then reads as one more reason, an extra condition, or a sub-item (K1–K6, K11, K16–K20, K24). All values and blocks stay right. 05 says a neutral word "cannot state a cause" | `python tests/p8_token_adv8.py 03_software/src` → K1–K6, K11, K14, K16, K17, K19, K20, K24 | Keep sentence breaks: if the template's gap between two tokens contains ".", require "." in the reply's gap too. Checked with my cases: that stops 12 of them (all but K14), and my good set still passes except G21 ("⟦F4⟧, and ⟦F5⟧"). Alternatively put the reason list and counterfactual in brackets inside their facts. Soften the 05 sentence either way |
| P8-m-2 | minor (process) | Software | `nlp.py:53` `PROMPT_VERSION = "p2-tokens"`; `deploy/DEPLOY_AZURE.md` §4b | The D98 change did not bump the prompt version, so the cache keys are the same as D97's and the running version cannot be checked. §4b does not require a fresh `make_package.sh` + deploy from HEAD before the key is added. The local zip is pre-D97 | `grep PROMPT_VERSION deploy/build/app/nlp.py` → `"p1"` | Bump to e.g. `"p3-d98"`. In §4b: "redeploy from current HEAD first (§5), then check `/api/v1/models` → `nlp.prompt_version` = p3-d98, then add the key" |
| P8-m-3 | minor | Software | `nlp.py` `LEAD_IN_AUDIT` `:372`, `_WORD_RE` `:419` | 8/26 good rewordings (31 %) fall back to the template. 4 are by design; 4 avoidable: "'s" after the block, "summary"/"update" label nouns before the first token, "at the moment". Also the lead-in words "drone"/"tile" are allowed for soil and ripeness records (L1/L2: "Drone tile for block DEMO-A1: irrigate", a wrong source) | G9, G13, G19, G22; L1, L2 | Optional: add `summary update` to `LEAD_IN`; allow "drone"/"tile" only for `ganoderma_screening`. Template fallback is safe, so this does not block anything |

Observations (no action needed):
- `status` echoes one rejected word or character (not rendered, ASCII `repr`).
- Full-width letters pass via NFKC and are shown full-width.
- The overridden-ripeness template shows the model's advice next to the human's override ("unripe (reviewed: a person overrode this to ripe). Not ready — …"). That comes from the template, not the LLM. It is correct as a record, but a supervisor may want the advice to follow the override. Lead's call.

## 7. Verdicts

**(a) Azure deploy ready: YES.**
- pytest 873 + 1 opt-in skip; smoke passed; GEE 17/17 + 20/20.
- With no key, every summary is the template.
- Build the zip fresh with `make_package.sh` from HEAD. The local `deploy/sawitsense.zip` is stale (pre-D97).

**(b) Safe to add `SAWIT_LLM_API_KEY` now: YES, but only on an app deployed from HEAD ≥ `febd17e`.**
- 0 leaks in 94 must-reject cases plus the P7 set. S-33 is clean. Shown text = checked text. `grafilab_check` is clean.
- The P7 majors are fixed.
- Only minors remain:
  - P8-m-1: awkward appending of self-naming facts;
  - P8-m-2: version / process;
  - P8-m-3: usability.
- Before adding the key: redeploy from current HEAD (§5), then run `grafilab_check.py` on a hotspot (§4a).
- Fixing P8-m-2 (version bump + §4b line) first would make the deployed version checkable. It is recommended, not required.

**(c) Earth Engine run still ready: YES.**
- No GEE change since pass 7; 17/17 + 20/20 on a HEAD snapshot.
- Run Option B first, as in P6 §6.

Next: after the key is added, record the first real `grafilab_check.py` step-3 output and `/summary/estate` source on the Azure URL. Re-run `p8_token_adv8.py` if Software changes P8-m-1/m-3.

# SW Verification: D70 pass 7 (D97 placeholder-locked phrasing)

> Date: 14 Dec 2026. Code under test: repo HEAD `8f3b036` (Software's D97 commits 8324c03, 2604cbd, 8f3b036). GEE checks ran on a `git archive` snapshot in my scratch area.
> Rules followed:
> - No network to Grafilab and no real key: local fakes on 8873 (and 8872 for `p5_transport`) only, with a fake key.
> - No Earth Engine install or login: fake `ee` only.
> - No browser was needed. The dashboard renders summaries with `textContent` / `esc()` (`app.js:209, 213, 616`), and this pass changes no UI.
> - Nothing outside `07_verification/software/` was changed.
> - Every server I started was stopped: smoke on 8875, fakes on 8872 and 8873.
>
> New scripts: `tests/p7_token_adv7.py` → `tests/pass_d70_p7_token.md`; `tests/p7_transport_tok.py` → `tests/pass_d70_p7_transport.md`.

## 1. Results

| Suite | Result |
|---|---|
| Owner `pytest -q` (`src/`, real models) | **706 passed, 1 skipped** (opt-in live test), 1 warning (Starlette httpx deprecation) |
| `smoke_test.sh` (`PORT=8875`, no key) | **SMOKE TEST PASSED**: 30 PASS, 0 FAIL |
| `p7_token_adv7.py`: 80 must-reject tokenised replies (meaning words, token look-alikes, injection echoes, empty/length/control/NFKC) | **80/80 rejected, 0 leaks** |
| `p7_token_adv7.py`: 12 meaning-changing replies built only from whole tokens + allowed connectives | **12/12 accepted** (P7-M-1, P7-M-2) |
| `p7_token_adv7.py`: 9 format oddities (bare tokens, 800 newlines, `\x1c`, full-width "Block", scare quotes, "had", a true "since" link) | 9 accepted. They are harmless: the facts and their relations stay right |
| `p7_token_adv7.py`: 22 realistic Gemini-style good rewordings | **15 pass, 7 over-rejected (32 %)** (P7-m-1) |
| S-33: prompts for 12 fixtures, incl. a review with a hostile note / `by` | **0** prompts contain a value, a review note or the reviewer name |
| `summarise()` with a stubbed `_llm` | **7/7**: an accepted reply is filled and its source is `llm:`; the cache serves the filled text; a rejected or plain-text reply gives the template; rejected facts are not asked again |
| `p7_transport_tok.py` (tokenised fake Grafilab + `grafilab_check` step 3) | **13/14**. The one failure is P7-m-2 |
| `p5_transport.py` (P5 fake) | 37/39. The 2 failures are only the old plain-text `GOOD` reply, now rejected for "token ⟦F1⟧ missing". With a tokenised reply both rows pass (`p7_transport_tok` rows 1–2) |
| `p6_gee_check.py` / `p5_gee_static.py` (snapshot) | **17/17** (P6-m-2 attribution now fixed) / **20/20** |

### Earlier guard scripts (p3–p6)
- `p3_guard_adv3` (65 plain-text cases): all rejected. That includes the 7 that P3 expected to pass.
- `p4_guard_adv4`: 24/24 rejected.
- `p5_guard_adv5`: 47/47 rejected.
- `p6_slot_adv6`: 70/70 rejected.

Every reply in these scripts is rejected with "token ⟦F1⟧ missing", because none of them is tokenised. That still confirms that a raw, untokenised LLM reply can never reach the screen. Their **good-phrasing sections no longer apply**: they over-reject 100 % for the same reason, and `p7_token_adv7` G1–G22 replaces them. The `p4` template sweep still applies: 214/214 app templates are accepted (`text == template`).

## 2. Design review (`nlp.py`, read independently)

- **Values never leave the server.** `prompt_messages()` (`nlp.py:436`) sends only `tokenise(f).text`, which is fixed template words plus ⟦Fn⟧, and the fixed hints. Block IDs are regex-checked (`:121`), and review `override_action` is checked against an allowed list (`main.py:384`). Notes, `by` and `reason` never enter the facts (`:137–140`). My S-33 check found no value in any prompt.
- **The only path to the screen is `guard()` and then `fill()`** (`:601–611`).
  - A reply with any missing, repeated, unknown, glued or look-alike token is rejected: 24/24 token cases.
  - Any digit, non-ASCII character, Cf character, `?`, `!`, `*`, `<`, `{` or `/` outside the tokens is rejected.
  - A word outside `CONNECTIVES` is rejected.
  - The template-equal shortcut (`:404`) only returns the template itself.
  - No partly-checked or raw text reaches `/summary` or the dashboard.
  - One small echo: the rejection reason in the JSON `status` field quotes one word or character of the rejected reply, e.g. `guard-rejected:negation 'ignore' …`. It is not rendered and is ASCII only. This is an observation, not a defect.
- **`CONNECTIVES` audit** (`:306–311`). None of these words is allowed: a negation, hedge, quantifier, comparative, "instead", "unless", "except", "only", "never", "already", "no need", "too", "still", "yet", "but", "if", "or", "before", "after". All 36 insertions (B1–B36) were rejected.
  - What the list *does* allow is **relational words**: `because since so given as thus hence therefore while where`.
  - It also allows **role nouns**: `reason(s) result recommendation recommended note grade graded`.
  - These words let a reply state a relation between whole facts that the facts do not support (§3).
- **Ordering constraints** (`after`) exist for only two pairs: drone "Send the suspects" after the suspect count, and review "changing it to" after "overrode". Both hold (A14, A15). Nothing ties "N bunches at risk" to the crew shortage it belongs to.

## 3. What still gets through (all 12 accepted; text as shown on screen after `fill()`)

| # | Fixture | Accepted reply → shown | What changed |
|---|---|---|---|
| A1 | estate | "… Crew of 30 is short on DEMO-B1, DEMO-C3. Satellite screening flags DEMO-C2, DEMO-A3 for a closer look, **with 40 bunches at risk**." | The bunches at risk are tied to the satellite-flagged blocks, not the short-crew blocks |
| A2 | estate | "Soil actions: DEMO-A1 irrigate and DEMO-B3 apply lime, **with 40 bunches at risk**. …" | The bunches at risk are tied to the soil-action blocks |
| A3 | estate | "Crew of 30 is short on DEMO-B1, DEMO-C3, **DEMO-A1** irrigate; 40 bunches at risk. …" | The comma continues the list, so A1 reads as short of crew |
| A4 | estate | "**Soil actions:** Satellite screening flags DEMO-C2, DEMO-A3 …" | Wrong heading. The fact still names itself, so this one is mild |
| A5 | soil | "Block DEMO-A1: Soil moisture 24.0% < 30% threshold **because irrigate**." | Cause and effect inverted |
| A6 | soil | "Block DEMO-A1: irrigate **because Fertiliser thresholds are simulated**." | Wrong reason for the action |
| A7 | soil | "Block DEMO-A1: irrigate. **Reason: Would be OK if moisture ≥ 30%.** Soil moisture 24.0% < 30% threshold. …" | The counterfactual is labelled as the reason |
| A8 | soil | "Block DEMO-A1: irrigate, **so** the fertiliser model disagrees, …" | The model disagreement is presented as a result of irrigating |
| A9 | soil ok + override to irrigate | "Block DEMO-A1: Reviewed: override to irrigate; **the result is no action needed**." | **After a human override to irrigate, the final result reads "no action needed"** |
| A10 | ripeness + override to ripe | "Block DEMO-A1: Reviewed: override to ripe. **The result: bunch graded unripe.** Not ready — …" | Same: the human override is shown as replaced by the model grade |
| A11 | ripeness | "Not ready — re-check in about two harvest rounds (~20 days) **because Low confidence, send to a grader**." | Wrong reason |
| A12 | drone, 0 suspects | "No palm needs a ground check from this tile **because the tile is a survey image shown for illustration**." | Wrong reason. The real reason is 0 suspects |

Assessment:
- **D97 removes the wrong-value class by construction.** No number, ID, action, grade, status or negation can be changed, added or dropped: 80/80 rejected, versus 18 leaks in P6. This is a real step up.
- What remains is **relations between correct facts**:
  - a free-floating fact (bunches at risk) or a comma-continued block list can be attached to the wrong blocks (A1–A3);
  - causal connectives and role nouns can invert or invent a cause, or relabel a fact (A5–A12).
- Each reply is short, grammatical enough, and uses only the words the prompt itself lists. A9/A10 and A1–A3 change what a supervisor would act on. A5–A12 change the "why".
- The brief rates a meaning inversion through a reorder or a connective as **major**, so both items are graded major. Both fixes are small (§5).

## 4. Good rewordings (over-rejection)

15 of 22 pass (P6: 12/17). The 7 rejects fall back to the template, which is safe:

| Case | Rejected phrasing |
|---|---|
| G4 | "**Please** ⟦F2⟧ block ⟦F1⟧" |
| G6 | "Block ⟦F1⟧ **needs** to ⟦F2⟧" ("needs" is on the status deny list) |
| G10 | "Block ⟦F1⟧**'s** bunch" |
| G16 | Markdown "**\*** ⟦F2⟧" bullets (the "- " bullet is accepted, G15) |
| G19 | A preamble "Here is the **message**:" |
| G21 | "**including** ⟦F3⟧" |
| G22 | "**Today**:" |

What passes:
- a capitalised first connective;
- "For block …, the recommendation is to ⟦F2⟧ since ⟦F3⟧";
- en dash, colons and line breaks;
- the curly apostrophe in "it’s";
- "Note:".

Software's "0 % false rejects" holds for its own 18 cases. On mine the rate is 32 %, mostly from Gemini habits ("Please", markdown bullets, preambles). This is minor.

## 5. Defects (this pass)

| ID | Sev | Owner | File:line (HEAD `8f3b036`) | Issue | Repro | Suggested fix |
|---|---|---|---|---|---|---|
| P7-M-1 | **major (blocks the key)** | Software | `nlp.py:216–230` (`_parts_estate`: bunches is a separate Fact at `:228`; block lists joined with ", ") | Estate: "N bunches at risk" is a separate fact, so a reply can put it next to the satellite-flagged or soil-action blocks. A crew-short list ending in an ID can be continued by a following soil-action fact | `python tests/p7_token_adv7.py 03_software/src` → A1, A2, A3 | Merge the bunches into the crew fact ("Crew of 30 is short on DEMO-B1 and DEMO-C3, with 40 bunches at risk"). Close every block list inside its fact with "and", or end each list fact with its role, so a following token cannot extend it |
| P7-M-2 | **major (blocks the key, unless the Lead accepts it)** | Software (+ Lead ruling) | `nlp.py:306–311` (`CONNECTIVES`: `because since so given as thus hence therefore while where`, `reason(s) result recommendation recommended note grade graded`); `:174` "Reason: " and `:185` "bunch graded " sit outside the facts; `:211` the review status is a separate fact | Relational connectives and role nouns let a reply invert or invent a cause (A5, A6, A8, A11, A12) or relabel a fact (A7). Most important: after a human override, "the result is ⟦no action needed⟧" (A9, A10) | A5–A12 | **Option 1:** remove these words from `CONNECTIVES` and move "Reason:", "bunch graded" and "The result" wording into the facts. That costs more template fallbacks: G2, G3, G13, G18, G20 would also be rejected. **Option 2:** allow a causal word only in the form "⟦action⟧ because/since ⟦reason⟧" or "because ⟦reason⟧, ⟦action⟧", checked by token hint. Bind the review status into the decision fact ("… (a person overrode this to irrigate)"). Drop `result`/`recommend*`. **Option 3:** the Lead accepts wrong *reasons* as residual risk (values and actions are always right). Even then, fix A9/A10 (review binding) |
| P7-m-1 | minor | Software | `nlp.py:306` (`CONNECTIVES`), `_OUTSIDE_OK` `:348` | 7/22 realistic good rewordings fall back to the template (32 %): "Please", "needs to", "'s", "* " bullets, a "Here is the message:" preamble, "including", "Today:" | G4, G6, G10, G16, G19, G21, G22 | Add `please including`; accept "* " like "- " at the start of a line; optionally strip one leading "Here is …:" line before the check |
| P7-m-2 | minor | Software | `tools/grafilab_check.py:183` (`_token_round_trip`; `_call` catches only URLError/OSError) | Step 3 is documented as informational and should "never change the exit code". But a 200 with a non-JSON body (e.g. a gateway HTML page) raises `JSONDecodeError`, prints a traceback and exits 1 after steps 1–2 passed. The key is not printed. Step 2 has the same weakness (pre-existing). Other step-3 cases all exit 0 without leaking: 429, 500, empty, list content, plain text, accepted | `python tests/p7_transport_tok.py 03_software/src 8873` → "step 3 non-JSON 200" | Wrap the step-3 body in `try/except Exception` and print "step 3 skipped (<class>)". Do the same for step 2's JSON decode |
| P7-m-3 | minor (docs) | Software | `03_software/README.md:40` (status table); `05_api_spec.md:158` | The README status row still says "allowlist guard (D92) + slot/role binding (D96) … Next: SW Verification pass 6". 05 says the model "cannot change [a fact]; it can only change the order of whole, correct fact phrases and the words between them". That is true for values, but it should also say that the order and the connecting words can still state a wrong link between facts (P7-M-1/M-2), unless those are fixed | read | Update the README row to D97 / pass 7. After the M-1/M-2 ruling, state in 05 what the check does and does not guarantee |

Observations (no action needed):
- `\s` lets ASCII separators `\x1c–\x1f` and hundreds of newlines through (E6, E8). The text is inside the 900-character cap and is rendered with `textContent`, so it is cosmetic.
- NFKC folding lets full-width "Ｂｌｏｃｋ" through. It is shown as typed and is harmless.
- `status` echoes one rejected word (§2).

### Docs check
- 05 summary rules, 07 NLP row, DEPLOY_AZURE §4b ("only after pass 7", step 3 informational) and the README D97 checklist describe the implementation correctly. The exceptions are P7-m-3 and the 0 % figure (Software's own set).
- `grafilab_check.py` step 3:
  - It sends the real app prompt with tokens and no values. I checked the request body: no "DEMO-A1" and no "24.0".
  - It never prints the key. I checked 8 runs.
  - It runs only after step 2 succeeded.
  - It keeps exit 0 in every case except P7-m-2.

## 6. Verdicts

**(a) Azure deploy ready: YES.**
- pytest 706 + 1 opt-in skip; smoke 30/30; GEE static 20/20.
- No deploy-path change. With the key unset, every summary is the template, which is always correct.

**(b) Safe to add `SAWIT_LLM_API_KEY` now: NO, but close.**
- **Wrong values can no longer reach the screen:** 80/80 rejected, S-33 clean, no raw or partly-checked text reaches the API.
- But 12 accepted replies change meaning only by reordering whole facts and using allowed connectives:
  - bunches at risk tied to the wrong blocks (P7-M-1);
  - inverted or invented causes, and "the result is no action needed" after a human override to irrigate (P7-M-2).
- Say yes when:
  - P7-M-1 is fixed (one fact merge);
  - P7-M-2 is fixed (option 1 or 2), or the Lead accepts wrong-*reason* risk and only the review binding (A9/A10) is fixed;
  - `p7_token_adv7.py` shows 0 of A1–A12 accepted (A4 is optional) with ≥ 15/22 good.

**(c) Earth Engine run still ready: YES.**
- `p6_gee_check` 17/17: the attribution is now Descals et al. 2024 in the footer, the `ndvi_estate.py` source string and RUN_EARTH_ENGINE.
- `p5_gee_static` 20/20.
- Coach: run Option B first, as in P6 §6.

Next pass is triggered by the P7-M-1/M-2 fix or a Lead ruling: re-run `p7_token_adv7.py`, `p7_transport_tok.py` and pytest. After that, the first real `grafilab_check.py` step-3 output.

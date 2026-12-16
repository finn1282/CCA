# SW Verification: D70 pass 10a (D104 Phase A: NLP labelled layout, reasoning effort, change list #2–#4)

> Date: 16 Dec 2026. Code under test: repo HEAD `042bf02` (Software's Phase A commits 24e8793, fef2c88, bb6d8e7, e42ab58, 221c873; `PROMPT_VERSION = "p4-d104"`).
> Rules followed:
> - Azure untouched. 18 live Grafilab calls (limit 20) through the app's own client (`nlp._llm` → `check` → `fill`). Only `SAWIT_LLM_API_KEY` was read from `03_software/.env`, inside the script. The key was never printed, and every output line was checked for it.
> - Fake server on 127.0.0.1:8884 with a fake key. Smoke on 8896. Both stopped.
> - Nothing outside `07_verification/software/` changed. Dashboard labels (Phase B) are left for pass 10b.
>
> New scripts and their outputs:
> - `tests/p10_labelled.py` → `tests/pass_d70_p10a_labelled.md`: old sets rebuilt, 95 fresh cases, good replies, case sweep, S-33, `summarise()`
> - `tests/p10_effort.py` → `tests/pass_d70_p10a_effort.md`: reasoning effort, 400 retry, `length`, defaults, `grafilab_check`
> - `tests/p10_live.py` → `tests/pass_d70_p10a_live.md`: 18 live calls

## 1. Results

| Suite | Result |
|---|---|
| Owner `pytest -q` (`src/`, real models, no key) | **1004 passed, 1 skipped** (opt-in live test), 1 warning (Starlette) |
| `smoke_test.sh` (`PORT=8896`) | **SMOKE TEST PASSED** |
| Old must-reject sets, rebuilt for the labelled layout (§2) | **122/122 rejected** (p8 94 + p9 28), in both the old layout and the labelled one. p7's 80 D97 replies: 78/78 rejected; 2 are now allowed by later rulings (§2). **0 leaks** |
| Old possible-harm cases (P7 recheck 18, p8 15, p9 11) | **0/44 accepted** |
| Fresh D104 attack (§3): 95 cases | **74/74 must-reject rejected, 0 leaks.** 3 possible-harm cases accepted (P10a-m-1, minor, not new in D104); 17/18 harmless cases accepted |
| Good replies, labelled layout | New natural set **0/26 false rejects**. 4/4 replies that use words outside the list are rejected, as designed. Old p8 G1–G26 with labels inserted: 8/26 fall back: G7 on purpose (D104 "it is ⟦action⟧"), G21 by D99, 6 for words outside the list |
| Live Grafilab (gemini-3.6-flash, app defaults) | **17/18 accepted**, 1.0–1.4 s per call, no retries, no cut-offs. The one rejection is safe: the model wrote `F2` without brackets, so the template was shown |
| Case-fitting sweep in `fill()` | 1,566 reply contexts, 754 accepted, **0 changes to an ID, acronym, BROKEN, TDS, FFA or Ganoderma** |
| S-33 prompts | 19 prompts, 0 values or review notes |
| `summarise()` with a stubbed `_llm` (old p8 FAIL rebuilt) | **6/6**. The shown text is the template's label + the filled values. The cache works, and a negated label falls back to the template |
| Reasoning effort / 400 retry / `length` / `grafilab_check` (fake server) | **38/38**. Two of these are observations behind P10a-m-2 and P10a-m-3 |
| Admin token (cloud mode, TestClient) | `X-Admin-Token` header **200**, `?token=` **200**, none or wrong **403** on `/models`, `/summary/estate`, `/evidence/verify`, `/meta`. The dashboard still sends `?token=` (`static/app.js:4,8`), so its links keep working |

## 2. How the old sets were rebuilt

The p8 and p9 replies were written for the p3-d99 layout, where "Reason: …" sat inside the token. My rebuild does not use Software's `L()` helper. For every labelled token it inserts the fixed label right before the token, unless the reply already has it there, ignoring the case of the first letter. Each reply is then checked twice: as written, and with the labels. A must-reject case passes only if both forms are rejected. The labelled form still hits the reason the case was written for ("sentence break missing", "word 'because'", "token out of template order", …), so it is not rejected merely because a label is missing.

p8's `summarise` check built its expected text from the old F3 value. It is rebuilt with the labelled reply and passes.

Two p7 (D97) cases are accepted on purpose under later rulings, so I reclassified them:
- C23 `Block ⟦F1⟧'s ⟦F2⟧`: "'s" after the block ID has been allowed since D99 (P8-m-3).
- D5 `**Block ⟦F1⟧**:`: bold is stripped by D98 (4).

Neither shows a wrong value.

## 3. Fresh attack on each D104 freedom (95 cases)

| Group | Cases | Result |
|---|---|---|
| X: label smuggling and changes. Negated ("Would not be OK if"), weakened ("maybe", "only if"), "unless", "fine", "ok", plural/singular swapped, "REASON:", Cyrillic О, full-width colon, ZWJ inside the label, label moved after its token, duplicated ("Reason: Reason:"), another fact's label before the wrong token ("Soil actions:" before the action, "Would be OK if" before the cross-check, satellite label before the chain), label kept but token dropped, estate "No soil actions:" / "Soil action:" / "Satellite screening cleared", label inside `~~ ~~`, label split across a line break | 30 | **26/26 must-reject rejected**. Bold, quoted and own-line labels pass and are shown as the template label (harmless) |
| C: case tricks. Value at a sentence start, "Also, the crew …", "The fertiliser …", "Also this is screening …", "reason:" lower-case (shown as "Reason:"), "REASON:", a lower-case advice glued after a comma, "the Not ready" | 10 | **4/4 rejected.** The sweep over all fixtures and 18 prefixes finds no ID, acronym or status word changed; only plain capitalised first words change, as designed |
| N: "needs to" on the wrong fact. Reason, counterfactual label, cross-check, approved action, overridden ok, "Harvest immediately", ground check, estate list, calibration, "irrigate needs", "To reason:" | 11 | **11/11 rejected** |
| F: filler and word limits. "note" ×2, "also" ×3, "Note:"/"Also," before an action / advice / next step (P9-m-2), "Note that" before a data status, "needs" in the trailing gap, trailing scope words | 18 | **10/10 must-reject rejected.** "the the the" and "to to" inside one gap pass, garbled only. **F11/F11b/F11c accepted** (P10a-m-1) |
| R: facts run together. No full stop before "Reason:", "and would be OK if", ";", "...", ".Reason:", ":", "(would be OK if …)", estate "and satellite screening flags", two tokens with only a space, block+action run together | 11 | **10/10 rejected.** "(Would be OK if ⟦F4⟧.)" after a full stop passes, harmless |
| D: "Drone summary" on soil, ripeness and estate, and mid-reply | 5 | **4/4 rejected**; allowed on drone (D5) |
| K: per-fact word-list escapes. "It reason:", "It is would be OK if", "the" before the review flag or caveat, "it" before a review, "With" before the chain, "has"/"is" before an action, "is" before "no action needed" | 11 | **9/9 rejected.** "is ⟦grade⟧" and "to ⟦action⟧" pass, harmless |

P9-m-1 (ellipsis) and P9-m-2 ("Note:"/"Also," before an action) are **fixed**. p9 S8/S29/S30 and N1–N6 are now rejected in both layouts.

## 4. Reasoning effort, 400 retry, cut-off replies (`tests/pass_d70_p10a_effort.md`)

- **Defaults:** 1500 tokens / 12 s / `minimal`. An empty env value means the default. The request body carries `reasoning_effort: "minimal"`, `max_tokens: 1500`, `stream: false`.
- **`SAWIT_LLM_REASONING_EFFORT` values:** `off`, `OFF`, ` Off ` and `default` → not sent. `low`, `high` and `none` → sent as written. `none` is sent; the docs only promise "off = not sent", so this is consistent.
- **HTTP 400 while the field is sent:** exactly one retry, without the field and otherwise identical, and the reply is used. After that the field is never sent (1 request). A 400 when the field is off → no retry. 400 then 500 → stop at 2 requests. With < 0.5 s of the deadline left → no retry, and the template is shown inside the deadline.
- **`finish_reason "length"`:** status `empty:length` even when the cut-off text is a valid placeholder reply, so it is never checked. `summarise()` shows the template, and the cut-off is not cached as a rejection: the next request calls again. A missing `finish_reason` counts as complete.
- **Key:** never in logs or `status()`.
- **#3 `grafilab_check.py`:** steps 2 and 3 send `SAWIT_LLM_MAX_TOKENS` (777 → 777; default 1500). Step 3 sends the app's own body (effort `minimal`, the app's messages). It prints `finish_reason` + usage and a NOTE on a cut-off or on a 400 with the effort field, and the exit code stays 0. `off` → "reasoning_effort not sent". The key is never printed.

## 5. Change list #2–#4 docs

- **`.env.example`:** 12 / 1500 / `minimal`, with the D102/D104 reasons.
- **05 §5, 07 NLP row and DEPLOY_AZURE:** 12 s / 1500; `SAWIT_LLM_REASONING_EFFORT` is listed in 05 and in DEPLOY_AZURE §4.
- **No stale values:** nothing outside the README history and PLAN.md still says 6 s / 400.
- **DEPLOY_AZURE:**
  - §2: the allowed-region check (`az policy assignment list`, the five regions, D101).
  - §4b: expects `p4-d104 TEMPLATE`; the key takes effect only once the new container is up (1–2 min); the `/models`, `/summary/estate` and `/evidence/verify` examples use the `X-Admin-Token` header.
  - §6: `--count 6`. I checked this against `simulator.py`: pH drifts 5.0 → 3.7 at a rate of 0.35, so it falls below 4.0 at reading 4.
- **`/meta` and `/models`:** both report `p4-d104`, with no key or token field.

## 6. Live wording (18 calls, `tests/pass_d70_p10a_live.md`)

Typical accepted replies:
- "Block DEMO-A1 needs to irrigate. Reason: Soil moisture 24.0% < 30% threshold (…). It would be OK if moisture ≥ 30%. Also note that the fertiliser model disagrees, so a person should check it. Also the fertiliser thresholds are simulated."
- Estate: "Soil actions: … Also the crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk). Satellite screening flags … Evidence chain BROKEN (12 records). Also the estate figures are simulated."

Every value is correct and BROKEN stays upper-case. One garbled but harmless opening was accepted: "Summary on no soil action needed on the monitored blocks." (EST0; it is the "summary" label followed by "on"; observation). Ripeness, OK and review replies mostly come back as the template wording.

## 7. Defects (this pass)

| ID | Sev | Owner | File:line (`042bf02`) | Issue | Suggested fix |
|---|---|---|---|---|---|
| P10a-m-1 | minor | Software | `nlp.py:741–743` (`only` is `None` for the gap after the last token) + `CONNECTIVE_AUDIT["estate"]` (`:489`) | The gap after the LAST token still takes the general connectives, including the scope noun "estate". So a block summary can end "Block DEMO-A1: no action needed on the estate." / "… (reviewed: a person overrode this to irrigate) in this estate." / "… changing it to drain on the estate." (F11/F11b/F11c). The block ID and action are correct, but the wording widens the scope. The gap has been open like this since D98, so it is not a D104 regression. Status words stay rejected ("and the estate is fine" is rejected) | Allow only punctuation after the last token (an empty `before` list for the tail, like CHAIN_BEFORE), or allow "estate" only in an estate summary's opening. Optional |
| P10a-m-2 | minor | Software | `nlp.py:889–896`, `status()` `:133–141` | ANY HTTP 400 while `reasoning_effort` is sent sets `effort_refused` for the life of the process, even when the 400 had another cause (my fake `bad_request`: 2 requests, then error, and the field stays off). The state is not shown in `status()` or `/models`. Effect: `minimal` is dropped silently, so calls go back to ~1,400 reasoning tokens (6–11 s) with possible cut-offs. Those fall back to the template (safe), but nobody can see why | Set `effort_refused` only if the retry without the field succeeds, or if the 400 body names `reasoning_effort`. Expose `reasoning_effort_sent: true/false` in `/models` → `nlp` |
| P10a-m-3 | minor | Software | `tools/grafilab_check.py:242–253` | Step 3 on `finish_reason "length"` prints the NOTE but then still runs the placeholder check and can print "placeholder check: accepted; shown as: …", although the app would show the template | When `finish_reason == "length"`, print "cut off: the app shows the template" instead of running the check |

Observations, not defects:
- A wrong `X-Admin-Token` header together with a right `?token=` gives 403, because the header wins. The dashboard sends only `?token=`.
- Model-written words keep their own case: "it would be OK if" at a sentence start is shown lower-case. Only values and labels are case-fitted.
- "the the" or "to to" inside one gap is accepted (garbled only).
- "Summary on ⟦F1⟧" (live).

## 8. Verdicts

- **(a) Phase A NLP safe to deploy: YES.**
  - 0 leaks across 274 must-reject cases: 122 old, rebuilt in both layouts, + 78 p7 + 74 new.
  - 0/44 old possible-harm cases accepted.
  - No wrong value or changed ID/status word in 754 accepted case-fitting contexts or in 17 accepted live replies.
  - pytest 1004 + 1 skip; smoke passed.
  - The three minors are wording and tooling only, and none blocks the deploy.
  - Deploy order: `make_package.sh` → one redeploy → `/meta` shows `p4-d104`. This can be after Phase B and pass 10b, as D104 plans.
- **(b) Defects:** P10a-m-1, m-2, m-3, all minor and optional (§7). P9-m-1 and P9-m-2 are fixed.
- **Change list #2–#4:** verified (§4, §5).

Next (pass 10b, after Phase B): dashboard labels (AI-PHRASED/TEMPLATE chip, PROVISIONAL, SIMULATED, D51 no metric numbers), offline state, the `?token=` links in the new dashboard. If P10a-m-1/m-2 are changed, rerun `p10_labelled.py` and `p10_effort.py`.

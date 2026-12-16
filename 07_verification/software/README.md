# 07_verification/software: README

## Status
**D70 pass 10c (D110 fix round) is complete (`PASS_D70_P10c.md`).** HEAD `eeb64a2`: pytest 1016 + 1 skip, smoke passed, p10_labelled 274/0 leaks, p10_effort 42/42; P10b-m-1/m-2/m-3 fixed; 0 external requests, D51/anchors/token unchanged. **Verdict: package + redeploy from HEAD: yes.** No open defects.

Earlier status (D70 pass 10b):
**D70 pass 10b (Phase B dashboard + P10a minors) is complete (16 Dec 2026, `PASS_D70_P10b.md`).** Code at `09b177c`.
- pytest **1013 + 1 skip**, smoke passed. `p10_labelled.py` 274 must-reject, 0 leaks (P10a-m-1 fixed); `p10_effort.py` 42/42 (m-2, m-3 fixed; `nlp.reasoning_effort_sent` in `/models`).
- Dashboard (11 headless runs, local + cloud, 1280/1920, offline, harvester 390): 0 external requests, 0 console errors, D51 clean, 7 anchors right, `?token=` kept on same origin, `?api=` ignored.
- Minors: P10b-m-1 green LIVE map pill + chips keep wording while OFFLINE; P10b-m-2 Soil series top tick overlaps title at 1920 (cosmetic); P10b-m-3 estate brief repeats a block with two soil devices (backend, pre-existing).
- **Verdict:** HEAD ready to package + redeploy: **yes**.

Earlier status (D70 pass 10a):
**D70 pass 10a (D104 Phase A: NLP labelled layout, reasoning effort, change list #2–#4) is complete (16 Dec 2026, `PASS_D70_P10a.md`).** Code at `042bf02` (`PROMPT_VERSION p4-d104`).
- Owner pytest **1004 pass + 1 opt-in skip**. Smoke **passed** (port 8896).
- Old must-reject sets rebuilt for the labelled layout (each reply checked as written AND with the fixed labels inserted): **122/122 rejected** (p8 94 + p9 28), p7 78/78, 0/44 possible-harm accepted. Fresh D104 attack: 95 cases, **74/74 must-reject rejected, 0 leaks**; 3 accepted possible-harm cases = P10a-m-1 (trailing "on the estate", minor, not new in D104).
- False rejects: new natural set 0/26; live Grafilab 17/18 accepted (1.0–1.4 s). Case-fitting sweep: 754 accepted contexts, 0 ID / acronym / status-word changes.
- Reasoning effort / 400 retry / `length` / `grafilab_check` vs a fake server: 38/38 (P10a-m-2: any 400 disables `minimal` for good and invisibly; P10a-m-3: `grafilab_check` step 3 still says "accepted" on a cut-off reply).
- **Verdict:** (a) Phase A NLP **safe to deploy: yes**; minors only. Pass 10b (dashboard labels) after Phase B.

Earlier status (D70 pass 9):
**D70 pass 9 (D99 minors recheck) is complete (15 Dec 2026, `PASS_D70_P9.md`).** Code at `d92d98a` (Software's D99 commits a6cd612…d92d98a).
- Owner pytest **915 pass + 1 opt-in skip**. Smoke **passed**. Transport 23/23.
- P8-m-1 fixed (15 → 1 accepted possible-harm cases in p8; ellipsis residual P9-m-1). P8-m-2 fixed (`p3-d99` in `/meta` and `/models`, no secrets; §4b order right). P8-m-3 fixed (per-kind lead-ins; 27 % safe false rejects).
- 0 leaks in 122 must-reject cases (94 p8 + 28 p9). K14 ("Note:" before the action) ruled **minor**, wording only (P9-m-2, optional).
- **Verdicts:** (a) Azure **yes**; (b) LLM key **yes** after redeploying from HEAD and confirming `p3-d99` (§4b); (c) EE run **yes**.

Earlier status (D70 pass 8):
**D70 pass 8 (D98 recheck) is complete (14 Dec 2026, `PASS_D70_P8.md`).** Code at HEAD `febd17e` (Software's D98 commits 3e608e4…febd17e).
- Owner pytest **873 pass + 1 opt-in skip**. Smoke **passed**. GEE 17/17 + 20/20 (no GEE change).
- P7 recheck:
  - **P7-M-1 and P7-M-2 fixed**: A1–A12 on the D98 tokens, 16/18 rejected; the 2 accepted are harmless;
  - P7-m-2 and P7-m-3 fixed (one overstatement left in 05);
  - P7-m-1 partly fixed.
- Fresh attack, 140 cases:
  - **94/94 must-reject cases rejected, 0 leaks**: 50 removed words in template order, lead-in, needs/graded placement, markdown/HTML/strikethrough/links/code/invisible characters;
  - 15 accepted "awkward append" cases, all minor (P8-m-1);
  - 31 harmless oddities.
- Shown text = checked text. S-33 is clean (20/20). Transport + `grafilab_check` 23/23: no key leak; non-JSON at steps 1–2 exits 1, step 3 exits 0.
- Good rewordings 18/26 (31 % fall back to the template, 4 of them by design; P8-m-3).
- **Verdicts:**
  - (a) Azure **yes**;
  - (b) LLM key **yes**, on an app redeployed from HEAD ≥ `febd17e`. The local zip is pre-D97, and `PROMPT_VERSION` was not bumped (P8-m-2);
  - (c) EE run **yes**.

Earlier status (D70 pass 7):
**D70 pass 7 (D97 placeholder-locked phrasing) is complete (14 Dec 2026, `PASS_D70_P7.md`).** Code at HEAD `8f3b036` (Software's D97 commits 8324c03, 2604cbd, 8f3b036).
- Owner pytest **706 pass + 1 opt-in skip**. Smoke **passed** (30/30). GEE 17/17 + 20/20 (P6-m-2 attribution fixed).
- 101 fresh tokenised replies:
  - **80/80 must-reject replies rejected, 0 leaks**: meaning words, token look-alikes, injection echoes, empty/length/control/NFKC. Wrong values can no longer reach the screen.
  - **12/12 meaning-changing reorders/connectives are accepted.** P7-M-1: bunches at risk tied to the wrong blocks, and the crew list continued with another block. P7-M-2: causal/role connectives invert or invent a cause, and after a human override a reply can say "the result is no action needed".
- Good rewordings 15/22 (32 % fall back to the template, P7-m-1).
- S-33 prompt clean (12/12).
- Transport with a tokenised reply 13/14. The one failure, P7-m-2: `grafilab_check` step 3 crashes and exits 1 on a non-JSON 200.
- P3–P6 guard scripts: every plain-text reply is now rejected; their good sets no longer apply. `p5_transport` 37/39, and the 2 failures are only its plain-text fake.
- **Verdicts:** (a) Azure **yes**; (b) LLM key **no** until P7-M-1 is fixed and P7-M-2 is fixed or accepted by the Lead (review binding A9/A10 at least); (c) EE run **yes**.

Earlier status (D70 pass 6):
**D70 pass 6 (P5 fix recheck + slot-binding attack) is complete (14 Dec 2026, `PASS_D70_P6.md`).** Code at HEAD `7c62878` (Software's P5 fixes f0a4a47…7c62878, D96).
- Owner pytest **425 pass + 1 opt-in skip**. Smoke **passed**. Transport 39/39. P5 guard 47/47, P4 24/24, P3 64/65 (D90).
- P5 recheck: B-1, m-2, m-3, m-4, m-5 **fixed**; M-1 and m-1 **partly fixed**.
- Slot binding: my 52 fresh cases in the brief's categories are **52/52 rejected** (34/52 on the P5 code). But **18 replies aimed at the binder's blind spots all pass** (P6-M-1…M-3): numbers in brackets, reversed counterfactual comparators, ok facts → "action needed", a 0-suspect tile → "Palm needs a ground check", estate roles hidden by a colon. Good phrasings 12/17 (29 % fall back to the template, P6-m-1).
- GEE: `system:time_start` kept (independent fake: 24/24 months found; the P5 mapper finds 0). The v1_2 mask (classes 1–2, other = 0) matches the catalogue. Docs order fixed. Citation should now be Descals et al. 2024 (P6-m-2).
- **Verdicts:** (a) Azure deploy **yes**; (b) LLM key **no** until P6-M-1…M-3 are fixed or the Lead accepts the risk; (c) EE run **yes** (Option B first).

Earlier status (D70 pass 5):
**D70 pass 5 (P4 fix recheck + D93 Earth Engine static check) is complete (14 Dec 2026, `PASS_D70_P5.md`).** Code at HEAD `d3263a5` (Software's P4 fixes 78ffa60…75e689e).
- Owner pytest **342 pass + 1 opt-in skip**. Smoke **passed** (30 PASS, 0 FAIL).
- P4 recheck: P4-m-1…m-4 **fixed** (redirects refused 302/307/308, https-only base, `SawitSense/0.2.6` UA, empty env = unset, `/meta` PROVISIONAL, DEPLOY_AZURE §4 order). Transport vs a local fake: **39/39**.
- P4-M-1 allowlist guard: P4 24/24 and P3 64/65 rejected as expected. **47 new adversarial replies: 28 rejected, 19 get through**, all made of fact tokens in the wrong slots (e.g. a 0-suspect tile → "5 Ganoderma suspects"; unripe → "ready"; days↔rounds). Good phrasings 12/13.
- GEE (stub `ee`, no login): output schema = what `/satellite`, D5 and the cascade read. With a synthetic satellite.json the SIMULATED labels switch to REAL DATA everywhere, and the zip carries the files. **But `ndvi()` drops `system:time_start`, so the real run would find no images (P5-B-1).**
- **Verdicts:** (a) Azure deploy **yes**; (b) add the LLM key **not until P5-M-1** is fixed or the Lead accepts the risk; (c) EE run **not until P5-B-1** (one line in .py + .js).

Earlier status (D70 pass 4):
**D70 pass 4 (pre-deploy gate) is complete (14 Dec 2026, `PASS_D70_P4.md`).** Code at HEAD `df0c2ff` (software up to `f27d0e1`), real M1 + M3/M4 models, Grafilab tested against my local fake only (no key).
- Owner pytest: **267 pass + 1 opt-in skip**; `SAWIT_LIVE_TESTS=1` live latency **pass** (soil median 7.7 ms). Smoke: **passed** (31). Contract suite: **156 · 0 · 8 obs**. `p3_api_p3.py` 42/42.
- P3 recheck: P3-M-2, m-1, m-2, m-3, m-4, m-5, m-7 **fixed**; P3-M-1 **partial** (all P3 cases rejected, but **22 of 24 fresh adversarial replies get through**); m-6 closed by D85.
- Over-rejection: 10/10 good phrasings and 214/214 app-generated templates pass the guard.
- Grafilab client vs D87/D88: **24/24** (request, 401/403/404, 429 no-retry + 10-min back-off + "TEMPLATE (LLM credits)" chip, 500 retry / `x-should-retry`, empty/reasoning-only → template, key never exposed, no key = template only). `grafilab_check.py` works against the fake.
- No metric numbers in any default GET or the rendered dashboard. Pins resolve as Python 3.12 manylinux wheels. Deploy zip runs in cloud mode; DEPLOY_AZURE §6a reset drill works. M1 PROVISIONAL on card and chips; cascade fits 1920×1080.
- **0 blockers, 1 major, 4 minors.** P4-M-1: guard still a denylist (ripeness "harvest" for unripe/underripe passes; quantifier/"safe"/"real"/"clears" reversals pass).
- **Verdict:** Azure deploy + device hookup **yes now**; adding `SAWIT_LLM_API_KEY` **not until P4-M-1** is fixed (or the Lead accepts the risk).

Earlier status (D70 Phase 3):
**D70 Phase 3 verification is complete (14 Dec 2026, `PASS_D70_P3.md`).** Code at HEAD `2489fb8` (software up to `4da985e`), real M1 + M3/M4 models, local D2 only.
- Owner pytest: **148/148 pass**. Smoke test: **passed** (31 checks). My contract suite: **156 pass · 0 fail · 8 obs**.
- Golden device test passes; firmware 0.2.6 payloads accepted unchanged. Live uvicorn: soil POST median 7.8 ms during 2 s ripeness + 2 s drone inference + stalled LLM; LLM deadline 3.01 s.
- P1 recheck: M-2, M-3, m-2, m-4, m-5 **fixed**; M-1, m-3, m-6 **partial**; m-1 **not fixed** (deferred; behaviour verified live).
- **0 blockers, 2 majors, 7 minors.** Majors:
  - P3-M-1: the guard still misses in-scope reversals (negation in the next sentence, deferral, "do not harvest", "almost/too ripe", drone "no Ganoderma", lower-case IDs). Blocks enabling the LLM (C3) only
  - P3-M-2: metric numbers bypass the S-27 gate via `/meta` (M1 incl. unexported D2 0.92) and `/screening` (M3/M4)
- SW-P14 claim reproduced through the serving path: D2 FFBtest n = 81, accuracy 0.346, ripe recall 0.06 (28/36 ripe → underripe). Not ruled; stakeholder decides.
- **Verdict:** ready for the software coach and the Azure deploy with template summaries. Fix P3-M-2 before the presentation and P3-M-1 before setting `SAWIT_LLM_*`.

Earlier status (D70 Phase 1, partial):
**D70 Phase 1 code review is partial (13 Dec 2026, `PASS_D70_P1.md`).** It stopped early at the Lead's request. Code reviewed as of `55c1298` plus the drone commits; Phase 2 `21af38a` was not reviewed.
- Owner pytest: **102/102 pass** (59 in src/tests, 43 in tests). Smoke test: **24/24**.
- The golden device-contract test passes on the pre-D70 code. The latency test fails there and passes now. A live uvicorn check gives soil POST ≈ 10 ms during a 3 s inference plus a stalled LLM, and the LLM deadline holds at 3.01 s.
- S-27, S-28, S-30, S-31, S-32, S-35 (notebook), S-36 (route order and whitelist) and S-38 are closed. S-33 is partly closed.
- **0 blockers, 3 majors, 6 minors.** Majors:
  - M-1: the guard misses meaning reversals ("irrigation is not needed", "over-ripe", "not ripe", invented blocks)
  - M-2: review notes reach the LLM prompt through the review record's `reason`
  - M-3: `/models` returns 500 once the notebook's `m34_drone.json` (licence dict) is in place
- Not yet checked: deploy docs and env-var list, secrets grep, Ultralytics pin, M1 notebook sync, browser check, Phase 2.

Earlier status (D70 plan review):
**D70 plan review is complete (13 Dec 2026, `PASS_D70_PLAN.md`).** It is a review of the plan only, because no D70 code exists yet. It covered PLAN §7, SW-P9…SW-P13, 07 and the README (commits `402a394`, `f8470e2`, `2b96721`, `d395120`), checked against src/, training/, deploy/ and the firmware.
- Owner pytest: **35/35 pass**.
- Endpoints the plan calls existing: all exist. The device response is fixed-key, so v0.2.6 stays frozen.
- The DigiCert Global Root G2 pin on both nodes verifies against the live `*.azurewebsites.net` chain (13 Dec 2026).
- B1, F1 and cost claims check out against Microsoft docs and the retail price API.
- **0 blockers, 3 majors, 9 minors (S-27…S-38).** Recommended rulings: all five proposals ACCEPT with changes.

Earlier status (Pass 3):
**Pass 3 is complete (24 Nov 2026).** It retested S-16…S-25 and D50 at HEAD `3cce551` (software `277b3cc` + `2252139`) against INTERFACES **v0.2.6**. It used the existing `03_software/.venv`, local D2 only, and no downloads.

Results:
- **Pass 2 defects:** all 10 (S-16…S-25) are **closed**. Pass 1's 15 were closed earlier.
- **Owner suite:** 34/34 `pytest` pass, and the asserted smoke test passes.
- **`contract_test.py`:** 164 checks, giving **156 pass · 0 fail · 8 pass (obs) · 0 blocked**.
- **M1 serving-path metric:** reproduced exactly, **0.9136 on n = 81**, identical confusion matrix. The dedupe covers all of my leaked pairs.
- **Deploy package:** built from a scratch copy and run with the guide's startup command in cloud mode. The model is in the zip, the journal is DELETE, and a 9 MB photo is downscaled and graded.
- **Dashboard:** checked visually in the browser (D53, own tab, closed afterwards). Everything renders, Verify chain ✔, and "offline" shows when the backend stops.

## Latest pass
`PASS_D70_P10c.md` (D110 fix round). Before it: `PASS_D70_P10b.md` (Phase B dashboard), `PASS_D70_P10a.md` (D104 Phase A), `PASS_D70_P9.md` (D99 minors), `PASS_D70_P8.md` (D98 recheck), `PASS_D70_P7.md` (D97 placeholder-lock recheck), `PASS_D70_P6.md` (P5 recheck + slot-binding attack + GEE v1_2), `PASS_D70_P5.md` (P4 recheck + D93 GEE static check), `PASS_D70_P4.md` (P3 recheck + pre-deploy gate), `PASS_D70_P3.md` (Phase 3 verification), `PASS_D70_P1.md` (Phase 1 code review, partial), `PASS_D70_PLAN.md` (plan review). Latest test pass: `PASS_3_REPORT.md`. Earlier passes: `PASS_2_REPORT.md`, `PASS_1_REPORT.md`.

## Open defects
**Pass 10c:** none open (P10b-m-1…m-3 fixed).

**Pass 10b (PASS_D70_P10b):** P10b-m-1 (`static/app.js:575–576`, `:337`, `setConn`: LIVE layer pill / summaries / chain chips unchanged while OFFLINE), P10b-m-2 (Soil series y-tick over title at 1920, cosmetic), P10b-m-3 (`nlp.estate_facts` repeats a block with two soil devices). P10a-m-1…m-3 fixed. Rerun dashboard: `node tests/p10b_cdp.mjs <url> <w> <h> <outdir> <label> [server_pid]`.

**Pass 10a (PASS_D70_P10a):** minors only. P10a-m-1 (`nlp.py` the gap after the last token takes the general connectives incl. "estate": "Block DEMO-A1: no action needed on the estate"), P10a-m-2 (`nlp.py:889–896` any HTTP 400 sets `effort_refused` for the process lifetime; not shown in `/models`), P10a-m-3 (`grafilab_check.py:242–253` cut-off reply still checked and reported "accepted"). P9-m-1 and P9-m-2 fixed. Rerun: `python tests/p10_labelled.py <src>`, `python tests/p10_effort.py <src> 8884`.

**Pass 8 (PASS_D70_P8):** minors only.
- P8-m-1: an open fact (the "Reason:" list, the counterfactual's "if" clause, the "Soil actions:" list) can be continued by the next fact with `;` / "and" / "plus" / "with" / ":" / "(". The 05 sentence "cannot state a cause" overstates. Fix: keep the template's sentence breaks.
- P8-m-2: `PROMPT_VERSION` is still `p2-tokens` (same cache keys; the deployed version cannot be checked), and §4b does not require a redeploy from HEAD before the key.
- P8-m-3: 31 % false rejects. Also "Drone tile for block" is allowed on soil and ripeness records.
- P7-M-1, P7-M-2, P7-m-2 and P7-m-3 are fixed; P7-m-1 is folded into P8-m-3.

**Pass 7 (PASS_D70_P7):** P7-M-1 (estate: "N bunches at risk" is a separate fact, and block lists can be continued; `nlp.py:216–230`). P7-M-2 (relational connectives and role nouns in `CONNECTIVES` `nlp.py:306–311`: inverted/invented causes, "the result is ⟦no action needed⟧" after an override). Both are major and block the key, unless the Lead accepts the residual risk for M-2. P7-m-1 (32 % over-reject), P7-m-2 (`grafilab_check.py:183` non-JSON 200 → traceback, exit 1), P7-m-3 (README status row and 05 wording). P6-M-1…M-3 and P6-m-1 are superseded by D97 (the wrong-value class is closed); P6-m-2 is fixed.

**Pass 6 (PASS_D70_P6):** P6-M-1 (soil/ripeness: bracketed/listed numbers unbound, counterfactual comparator reversible, ok → "action needed", "confidence low", "not not ready"), P6-M-2 (drone: "suspects"/"needs a ground check" without a number on a 0-suspect tile, "N palms … as suspects"), P6-M-3 (estate: `:` split hides role words, action lists check only the first ID, IDs next to "bunches"): all three major and they block the key. P6-m-1 (29 % over-reject), P6-m-2 (v1_2 citation is Descals et al. 2024, the app says 2021). Pass 5 items: B-1, m-2…m-5 closed; M-1/m-1 superseded by P6-M-1…M-3.

**Pass 5 (PASS_D70_P5):** P5-B-1 blocker for the EE run only (`gee/ndvi_estate.py:78–82` + `.js`: `normalizedDifference` drops `system:time_start`, then `filterDate` finds nothing). P5-M-1 major (guard: numbers/words from the facts in the wrong slots; blocks the key). P5-m-1 (direction words / role swaps), P5-m-2 (zero-width chars), P5-m-3 (M5 "z against the estate" label), P5-m-4 (no doc says rebuild the zip after the EE run; "just reload" wrong because of `lru_cache`), P5-m-5 (`BIOPAMA/GlobalOilPalm/v1` deprecated → v1_2). All P4 items are closed.

**Pass 4 (PASS_D70_P4):** P4-M-1 major (guard denylist: 22/24 fresh reversals pass; blocks adding the LLM key). P4-m-1 (urllib forwards the Bearer key on a redirect; default UA), P4-m-2 (`.env.example` empty `SAWIT_DEVICE_KEYS=` → local 401), P4-m-3 (`/meta` `provisional: false` vs PROVISIONAL label), P4-m-4 (DEPLOY_AZURE required settings block sits under §4b). Of Phase 3, only P3-M-1 remains (superseded by P4-M-1).

**Phase 3 (PASS_D70_P3):** P3-M-1, P3-M-2 major; P3-m-1…m-7 minor (estate facts take a device block_id unfiltered; estate brief calls the LLM every 30 s; real-uvicorn latency test missing; shipped M1 meta lacks `test_n`; 05/07/RUN_M34 doc drift; 06 §9 vs 07 §4 demo photos; unpinned requirements). They supersede the open P1 items (M-1 → P3-M-1, M-2 residual → P3-m-1, m-1 → P3-m-3, m-3 → P3-m-2, m-6 → P3-m-4).

**Phase 1 (PASS_D70_P1):** M-1, M-2 and M-3 are major. m-1…m-6 are minor (latency tests use separate event loops; LLM lock released while a call is still running; LLM call on every auto-selected record; temp files left on failure; M1 fetch has no `--fail` and D2 no checksum; no `test_n` in the M1 meta). S-33 stays partly open. Of the plan-review defects, S-27, S-28, S-30, S-31, S-32, S-36 and S-38 are closed by the code. S-29, S-34 and S-37 are not yet rechecked.

Plan-review list (status at the time of the plan review):
**13 open: 3 major, 10 minor, 0 blockers.**

| ID | Sev | Owner | One line |
|---|---|---|---|
| S-27 | major | Lead → Software | SW-P10 metric numbers on the dashboard and the 07 "Q&A only" line conflict with D51. Needs a ruling and a verification gate |
| S-28 | major | Software | New drone and LLM work must stay off the device path: no inference inside `db._lock`, sync handlers, total LLM deadline, latency test |
| S-29 | major | Software | Estimates are low (B6, B2). The MVP should prove the existing soil and camera flows end to end on Azure with the devices first |
| S-30 | minor | Software | Plan uses evidence kind `drone_screening`; MSPO mapping and 05 use `ganoderma_screening` |
| S-31 | minor | Software | Planned pH band (> 5.5 amber) contradicts INTERFACES §4 (4.2–6.5 ok) |
| S-32 | minor | Software | Polling budget: `evidence_count` changes on every soil POST, so throttle coverage and verify |
| S-33 | minor | Software | NLP guard is partial (normalisation, negation, causes). Review records should store the summary hash. Exclude free-text notes |
| S-34 | minor | Software | `az webapp stop` does not stop B1 plan billing |
| S-35 | minor | Software | AGPL applies to YOLOv8n-derived weights even without `ultralytics` at runtime |
| S-36 | minor | Software | `/infer/drone`: body split, tile whitelist, route order, cascade cache |
| S-37 | minor | Software | 07 Q&A describes unbuilt items as done. Keep 05 additions provider-neutral |
| S-38 | minor | Software | D4 URL can be resolved now (Mendeley API). Extract the data to `/content`, not Drive |
| S-26 | minor | Software | Dashboard and audit pack label clauses "MS 2530:2022"; D50 and docs cite MS 2530-3-2:2022 / 4-1:2022 (`src/app/compliance.py`) |

## Outputs
| File | Content |
|---|---|
| `TEST_PLAN.md` | All test cases with status and evidence, plus the presentation-day rehearsal checklist (§H) |
| `PASS_D70_P8.md` | Pass 8: P7 recheck, 140-case D98 attack, 26 good rewordings, transport + grafilab_check, docs, defects P8-m-1…m-3, verdicts a/b/c |
| `tests/p8_token_adv8.py`, `tests/p8_transport.py`, `tests/pass_d70_p8_*.md` | Pass 8 scripts (D98 tokenisation) and raw outputs |
| `PASS_D70_P6.md` | Pass 6: P5 recheck, 70 slot-binding attacks + 17 good phrasings, GEE fix/v1_2/doc-order recheck, defects P6-M-1…m-2, verdicts a/b/c |
| `tests/p6_slot_adv6.py`, `tests/p6_gee_check.py`, `tests/pass_d70_p6_results.md` | Pass 6 scripts (slot attack, property-dropping fake `ee` + mask/JS/doc checks) and raw outputs |
| `PASS_D70_P5.md` | Pass 5: P4 recheck, 47 + 13 new guard cases, transport vs fake Grafilab, D93 GEE static check + synthetic satellite.json, defects P5-B-1…m-5, verdicts a/b/c |
| `tests/p5_*.py`, `tests/p5_sat_cdp.mjs`, `tests/pass_d70_p5_results.md` | Pass 5 scripts (guard adv5, transport/env/meta, GEE stub harness, headless satellite panel) and raw outputs |
| `PASS_D70_P4.md` | Pass 4: P3 recheck table, fresh guard cases + over-rejection sweep, Grafilab client vs D87/D88, metrics GET sweep, 3.12 pins, deploy zip + §6a reset, D89 checks, defects P4-M-1…m-4, verdict |
| `tests/p4_*.py`, `tests/p4_cdp.mjs`, `tests/pass_d70_p4_results.md` | Pass 4 scripts (guard adv4, fake Grafilab server, client check, live GET sweep, headless dashboard check) and raw outputs |
| `PASS_D70_P3.md` | D70 Phase 3: P1 recheck table, §6 leftovers, drone/screening/models/preload/dashboard checks, device contract, deploy zip, docs consistency, SW-P14 serving-path evidence, defects P3-M-1…m-7, verdict |
| `tests/p3_*.py`, `tests/pass_d70_p3_*.md` | Phase 3 scripts (guard cases, API checks, live uvicorn latency, m-2/m-4, SW-P14) and raw outputs |
| `PASS_D70_P1.md` | D70 Phase 1 code review (partial): S-27…S-38 status, concurrency and golden checks, adversarial guard cases, Colab static review, defects M-1…M-3 and m-1…m-6 |
| `PASS_D70_PLAN.md` | D70 plan review: coverage, feasibility vs code, CA pin, Azure/Colab claims, NLP guard, estimates and MVP, rulings for SW-P9…P13 |
| `PASS_1_REPORT.md`, `PASS_2_REPORT.md`, `PASS_3_REPORT.md` | Pass results, defects, retests, next-pass needs |
| `tests/contract_test.py` | Black-box v0.2.6 suite: endpoints, §4 edges, auth/cloud mode, idempotency, commands, tamper, firmware payload/parser emulation, ripeness endpoint with the model, dashboard offline checks |
| `tests/eval_m1.py` | Independent M1 re-evaluation on local D2. It scores a legacy path and the API's shared `preprocess.py` path, on the full set and the owner-deduped set, cross-checks the class mapping, and scans for leakage (MD5/dHash), including whether the owner's dedupe covers my list |
| `tests/pass{1,2,3}_results.md`, `tests/pass{2,3}_eval_m1.md` | Raw outputs of each run |

## How to rerun
```bash
cd /home/zhen/Documents/taylors/CCA
S=<your scratch dir>; PY=03_software/.venv/bin/python     # existing venv only (D43/D44)
TMPDIR=$S PYTHONDONTWRITEBYTECODE=1 $PY 07_verification/software/tests/contract_test.py --port 8833 --out $S/results.md
PYTHONDONTWRITEBYTECODE=1 $PY 07_verification/software/tests/eval_m1.py --out $S/eval_m1.md
cd 03_software/src && PYTHONDONTWRITEBYTECODE=1 SAWIT_RUNTIME_DIR=$S/rt TMPDIR=$S ../.venv/bin/python -m pytest -q -p no:cacheprovider
PY=../.venv/bin/python PORT=8833 TMPDIR=$S ./smoke_test.sh
```
- Use a free port. Do not use 8765, 8791 or 8844/8845, which the presentation uses.
- Never download datasets or packages (D43).
- To test the deploy zip, build it from a **scratch copy** so nothing is written into `03_software/deploy/` (PASS_3 §6).

## Inputs used
- 00_lead: DECISIONS (D20, D23, D31–D33, D39, D43–D53), INTERFACES v0.2.6
- 03_software: docs 01–07, `src/` (incl. `app/preprocess.py`), `training/` (incl. `kaggle/`), `deploy/`, `gee/`, `models/` (provisional), `data/raw/d2`
- 02_hardware: `firmware/*.ino`

## Next pass
It is triggered by any of these:
- a P8-m-1/m-2/m-3 fix (re-run `p8_token_adv8.py`, `p8_transport.py`, pytest), or the first real `grafilab_check.py` step-3 output and the Azure `/summary/estate` source once the key is set
- the P4-M-1 guard fix (re-run `p3_guard_adv3.py` + `p4_guard_adv4.py`), the stakeholder's first real `grafilab_check.py` output
- the P3-M-1 / P3-M-2 fixes, the SW-P14 M1 re-export, the Azure URL (device E2E over pinned TLS), the Grafilab endpoint
- D70 code B3–B5 with tests, or the first Colab outputs (see `PASS_D70_PLAN.md` §11)
- the S-26 fix
- the stakeholder's Kaggle D1→D2 model (MD-07)
- the Azure URL (R-03/R-03b on the real `/home` share)
- the Earth Engine `satellite.json`

### Pass 9 reruns
```bash
PY=03_software/.venv/bin/python; SRC=$PWD/03_software/src; T=07_verification/software/tests
$PY $T/p9_breaks.py $SRC              # 57 cases: sentence breaks, per-kind lead-ins, K14 family (uses p8 fixtures)
```
Also rerun the pass 8 scripts below.

### Pass 8 reruns
```bash
PY=03_software/.venv/bin/python; SRC=$PWD/03_software/src; T=07_verification/software/tests
$PY $T/p8_token_adv8.py $SRC          # P7 recheck (18), 140 D98 attacks, 26 good rewordings, S-33, summarise() stub
$PY $T/p8_transport.py $SRC 8883      # fake Grafilab + grafilab_check steps 1-3 incl. non-JSON 200s (fake key, localhost)
```
The p7 scripts use the D97 token numbering and are superseded (their replies now fail on order / "Reason:" being inside ⟦F3⟧).

### Pass 7 reruns
```bash
PY=03_software/.venv/bin/python; SRC=03_software/src; T=07_verification/software/tests
$PY $T/p7_token_adv7.py $SRC          # 101 tokenised attacks, 22 good rewordings, S-33 prompt check, summarise() stub
$PY $T/p7_transport_tok.py $PWD/$SRC 8873   # tokenised fake Grafilab + grafilab_check step 3 (fake key, localhost)
```
P3–P6 guard scripts still run, but their plain-text replies are now all rejected ("token ⟦F1⟧ missing"), and their good sets no longer apply. Two rows of `p5_transport` fail only because its fake reply is plain text.

### Pass 6 reruns
```bash
PY=03_software/.venv/bin/python; SRC=03_software/src; T=07_verification/software/tests
$PY $T/p6_slot_adv6.py $SRC                                   # round 1 + round 2 + good phrasings
$PY $T/p6_gee_check.py <git-archive snapshot>/03_software     # no EE install; read-only on the snapshot
$PY $T/p5_transport.py $PWD/$SRC 8872                         # absolute src path
```

### Pass 5 reruns
```bash
PY=03_software/.venv/bin/python; SRC=03_software/src; T=07_verification/software/tests
$PY $T/p5_guard_adv5.py $SRC
(cd $SRC && ../.venv/bin/python ../../$T/p5_transport.py $PWD 8862)     # starts its own fake on 127.0.0.1:8862
$PY $T/p5_gee_static.py <git-archive snapshot>/03_software              # writes satellite.json + zip into the SNAPSHOT only
node $T/p5_sat_cdp.mjs http://127.0.0.1:8864/                            # against uvicorn run from that snapshot
```

### Pass 4 reruns
```bash
S=<scratch>; PY=03_software/.venv/bin/python; SRC=<snapshot>/03_software/src
$PY 07_verification/software/tests/p4_guard_adv4.py $SRC
$PY -I 07_verification/software/tests/p4_fake_grafilab.py 8851 &        # fake Grafilab, then:
$PY 07_verification/software/tests/p4_grafilab.py $SRC 8851
$PY -I 07_verification/software/tests/p4_live.py http://127.0.0.1:8833 leak   # against a running server
node 07_verification/software/tests/p4_cdp.mjs http://127.0.0.1:8833/ 1920 1080 $S/d1920
```

## Note for the HW verifier (D89: presentation is PLAIN-cup only, NUTRIENT beat dropped)
I did not edit `07_verification/hardware/`. Items in its `TEST_PLAN.md` that still describe the old three-cup demo:
- **B-09** "3 TDS cups" (REFERENCE → PLAIN → NUTRIENT). The REFERENCE baseline + PLAIN parts stay; the NUTRIENT on-stage step is no longer in the demo (`02_hardware/05_demo_plan.md` D89 note). INT-23 (NUTRIENT 900 → skip_fertiliser) is still a valid backend check, just not a demo beat.
- **G-01** "Fallbacks … video": check that the fallback list still matches the current `05_demo_plan.md` §5 (the camera fallback is now the D1 held-out test-split original file, D86; confirm whether a fallback video is still planned).
- **G-02** "3-cup TDS logic … 05_demo_plan §2": the demo plan now uses REFERENCE (calibration) + PLAIN only; re-point the evidence to the PLAIN-only sequence.

## Open issues for Lead
0. D70: rule on SW-P9…SW-P13 (recommendations in `PASS_D70_PLAN.md` §10). S-27 (metrics on screen vs D51) needs an explicit ruling.
1. S-26 matters for the presentation: the MSPO panel on screen should cite the same standard parts as the report (D50).

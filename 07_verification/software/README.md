# 07_verification/software: README

## Status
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
`PASS_D70_P1.md` (Phase 1 code review, partial). Before it: `PASS_D70_PLAN.md` (plan review). Latest test pass: `PASS_3_REPORT.md`. Earlier passes: `PASS_2_REPORT.md`, `PASS_1_REPORT.md`.

## Open defects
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
- D70 code B3–B5 with tests, or the first Colab outputs (see `PASS_D70_PLAN.md` §11)
- the S-26 fix
- the stakeholder's Kaggle D1→D2 model (MD-07)
- the Azure URL (R-03/R-03b on the real `/home` share)
- the Earth Engine `satellite.json`

## Open issues for Lead
0. D70: rule on SW-P9…SW-P13 (recommendations in `PASS_D70_PLAN.md` §10). S-27 (metrics on screen vs D51) needs an explicit ruling.
1. S-26 matters for the presentation: the MSPO panel on screen should cite the same standard parts as the report (D50).

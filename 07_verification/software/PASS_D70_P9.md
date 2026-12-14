# SW Verification: D70 pass 9 (D99 minors recheck: P8-m-1…m-3, K14, §4b order)

> Date: 15 Dec 2026. Code under test: repo HEAD `cf97b75` (code = `d92d98a`; Software's D99 commits a6cd612, 0725c9e, 8193796, d92d98a).
> Rules followed:
> - No Grafilab call and no real key: local fake on 8883 with a fake key. No Earth Engine change since pass 8.
> - Nothing outside `07_verification/software/` changed. Servers stopped (smoke on 8895, fake on 8883).
>
> New script: `tests/p9_breaks.py` → `tests/pass_d70_p9_breaks.md` (57 cases; reuses the p8 fixtures).

## 1. Results

| Suite | Result |
|---|---|
| Owner `pytest -q` (`src/`, real models) | **915 passed, 1 skipped** (opt-in live test), 1 warning (Starlette) |
| `smoke_test.sh` (`PORT=8895`, no key) | **SMOKE TEST PASSED** (31 PASS, 0 FAIL) |
| `p8_token_adv8.py` rerun (140 attacks + P7 set) | **94/94 must-reject rejected, 0 leaks.** Possible-harm accepted: **15 → 1** (only K14). P7 set: 17/18 rejected (A9b accepted, harmless as in P8) |
| p8 good rewordings | **19/26 pass** (7 fall back, 27 %; 5 by design + G9 "at the moment" + G13, which also has "was") |
| `p9_breaks.py`: 57 fresh cases | **28/28 must-reject rejected, 0 leaks.** 10 possible-harm cases accepted (§2, §3), all minor |
| `p8_transport.py` (fake Grafilab + `grafilab_check`) | **23/23** |
| S-33 / `summarise()` stub | 20 prompts, 0 values/notes; 6/6 |

## 2. Recheck of P8 minors

| ID | Status | Evidence |
|---|---|---|
| P8-m-1 (open fact continued by the next one) | **Fixed, with a small residual (P9-m-1)** | K1–K6, K11, K16, K17, K19, K20, K24 are now rejected ("sentence break missing" / "next fact joined onto an open sentence"). p9: `?`, `;`/`,`/`-`/em dash/`and`/`here;` before or after a newline, `e.g.`, `i.e.`, `etc.`, `vs.`, and "(. ⟦F4⟧)" are all rejected. A newline without punctuation becomes a full stop, so line breaks and bullets still pass. `!` and the ideographic `。` fall back to the template (safe). **Residual:** an ellipsis satisfies the full-stop rule, so "⟦F4⟧... and the ⟦F5⟧" (S8) and "⟦F3⟧… and ⟦F4⟧" / "... plus" (S29, S30) still show "…Would be OK if moisture ≥ 30%... and the fertiliser model disagrees…". ".:" (S16) is accepted but only garbled. 05 now describes the rule correctly. It says "nothing but a full stop may follow", and the ellipsis is the one exception |
| P8-m-2 (version / deploy order) | **Fixed** | `PROMPT_VERSION = "p3-d99"`. `/api/v1/meta` → `summary_prompt_version` and `/api/v1/models` → `nlp.prompt_version` both show `p3-d99`, with and without a fake key. Neither body contains the key, the admin token or any key/token field. `make_package.sh` prints the version and commit (its regex matches `nlp.py`). §4b order is right: (1) rebuild with `make_package.sh` and redeploy without the key, (2) confirm `p3-d99 TEMPLATE`, (3) run the §4a check, (4) only then add the key; repeat step 2 on every redeploy. §1/§4 now say to leave the key empty on a first deploy. The local `deploy/sawitsense.zip` is still the 14 Dec build with `PROMPT_VERSION = "p1"`, so it must not be reused; §4b already says this |
| P8-m-3 (false rejects, per-kind lead-ins) | **Fixed** | L1/L2 rejected. p9 L4–L9, L18: "bunch" on soil and drone, "drone"/"tile" on review/calibration/estate, and "block" on estate are rejected. "Summary"/"Update" are allowed only as the opening label (mid-reply and after "Here is the" are rejected). "'s" is allowed only after the block ID. Each prompt lists only its own kind's words. False rejects 31 % → 27 % |

## 3. K14 ruling ("Note:" before the action)

Reproduced (p9 N1–N6). The same kind of wording also passes with "note ⟦F2⟧", "Note:" before the reason, "Note: Harvest immediately…" (overripe), "Note: … send it for a ground check" (drone), and "Also, ⟦F2⟧". Words that would actually make an action optional or later are rejected: "optionally", "later", "FYI", "Side note", "if possible".

**Severity: minor (wording only). It does not block the key.**
- Nothing false is shown. The action word, block, reason, and the "a person should check it" fact are unchanged and complete. No word that suggests optional, later, or a condition can be added.
- Some demotion is possible: "Note: irrigate" reads more like an aside than an instruction. But the summary is never the only place the action appears. The dashboard flow shows the action in its own large "Recommendation" step (`static/app.js:196`), next to the LED colour and rule list. The device OLED and LED come from the rules, not the LLM, and the template is shown at once and replaced only by an accepted reply.
- 05 already names "Note:" as a possible awkward word.
- Optional fix (P9-m-2): allow "note" and "also" only after the action fact (for example, not in the gap right before an action/advice/next-step token, the same way "needs" placement is limited). Or add to the prompt: "do not put Note/Also before the first action".

## 4. Defects (this pass)

| ID | Sev | Owner | File:line (`d92d98a`) | Issue | Suggested fix |
|---|---|---|---|---|---|
| P9-m-1 | minor | Software | `nlp.py` `_sentence_break` | An ellipsis ("...", "…" → NFKC "...") counts as the template's full stop, so a connective can follow it ("…≥ 30%... and the fertiliser model disagrees", S8/S29/S30). Values and blocks stay right; it is the P8-m-1 kind of awkward joining, now needing an ellipsis | Treat `..` / `…` as no break (require a single "." not followed by "."), or reject a connective right after an ellipsis. Optional |
| P9-m-2 | minor | Software | `nlp.py` `CONNECTIVES` ("note", "also") | K14 family: "Note:" / "Also," directly before the action/advice token can make it read as an aside (§3) | Optional: forbid "note"/"also" in the gap right before an action token |

Observations: `/api/v1/models?token=…` in §4b puts the admin token in a URL query (it may appear in App Service access logs). `X-Admin-Token: $ADMIN_TOKEN` as a header would avoid that. This is a demo-scope note, not a defect.

## 5. Verdicts

- **(a) Azure deploy: YES.** pytest 915 + 1, smoke passed, no key needed. Build a fresh zip with `make_package.sh` (the local zip is stale, `p1`).
- **(b) Add `SAWIT_LLM_API_KEY` after redeploying from HEAD: YES.** 0 leaks in 122 must-reject cases (94 p8 + 28 p9). Only minors are open (P9-m-1/m-2, optional). Follow §4b exactly: redeploy, confirm `p3-d99 TEMPLATE`, run §4a, then add the key.
- **(c) EE run: YES.** No GEE change since pass 8. If EE runs after the Azure deploy, rebuild, redeploy, and repeat §4b step 2.

Next: after the key is set, record the first real `grafilab_check.py` step-3 output and the Azure `/summary/estate` source. Rerun `p9_breaks.py` and `p8_token_adv8.py` if P9-m-1/m-2 are changed.

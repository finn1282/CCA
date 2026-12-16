# Software change requests: one batch for the Software team (stakeholder list)

> Kept by the software coach for the stakeholder. **Not started:** the code is frozen for the demo (D100).
> Plan: the stakeholder adds the dashboard design wishes during the S7 walk-through, then takes this whole list to the
> Lead in one go. If approved, Software makes every change in one round → pytest + smoke → SW Verification recheck
> (anything that touches on-screen labels, numbers or summaries) → `make_package.sh` → redeploy → `/meta` check.

| # | Area | Request | Why / evidence | Needs verification? |
|---|---|---|---|---|
| 1 | NLP summaries (`src/app/nlp.py`) | Make AI-PHRASED wording read naturally while keeping placeholder-locked facts (D97–D99). Today whole phrases are sealed tokens, so the model can only glue filler around them, e.g. template "Block DEMO-A1: apply lime. Reason: Soil pH 3.83 < 4.0 …" → AI "Block DEMO-A1 **has apply lime. This is with Reason:** … **Note that Would be OK** if pH ≥ 4.2." Ideas for Software to weigh: split the action token from its label words ("Reason:", "Would be OK if"), let the template sentences carry the grammar, or allow one fact-free lead-in sentence. Facts must stay locked | Azure test 16 Dec (S8): 3/5 accepted, all facts correct, wording clumsy; estate brief rejected (⟦F3⟧ missing). Stakeholder wants a more human reply to show the NLP's value | **Yes**: SW Verification must rerun the must-reject set (122/122 at pass 9) |
| 2 | NLP defaults (`src/app/nlp.py` `settings()`) | Change the code defaults to `max_tokens` 1500 and timeout 12 s (D102), so the laptop backup works without extra `.env` lines | At 400 the Gemini flash models reason until the limit and the reply is cut off (`finish=length`) → every summary rejected | Yes (short) |
| 3 | `src/tools/grafilab_check.py` step 3 | Use `SAWIT_LLM_MAX_TOKENS` (or 1500) instead of the hard-coded 400, and print `finish_reason` | Step 3 reported REJECTED only because of the cut-off (D102) | No (tool only) |
| 4 | `deploy/DEPLOY_AZURE.md` §6 | Simulator check `--scenario acidic --count 3` → `--count 6` (lime appears at reading 4–5); §2 note that Azure for Students may only allow japaneast / uaenorth / koreacentral / indiasouthcentral / australiaeast (`az policy assignment list`), D101; §4b note that the key takes effect only after the new container is up (1–2 min) | S1/S8 coaching 16 Dec | No (docs) |
| 5 | Dashboard design | *(stakeholder adds wishes during S7)* | | Yes if labels/numbers change; cosmetic-only = smoke + screenshot |

# SW Verification: D70 plan review (no code yet)

> Date: 13 Dec 2026. I reviewed the Software member's commits `402a394`, `f8470e2`, `2b96721` and `d395120`. They cover `03_software/PLAN.md` §7 (the D70 build plan), proposals SW-P9…SW-P13, `07_actual_build_vs_target.md` and `README.md`.
> Checked against: the existing code in `03_software/src/` (app, static, tests), `training/`, `deploy/` and `02_hardware/firmware/`, plus DECISIONS D20/D39/D51/D57/D65/D69/D70, SPEC and INTERFACES v0.2.6.
> Method: I read the plan, grepped the code and ran the owner's `pytest` (**35/35 pass**, existing venv, scratch runtime). I timed one micro-benchmark of evidence verify/coverage. I also made live checks: the TLS chain of `*.azurewebsites.net`, the Azure retail price API, the Mendeley public API for D4, and Microsoft Learn pages.
> I started no server and downloaded no dataset (D43). No file outside `07_verification/software/` was changed.

## 1. Summary

The plan is **sound and covers D70**:
- one dashboard that links M1, M2, F2, M3/M4, M5, M6, M7 and NLP, with time-series and decision-flow visuals
- Colab for M1 and M3/M4
- Grafilab through an OpenAI-compatible client with a template fallback, and the key kept out of git
- Azure App Service as the only host, with the laptop as an offline backup only

Every endpoint the plan calls "existing" exists. The device response really is built from a fixed key list, so the new fields cannot reach the firmware. The soil and camera nodes really do pin DigiCert Global Root G2, and that pin **verifies against what `*.azurewebsites.net` serves today**.

**No blockers. 3 majors, 9 minors (S-27…S-38).** The majors are about three things:
- **(a)** showing model metrics on screen against D51
- **(b)** keeping the new CPU or LLM work off the device request path, which the plan does not yet specify
- **(c)** the minimum-viable order and the time estimates: the live device flow on Azure should be proven first, and the dashboard estimate is low

## 2. D70 coverage (check 1)

| D70 item | Plan location | Verdict |
|---|---|---|
| (a) One visual dashboard linking every model, with changes and decisions over time | §7.1, panels D0–D9. M1 is in D4/D6, M2 in D4, F2 in D6, M3/M4 in D5, M5 in D1/D5, M6 in D3 (tree path), M7 in D7, NLP in D3/D9. D2 charts have action-change markers, D3 is a timeline plus flow, D4 has a capture strip, D5 an NDVI series | **Covered.** Libraries are vendored (Chart.js **4.4.1** is already in `src/static/vendor/`, MIT licence file present, no CDN in `index.html`/`app.js`) |
| (b) M1 + M3/M4 on Colab | §7.2. The builder scripts follow `training/kaggle/build_notebook.py` | Covered (see S-29 and S-38) |
| (c) NLP via Grafilab, base URL/model TO CONFIRM, key never committed, template fallback | §7.3. `.env` is already in `03_software/.gitignore` and only `.env.example` is committed. `uvicorn --env-file` works because `uvicorn[standard]` pulls in python-dotenv | Covered (see S-28 and S-33) |
| (d) Azure-only hosting, laptop as offline backup only | §7.4 and SW-P12. Same `SAWIT_DEVICE_KEYS` on both hosts (S-02/D39), one backend at a time | Covered (see S-34) |

## 3. Feasibility against the real code (check 2)

**Endpoints the plan says already exist.** All of these are present in `src/app/main.py`:
- `/health` (l.385), `/meta` (376), `/latest` (283)
- `/readings?device_id=&limit=` (173, limit ≤ 2000)
- `/evidence?limit=&kind=&block_id=` (307), `/evidence/{id}` (323, returns `record`, `prev_hash`, `hash` and `reviews`), `/evidence/{id}/review` (332), `/evidence/verify` (313), `/evidence/export` (318)
- `/compliance/coverage?block_id=` (353), `/harvest/plan?crew=` (361), `/screening` (366), `/satellite` (371)
- `/devices/{id}/calibration` (194/199), `/devices/{id}/commands` (220/230)

`analytics.cascade` already reads `screening.json` (`analytics.py:62–96`), so "stage 2 lights up" when that file exists is true.

**Device contract stays frozen.**
- `POST /readings` builds its response from a fixed key list (`main.py:163–164`). The duplicate path replays the stored response (l.144).
- `POST /infer/ripeness` likewise returns a fixed list (l.268–270).
- So `output.ml.path` and `cam_url` added to evidence records cannot reach the soil or camera node. SW-P9's claim holds, and the planned regression test on response keys is the right guard.
- **Missing from the plan:** a check of the 05/INTERFACES wording. See S-30 for the evidence kind name.

**Root CA pin.** This was checked live today, 13 Dec 2026.
- The pin is not in the `.ino` files. Both `soil_node.ino:270–274` and `cam_node.ino:96–99` call `setCACert(ROOT_CA)` from `secrets.h`, with `ALLOW_INSECURE_TLS 0`.
- **Both** `secrets.h.example` files hold the same two PEMs. I re-computed their fingerprints:
  - DigiCert Global Root G2: SHA-256 `CB:3C:CB:B7:…:CB:5F`, expires 2038-01-15
  - Microsoft RSA Root CA 2017: `C7:41:F7:0F:…:73:E0`, expires 2042
- `openssl s_client` against two real `*.azurewebsites.net` hosts (`docs.`, `demo.`) shows the chain:
  `*.azurewebsites.net` (leaf, Dec 2026 → Mar 2027) ← `Microsoft TLS G2 RSA CA OCSP 02/04` ← `Microsoft TLS RSA Root G2` (**cross-signed by DigiCert Global Root G2**, valid to 19 Jun 2029).
- Verifying with **only the two pinned roots** as the trust store gives `Verify return code: 0 (ok)` on both hosts.
- Microsoft's CA list confirms that `Microsoft TLS RSA Root G2 - xsign` chains under DigiCert Global Root G2, and that **Baltimore CyberTrust Root was removed (8 Oct 2024)**. A Baltimore pin would now fail; the G2 pin is correct. [Azure CA details, learn.microsoft.com/azure/security/fundamentals/azure-ca-details]
- The claim is **true**, and it applies to both nodes, not only the soil node.
- Caveats:
  - The flashed `secrets.h` is git-ignored, so the rehearsal must confirm that the devices actually carry the G2 PEM.
  - If Microsoft ever stops sending the cross-sign, the self-signed `Microsoft TLS RSA Root G2` would be needed. That is not a risk before 2029.

**cam_node API usage.**
- It polls `GET /devices/cam-01/commands` every 2.5 s and posts raw JPEG to `/infer/ripeness` with `HTTP_TIMEOUT_MS = 8000` (`cam_node.ino:47`). Neither endpoint changes.
- The soil node's timeout is **4 s** (`soil_node.ino:50`), which matters for S-28.

## 4. Azure claims (check 3)

| Claim (PLAN §7.4, SW-P12) | Source | Verdict |
|---|---|---|
| B1 Linux: 1 core, 1.75 GB RAM, 10 GB storage | Azure App Service Linux pricing page: "B1 1 core, 1.75 GB RAM, 10 GB storage" | ✔ |
| F1: 60 CPU-min/day, 1 GB storage, no Always On | App Service limits table: Free "CPU time (day) 60 minutes", "Storage 1 GB", Always On column blank for Free and ticked for Basic | ✔ |
| B1 has Always On, max 3 instances | same table | ✔ |
| Cost on Azure for Students | Azure Retail Prices API (13 Dec 2026): Basic Plan – Linux B1 **$0.017/h Malaysia West, $0.018/h Southeast Asia** ≈ **$12.4–13.1 per 730-h month**. This fits the $100 student credit easily. The plan quotes no figure, which is fine for an internal plan | ✔ (see S-34 on "stop") |
| SQLite on `/home/data` is persistent, one worker, `journal_mode=DELETE` | `db.py:49–51` already sets DELETE in cloud mode (S-19, PASS_3). It is still unproven on the real SMB share (R-03b) | ✔ plan; test pending on Azure |
| RAM 300–500 MB with ONNX Runtime, M1 (16 MB) and YOLOv8n (~12 MB) | `models/m1_ripeness.onnx` is 16 MB. A YOLOv8n ONNX at 640 is about 12 MB. ONNX Runtime CPU plus FastAPI fit well within 1.75 GB | ✔ plausible |
| Zip ≈ 30 MB | The current `deploy/sawitsense.zip` is **15 MB** (29 files, M1 inside). Adding about 12 MB of YOLO plus ≤ 6 × 200 KB tiles gives about 28 MB | ✔ |
| `SCM_DO_BUILD_DURING_DEPLOYMENT=true`, `WEBSITES_ENABLE_APP_SERVICE_STORAGE=true` | The second setting only matters for custom containers. It is harmless here | ✔ (informational) |

## 5. Colab claims (check 4)

- **D1/D2.** The plan reuses the Kaggle pipeline. `training/kaggle/build_notebook.py:15–17` holds working URLs: D1 from Mendeley `424y96m6sw` and D2 from Zenodo `11114885`. Sizes in `01_research/03_datasets.md` are D1 272 MB and D2 1.16 GB, about 1.5 GB together, which matches the Kaggle guide. The "5–15 min first download" estimate is plausible. ✔
- **D4.** The DOI `10.17632/s23jvbpnr3.2`, 1.12 GB, split 1,128/106/118, GSD ≈ 4 cm and ≈ 1:12 imbalance all **match** `03_datasets.md`. The plan's "exact file URLs TO CONFIRM" can be closed now (see S-38). The Mendeley public API lists 2 root files for v2:
  - `Ganoderma_UAV_RGB_Dataset_v2_PUBLIC_RELEASE_FINAL.zip`, 1,119,535,606 B: `https://data.mendeley.com/public-files/datasets/s23jvbpnr3/files/2ea0895d-8b88-453d-8e53-9d7608ed41f6/file_downloaded`
  - a 6.8 KB `…REPRODUCIBILITY_PACKAGE.zip`
  - "13 files" is not the root-level count.
- **Colab session limits.** The plan says the free tier offers no guaranteed GPU, at most about 12 h per session, idle disconnects and limits that change without notice. That matches Colab's published FAQ. Drive checkpoints plus `resume=True` are the right mitigation. ✔
- **YOLO run time.** About 1,128 tiles (more after ×3 oversampling) at 640, batch 16, on a T4 takes roughly 20–60 s per epoch. The plan's 40–70 min for 60 epochs is realistic.
- **ONNX without Ultralytics at inference.** This is feasible.
  - The default YOLOv8 ONNX export has **no NMS in the graph**. Its output is `[1, 4+nc, 8400]`, with cx, cy, w, h in letterboxed-input pixels and class scores already sigmoid'd.
  - The plan correctly puts letterbox, decode and class-aware NMS in its own numpy code (`drone.py`, B3). Letterbox means grey 114 padding, RGB and /255, with no mean/std.
  - It also scores the test split through that same path (S-16 rule). That is the right protection, because `model.val()` mAP uses conf 0.001, while the served path uses the operating threshold, so the two numbers will differ.
- **AGPL.** Training only in Colab and serving only ONNX keeps the App Service image small, but it is **not** by itself licence compliance (see S-35).

## 6. NLP guard (check 5)

- **The number/action guard is useful but only partial** (S-33). Numbers need normalising: `30` vs `30.0` vs `30 %`, block IDs such as `A1`, spelled-out numbers. The action check misses negations ("do not irrigate" passes when `irrigate` is in the facts) and synonyms. There is no check for added causes or advice. The plan and 07 should call it a "numeric/action guard", not proof that the LLM never decides.
- **LLM text kept out of the hash chain is correct.** The text is derived and non-authoritative, so this is fine. A reviewer, though, approves while looking at the summary, so the review record should store the summary's `source` and SHA-256 (S-33).
- **The 6 s timeout does not block devices only if the code is written that way** (S-28):
  - the `/summary/*` handlers must be plain `def` (threadpool), not `async def` around blocking `urllib`
  - `urllib`'s `timeout` applies per socket operation, so a total deadline is needed
  - the single-call lock must not be `db._lock`
- **Grafilab docs could not be fetched from this machine either.** `grafilab.ai` is served here with a certificate issued by a **FortiGate** (TLS inspection on this network). The Azure-hosted app is not affected. A laptop backup on an inspecting network would fall back to the template, which is acceptable by design. Do C3's "returns `llm:<model>`" check **on the Azure URL**, not only locally.

## 7. Estimates and minimum viable path (check 6)

- **B6 (8–10 h for ten panels) is low.** It covers an SVG map with layers, an animated flow, a chain view, canvas boxes with a confidence slider, a CAM overlay, a bands plugin and model cards. A realistic figure is **14–20 h**.
- **B2 is written without data or GPU** (no local D4, D43), so budget at least one Colab debug cycle.
- **Realistic totals: SW ≈ 30–38 h, stakeholder ≈ 7–10 h.** The plan says 22–25 h and 5–7 h.
- **The presentation is in Week 13** (SPEC l.10), and the plan does not schedule against that date.
- **MVP order.** Step 1 (deploy the current build to Azure) is right. However, the demo-critical flows **already exist in code**: soil → rules + M6 → evidence, and camera → M1 (provisional, serving-path 0.9136, PASS_3). The first thing to prove is that they **work end to end on Azure with the real devices**:
  - TLS pin
  - cloud-mode keys
  - camera command poll through NAT
  - chain verify
  - laptop failover drill
  That is a "C6-lite" pulled forward **before** any new feature. Next comes C1 (Colab M1, mostly waiting time, so run it in parallel). Then the B5 dashboard items, then B4/C3 (NLP), then M3/M4 (S-29).

## 8. Honesty labelling (D20/D51) and report-facing docs (check 7)

- **SW-P10 labels are good**, and so is the D4 "Indonesian tiles against demo block B2 — illustrative" caption. However, showing a **Colab M1 metric** on the dashboard collides with D51 ("No M1 accuracy figure is quoted in the report or presentation"), because the dashboard *is* the presentation. 07 now also says "internal / Q&A only". This needs a Lead ruling (S-27).
- **07 Q&A lines describe unbuilt items as done:** "Training ran on a GPU notebook (Colab)" and "a check rejects …". They need conditional wording until C1/B4 pass verification (S-37).
- **No report-facing doc changed.** The four commits touch only `PLAN.md`, `07_actual_build_vs_target.md` (internal) and `README.md`. ✔ The `402a394` D57 rewrite of 07 (Event Grid MQTT broker, certificate client registration, no IoT Hub/DPS) is consistent with D57.
- **Watch B7.** Its planned edit to `05_api_spec.md` touches a doc in the 01–05 set, so its wording must stay provider-neutral: no Grafilab, Colab or student wording, following the S-22 precedent.

## 9. Defects

| ID | Severity | File:line | Issue | Suggested fix | Owner | Status |
|---|---|---|---|---|---|---|
| S-27 | **major** | `PLAN.md:96` (SW-P10); `07_actual_build_vs_target.md` metrics row "M1 (final) … internal / Q&A only" | Metric numbers on the model cards for the Colab M1 and M3/M4, plus "Q&A only" for M1, conflict with D51 ("no M1 accuracy figure is quoted in the report or presentation"). The live dashboard is part of the presentation | Lead rules explicitly. Recommendation: no metric numbers visible by default. A number may appear (collapsed, "internal test, not a field result", with n and dataset) **only after SW verification reproduces it through the serving path** (S-16 rule). Until then the cards show labels only | Lead → Software | open |
| S-28 | **major** | `PLAN.md:163` (drone.py "mirrors inference.py"), `:200` (B3), `:166–171` (nlp.py); existing pattern `main.py:255–262` (inference inside `db._lock`); `db.py:74–82` (every query takes the same global RLock) | The plan does not say how new CPU or LLM work is kept off the device path. If `/infer/drone` copies the ripeness pattern (reserve the evidence id under `db._lock`, then infer), 0.5–1.5 s of YOLO (more when cold) on 1 vCPU holds the global DB lock. That blocks soil `POST /readings` (firmware timeout 4 s), the camera poll and `/latest`. If `/summary/*` is `async def` around blocking `urllib`, it stalls the event loop for up to the timeout, and `urllib` timeouts are per socket operation, not total | Add to B3/B4: (1) run inference and the LLM call **outside** `db._lock`, and take the lock only for the evidence append, as `evidence.append` already does; (2) `/summary/*` and `/infer/drone` as sync `def` (threadpool); (3) a total-deadline wrapper for the LLM call; (4) a test: soil POST latency < 1 s while `/infer/drone` and a stalled LLM stub (sleep > timeout) run at the same time | Software | open |
| S-29 | **major** | `PLAN.md:195–212` (estimates), `:224–230` (MVP) | Estimates are optimistic: B6 is realistically 14–20 h, and B2 needs a Colab debug cycle, giving SW ≈ 30–38 h and ST ≈ 7–10 h. There is no schedule against the Week-13 presentation. The MVP adds features before proving the existing live device flow on Azure | MVP: (1) C5 deploy **plus device end-to-end on Azure**: soil POST over pinned TLS, cloud keys, camera capture through the command poll, chain verify, laptop failover drill; (2) C1 Colab M1 in parallel; (3) B5 with D3/D2/D8; (4) B4 with template, then C3; (5) M3/M4 or the annotations fallback; (6) M5. Re-estimate and add the presentation date | Software (+ Lead for SW-P13) | open |
| S-30 | minor | `PLAN.md:133`, `:200` (`drone_screening`); `compliance.py:51` and `05_api_spec.md:161` (`ganoderma_screening`); `main.py:339` | The new evidence kind name differs from the one already mapped to MSPO clauses, so drone evidence would silently get no MSPO tags and D7 coverage would miss it. The review endpoint also only accepts soil actions for any non-ripeness kind, so a drone record cannot be overridden meaningfully | Use `ganoderma_screening`. Add an allowed override set for it (e.g. `confirm_suspect | dismiss`) and a test | Software | open |
| S-31 | minor | `PLAN.md:123` (D2 bands); `main.py:379–380` (`/meta` thresholds); INTERFACES §4 | The plan colours pH > 5.5 amber. The contract says 4.2–6.5 is green/ok (5.5–6.5 is only a note) and > 6.5 is amber. The chart would contradict the device LED and the recommendation. `/meta` also does not expose 5.5 | Bands: < 4.0 red, 4.0–4.2 amber, 4.2–6.5 green (5.5–6.5 hatched or "note"), > 6.5 amber. Add `ph_typical_top` to `/meta` | Software | open |
| S-32 | minor | `PLAN.md:117` (polling budget) | "Refresh other panels only when `evidence_count` changes" in practice means every ≤ 10 s, because every soil POST (and every simulator post) appends evidence. `/compliance/coverage` reads the whole evidence table and re-verifies the chain on each call. Measured locally: 0.16 s for verify and 0.24 s for coverage at 3,000 records. This will be slower on B1 over SMB, and two dashboards are open (presenter view and embed) | Refresh heavy panels (coverage, verify, chain) at most every 30 s, or when a non-`ok` record arrives. Cache verify by chain head. Verify on demand | Software | open |
| S-33 | minor | `PLAN.md:97` (SW-P11), `:168–171`; 07 Q&A "a check rejects any text that adds numbers or actions" | The guard is partial (§6): number normalisation, block-ID digits, negation and synonyms, and no check for added causes. Free-text review notes in the facts are a prompt-injection vector. The text a reviewer saw is not traceable | Specify the normalisation and a test list (≥ 8 adversarial replies). Exclude or quote review notes. Store `summary_source` + `sha256(summary)` in the review record. Log the guard rejection rate. Call it a "numeric/action guard" | Software | open |
| S-34 | minor | `PLAN.md:188` | "Stop the app when idle (`az webapp stop`)" does not stop B1 billing. Dedicated tiers bill per VM instance of the *plan* [App Service plans overview, learn.microsoft.com/azure/app-service/overview-hosting-plans] | Write "scale the plan to F1 when idle, or delete the resource group". Note the cost: B1 Linux $0.017–0.018/h ≈ $12–13 per month | Software | open |
| S-35 | minor | `PLAN.md:99` (SW-P13 "licence hygiene"), `:239` | Leaving `ultralytics` out of the runtime does not remove AGPL-3.0 obligations from weights fine-tuned from `yolov8n.pt` and served over a network | Model card and `m34_drone.json`: "YOLOv8n (Ultralytics, AGPL-3.0); fine-tuned weights distributed under AGPL-3.0; source: project repository", and make sure the source is available to users of the demo. Keep the CC BY 4.0 attribution for D4 | Software | open |
| S-36 | minor | `PLAN.md:133` (`/infer/drone`, `/summary/*`); `analytics.py:19–22` (`lru_cache`) | (1) `/infer/drone` accepts "a bundled tile name **or** a JPEG", with two content types on one route. The tile name must be checked against the `/drone/tiles` list and never joined into a path (path traversal). (2) `/summary/estate` must be declared before `/summary/{evidence_id}`. (3) A live drone result is not reflected in the cascade, because `screening.json` is cached | Split `{"tile": name}` (JSON, whitelist) from `image/jpeg`. Fix the route order and add a test. State that stage 3 uses the pre-computed file, or merge the latest `ganoderma_screening` record | Software | open |
| S-37 | minor | `07_actual_build_vs_target.md` Q&A ("Training ran on a GPU notebook (Colab)", "a check rejects …"); B7 plan to edit `05_api_spec.md` | Unbuilt items are worded as done in internal Q&A lines (D20 honesty). 05 is in the report-facing 01–05 set | Make the wording conditional ("will run", "is planned") until C1/B4 pass verification. Keep the 05 additions provider-neutral (no Grafilab, Colab, B1 or student wording; S-22 precedent) | Software | open |
| S-38 | minor | `PLAN.md:152`, `README.md` item 8 | The D4 URL is "TO CONFIRM", but it can be resolved now (§5). Extracting 1.12 GB onto Drive is slow. Oversampling in Ultralytics needs a list file | Use the main-zip URL above (cache the zip on Drive, extract to `/content`). Oversample by duplicating lines in the train `.txt` list | Software | open |

**Observations (not defects).**
- The TLS pin verifies today against the live Azure chain.
- Owner `pytest` passes 35/35 at HEAD `d777452`.
- If the venue Wi-Fi does TLS inspection the way this network does for `grafilab.ai`, the devices' pinned TLS would fail and they would fail over to the laptop. Use the phone hotspot that `secrets.h.example` already assumes (192.168.43.x) and include the network in rehearsal R-03.

## 10. Recommended rulings

| Proposal | Recommendation |
|---|---|
| **SW-P9** dashboard-only endpoints | **ACCEPT with changes:** S-28 (device-path isolation), S-30 (`ganoderma_screening`), S-36 (input split, whitelist, route order). Record the extensions in `05_api_spec.md` only. INTERFACES stays **v0.2.6 unchanged**, because it is the HW↔SW contract and nothing device-facing changes. Add a regression test that the `POST /readings` and `/infer/ripeness` response keys, and the duplicate replay, are byte-identical |
| **SW-P10** status labels and metrics | **ACCEPT the labels. RULE on metrics (S-27):** no number on screen or aloud unless SW verification has reproduced it through the serving path, and then only collapsed and tagged "internal test, n = …, not a field result". The provisional M1 shows no number (D51 unchanged) |
| **SW-P11** NLP guard rails | **ACCEPT with changes:** S-33 (normalisation, tests, summary hash in reviews, no free-text notes) and S-28 (sync handler, total deadline, its own lock). LLM text stays out of the chain |
| **SW-P12** Azure-only hosting | **ACCEPT with changes:** S-34 (billing wording). Correct the CA sentence to "both nodes pin DigiCert Global Root G2 (+ Microsoft RSA Root CA 2017), verified against the live chain 13 Dec 2026; check the flashed `secrets.h` at rehearsal". Per S-29, device end-to-end on Azure is the first MVP step |
| **SW-P13** software-coach sequence | **ACCEPT with changes:** order S7 (Azure deploy + device end-to-end + laptop drill) **before** S5b (M3/M4); run S5 (Colab M1) in parallel; put the D4 URL from S-38 into the guide; reword "licence hygiene" to the AGPL statement in S-35. Kaggle stays as the M1 alternative |

## 11. Next pass

The next pass is triggered by the B3–B5 code (with tests) or by the first Colab outputs. It will cover:
- the new-endpoint tests
- the frozen-contract regression (`contract_test.py` against v0.2.6)
- concurrency (soil POST latency during drone inference and a stalled LLM)
- the guard with adversarial replies
- a serving-path re-evaluation of the Colab M1 and M3/M4 ONNX on held-out D2/D4 test data, without downloading anything myself (D43): outputs handed over by the stakeholder
- R-03/R-03b on the Azure URL

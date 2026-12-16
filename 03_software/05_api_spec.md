# 05 — SawitSense API Specification (v0.2.6)

> Implements `00_lead/INTERFACES.md` v0.2.6 (D25, D30, D33, D39, D45, D46). Base path `/api/v1`. All bodies are JSON (UTF-8), except the camera upload, which is raw `image/jpeg`. Interactive OpenAPI docs are served at `/docs`.
> - In the target design this API runs on Azure App Service/AKS behind API Management in Malaysia West, and device traffic arrives through the Event Grid MQTT broker (`04_cloud_design.md`, D50).
> - In the build, devices call it directly over HTTPS (INTERFACES §1).

## 1. Conventions

| Item | Rule |
|---|---|
| Device auth | `X-Device-Id` + `X-Device-Key` on every device call. Unknown pair → `401`. Body `device_id` ≠ header → `400`. A device may only read or poll its own resources → `401`/`403` |
| Admin (dashboard write) auth | `X-Admin-Token` header, or `?token=`, when `SAWIT_ADMIN_TOKEN` is set. **Cloud mode (`SAWIT_MODE=cloud`):** the token is mandatory (writes are refused if it is unset), and the demo device keys are disabled. Only keys from `SAWIT_DEVICE_KEYS` are accepted (D-12) |
| Time | ISO-8601 UTC `YYYY-MM-DDTHH:MM:SSZ`. The server stamps `received_at`; `captured_at` = `ts` if given, else `received_at − age_s`, else `received_at` |
| Nulls | A failed sensor is `null` and is never replaced by a value. Rules for that sensor are skipped and noted |
| IDs | Evidence IDs are `ev_` + 6 digits, sequential, hash-chained |
| Errors | `{"detail": "..."}` with status 400 / 401 / 403 / 404 / 409 / 413 / 422 / 503 |
| CORS | Open (`*`), so the presentation can embed the dashboard |

## 2. Device endpoints

### 2.1 `POST /api/v1/readings` — soil node → recommendation (synchronous)

**Request**

| Field | Type | Req | Notes |
|---|---|---|---|
| `device_id` | string | ✔ | Must equal `X-Device-Id` |
| `seq` | int | | Monotonic per device |
| `ts` | string\|null | | Device clock (NTP); null if no time |
| `age_s` | int ≥ 0 \| null | | v0.2.2: seconds between capture and send (0 if fresh) |
| `buffered` | bool | | `true` for replays from the offline buffer |
| `block_id` | string | | Default `DEMO-A1` |
| `soil_moisture_pct` | 0–100 \| null | | |
| `soil_ph` | 0–14 \| null | | |
| `tds_ppm` | ≥0 \| null | | |
| `ec_us_cm` | number\|null | | If null, the server derives EC ≈ TDS/0.5 and flags `ec_derived` |
| `soil_temp_c`, `air_temp_c`, `air_rh_pct` | number\|null | | Context; soil temp feeds M6 |
| `rssi_dbm` | int\|null | | |
| `cal_id` | string\|null | | Date of last probe calibration (logged as evidence) |
| `fw_version` | string\|null | | |

**Response 200**
```json
{
  "action": "lime",
  "reason": "Soil pH 3.86 < 4.0 — strongly acidic, apply lime [KANANG2026]",
  "confidence": 0.86,
  "actions": [
    {"action": "lime", "severity": "high", "rule_id": "PH_LIME", "reason": "..."},
    {"action": "fertilise", "severity": "medium", "rule_id": "TDS_LOW", "reason": "... (SIMULATED agronomy)"}
  ],
  "counterfactual": "Would be OK if pH ≥ 4.2 and TDS ≥ 414 ppm",
  "simulated": true,
  "evidence_id": "ev_000023",
  "oled": ["LIME", "pH 3.86<4.0"],
  "led": "red",
  "received_at": "2026-12-10T09:00:03Z",
  "captured_at": "2026-12-10T09:00:03Z"
}
```

**Rule table (INTERFACES §4).** The backend applies these rules; firmware uses the same thresholds in LOCAL mode.

| rule_id | Condition | action | severity | led |
|---|---|---|---|---|
| `MOIST_LOW` | moisture < 30 | irrigate | high | red |
| `MOIST_HIGH` | moisture > 80 | drain | medium | amber |
| `PH_LIME` | pH < 4.0 | lime | high | red |
| `PH_LOW_WATCH` | 4.0 ≤ pH < 4.2 | watch | low | amber |
| `PH_HIGH` | pH > 6.5 | watch | low | amber |
| `TDS_LOW` | TDS < baseline × (1 − margin) | fertilise (simulated) | medium | amber |
| `TDS_HIGH` | TDS > baseline × (1 + margin) | skip_fertiliser (simulated) | medium | amber |
| `ALL_OK` | none triggered | ok | info | green |

**Rule details:**
- **Priority:** irrigate/drain > lime > fertilise/skip_fertiliser > watch > ok. Ties go to the higher severity, then the larger distance from the threshold.
- **pH 5.5–6.5** is OK, with a note: above the typical oil-palm band, not harmful.
- **No TDS baseline set** → TDS rules are skipped (noted).
- **`simulated: true`** whenever a TDS rule fired.
- **`oled[0]`** is the upper-case action with `_` replaced by a space (e.g. `SKIP FERTILISER`). For partial data it reads `OK (partial)` / `no pH reading`; when all sensors are null it reads `NO DATA` / `check sensors` with an amber LED.
- **Confidence** comes from the rules (distance from the threshold in sensor-error units, minus 0.1 per missing sensor), blended 50/50 with the M6 tree's probability for the chosen action. `needs_review` (visible on `/latest`) is set when M6 disagrees or confidence is below 0.6.

**`/latest` semantics (D-04).** The dashboard shows the **most recently captured non-buffered** reading per device (v0.2.6, D-16). A buffered replay never replaces a fresh reading, and a seq reset after a reboot cannot pin an old reading. A device that has sent only buffered rows shows its newest row.

### 2.2 `GET /api/v1/devices/{device_id}/calibration` (v0.2.1, D30)
Callable by the device itself (device headers), or by the dashboard (admin token, or open in local mode). Called by the soil node at boot and **every 5 minutes** (v0.2.5) to cache the baseline for LOCAL mode.
```json
{"tds_baseline_ppm": 592.0, "tds_margin": 0.30, "updated_at": "2026-12-10T08:40:00Z", "cal_id": "2026-12-10"}
```
If no baseline is set: `{"tds_baseline_ppm": null, "tds_margin": 0.30, "updated_at": null, "cal_id": null}`.

### 2.3 `POST /api/v1/devices/{device_id}/calibration` (admin)
Body `{"tds_baseline_ppm": 600, "tds_margin": 0.30}`, or `{"use_latest": true, "tds_margin": 0.30}`, which takes the device's latest TDS reading. Optional `cal_id` (defaults to today). Returns the same body as GET.
- `409` if `use_latest` is set and the device has no TDS reading.
- `422` if neither field is given, or the margin is outside 0–1.
- Every change is written to the evidence log (`kind: calibration`).

### 2.4 `GET /api/v1/devices/{device_id}/commands` — camera poll (every 2–3 s)
Returns the oldest unconsumed command and marks it consumed (clear on delivery): `{"cmd": "capture", "id": 12}`, or `{"cmd": "none"}`.

### 2.5 `POST /api/v1/devices/{device_id}/commands` (admin)
Body `{"cmd": "capture"}` → `{"queued": true, "id": 12, "cmd": "capture"}`.

### 2.6 `POST /api/v1/infer/ripeness` — camera → M1
Body: raw JPEG (≤ 5 MB) with device headers. The block comes from the device mapping (`cam-01` → `DEMO-A1`).
```json
{
  "label": "ripe", "confidence": 0.87,
  "probs": {"unripe": 0.03, "underripe": 0.06, "ripe": 0.87, "overripe": 0.04},
  "harvest_advice": "Harvest this round",
  "explanation": "Model attends to the upper of the image (top-20% heat), where the dominant colour is red/orange; 87% ripe vs 6% underripe.",
  "heatmap_url": "/static/heatmaps/ev_000124.png",
  "model_version": "m1-effb0-0.1",
  "evidence_id": "ev_000124",
  "needs_review": false,
  "image_url": "/media/images/ev_000124.jpg"
}
```
- **Final class list:** `unripe, underripe, ripe, overripe`.
- **Heat-map PNG:** original crop and CAM overlay side by side.
- **Errors:** `400` empty or undecodable image; `413` > 5 MB; `503` model not loaded (message says how to train it).
- **Harvest advice (M2 rule, round interval `SAWIT_HARVEST_ROUND_DAYS`, default 10):**
  - unripe → "Not ready — re-check in about two harvest rounds (~20 days)"
  - underripe → "Nearly ready — re-check next round (~10 days)"
  - ripe → "Harvest this round"
  - overripe → "Harvest immediately — loose-fruit and FFA risk; flag block for a shorter round"

## 3. Dashboard / application endpoints (read: open locally, admin token in cloud mode; write: admin)

| Method & path | Purpose | Response (main fields) |
|---|---|---|
| `GET /latest` | Dashboard poll (2 s) | `mode`, `server_time`, `soil[]` (`device_id, block_id, seq, buffered, received_at, captured_at, reading, recommendation, evidence_id, reviews, calibration`), `ripeness` (last result), `devices[]`, `evidence_count` |
| `GET /readings?device_id=&limit=` | Chart series, ordered by `captured_at` (buffered replays fall into place) | list of readings + `action` |
| `GET /evidence?limit=&block_id=&kind=&non_ok=` | Evidence log (newest first) | `evidence_id, created_at, kind, device_id, block_id, record, mspo[], prev_hash, hash` |
| `GET /evidence/{id}` | One record + its reviews | as above + `reviews[]` |
| `POST /evidence/{id}/review` (admin) | Human approve/override; appended as a new record (`kind: review`); overrides are flagged `retraining_candidate` | `{"decision":"approve|override","by":"...","note":"...","override_action":"watch"}` |
| `GET /evidence/verify` | Recompute the SHA-256 chain | `{"ok":true,"checked":44,"head":"…","message":"All 44 records intact"}` or `{"ok":false,"first_bad":"ev_000017",...}` |
| `GET /evidence/export?block_id=&since=` | **MSPO audit pack** (Markdown): chain status, clause coverage, decision table | `text/plain` |
| `GET /compliance/coverage?block_id=` | M7 clause coverage | `criteria[]` (`criterion, title, ref, records, last, status`), `chain` |
| `GET /harvest/plan?crew=` | Harvester allocation (SIMULATED estate) | `blocks[]` (`assigned_harvesters, harvester_days_needed, bunches_at_risk, status`), `bunches_at_risk_total`, `method`, `assumptions` |
| `GET /screening?z=-1.5&p=0.3` | Satellite → drone → ground cascade | `stage1_satellite.flagged[]`; `stage2_drone` (`source, block, palms_scored, survey_cases` = crowns matching a field-survey record, `image`, `latest_live` = the last detector run: `evidence_id, created_at, palm_count, ganoderma_suspects, tile, model_version`); `stage3_ground` (`ranked[]` with `priority, dist_to_confirmed_m`; `basis` = what is ranked, the pre-computed screening file). No metric numbers (S-27) |
| `GET /satellite` | Pre-computed M5 NDVI panel | `blocks[]`, `months[]`, `estate_ndvi[]`, `image`, `source` |
| `GET /meta` | Thresholds, action list, model info | `thresholds`, `actions`, `ripeness_model`, `fertiliser_model` (identity fields only; metric keys are stripped, S-27), `summary_prompt_version` (version of the summary prompt and check; also `/models` → `nlp.prompt_version`) |
| `GET /health` | Liveness | `{"status":"ok","version":"0.2.6","mode":"local","ripeness_model":…,"fertiliser_model":true}` |
| `GET /`, `GET /harvester` | Dashboard, mobile harvester view | HTML |

### 3.1 Dashboard extensions (v0.2.6 + dashboard extensions)
Dashboard-side only. Device endpoints (§2) are unchanged and their responses stay byte-identical to v0.2.6 (regression test on recorded responses, including the duplicate replay). Same auth as §3.

| Method & path | Purpose | Response (main fields) |
|---|---|---|
| `GET /models?include_metrics=false` | Model cards for M1–M7, F2 and the summary service | `models[]` (`id, name, purpose, input, method, data, version, status, last_used, metrics, caveat`), `nlp` (service status, incl. `reasoning_effort_sent`), `metrics_policy`. `status` ∈ `REAL DATA, PROVISIONAL, SIMULATED, RULE-BASED, KNOWLEDGE-BASED, NOT AVAILABLE, AI-PHRASED, TEMPLATE`. `metrics` is `null` by default; with `include_metrics=true` a value appears only for a model whose figure has been independently reproduced on the serving path, labelled "internal test, not a field result" with `n` |
| `GET /summary/estate?llm=true` | Plain-language estate brief (soil actions, crew shortfall, screening flags, chain status) | `scope, text, source, template, status, cached, summary_sha256` |
| `GET /summary/{evidence_id}?llm=true` | Plain-language summary of one decision | as above + `evidence_id`; `404` if unknown |
| `GET /drone/tiles` | Bundled demo drone tiles (survey images shown for illustration) | `tiles[]` (name + metadata from `tiles.json`) |
| `POST /infer/drone` | Run the drone detector (M3 Ganoderma screening + M4 palm count) on one bundled tile; admin token | Either JSON `{"tile": "<name from /drone/tiles>"}` (≤ 4 KB) or a raw `image/jpeg` upload (≤ 5 MiB). `400` bad name / empty / undecodable / too many pixels, `404` not bundled, `413` body too large, `415` other content type, `503` with a `not_yet_available` body when no model is bundled (no record appended); on success `palm_count, ganoderma_suspects, palms[]` (`box, p_ganoderma, flag`), a `ganoderma_screening` evidence record and `evidence_id` |

**Summary rules.** `text` is first produced from an English template over facts already decided by the rules and models. When a language-model endpoint is configured, the template is sent to it with **every fact replaced by a placeholder** (⟦F1⟧, ⟦F2⟧ …: a block ID, an action, a ripeness grade, a count with its noun, a reading with its threshold, a status phrase) plus a short note on what each placeholder is; the real values are never sent. Facts that belong together are one placeholder (an estate role with all its blocks and their counts, e.g. "Crew of 30 is short on DEMO-B1 (25 bunches at risk) and DEMO-C3 (15 bunches at risk)"; a result with its human review). A few fixed label words of the template ("Reason:", "Would be OK if", "Soil actions:", "Satellite screening flags") are shown **outside** their placeholder so the model can see the grammar; they are template text, not model text: the reply must carry each label exactly, directly before its placeholder (only the first letter may change case to fit the sentence). The model may only reword the connecting words between the placeholders. The server first removes layout only (markdown bullets, bold and headers, one known preamble, a leading "Please", line breaks, dashes) and then accepts the reply only if every placeholder appears exactly once, unchanged and **in the template's order**, no other placeholder appears, and the words outside the placeholders come from a short audited list of neutral connecting words (articles, "is", "has", place prepositions such as "on", "in", "with", and "and", "also", "plus"; "for", "from", "block" only before the first placeholder) plus plain punctuation. Right before each placeholder only the words listed for that kind of fact may stand: an instruction only after "needs to", an advice, review flag or next step after punctuation only, a remark after "also" / "the" (and "note that" only before the model cross-check or the screening caveat), so no aside such as "Note:" can be put in front of an action; "note" is allowed once and "also" twice per reply, and no three-word filler may repeat. Wherever the template ends a sentence between two placeholders, the reply must end it there too: nothing but a full stop may follow that placeholder (no ";", ",", ":", "(", dash, "and", "plus", "with" …), so the next fact cannot be added to an open "Reason:" list, a "Would be OK if …" clause or a list of blocks. An ellipsis is not a full stop. Two facts the template separates may not run together without punctuation. No causal, inferential, negating, contrastive, limiting or labelling word ("because", "so", "therefore", "result", "reason", "not", "only", "but" …), no digits, IDs or invisible characters, within a length limit. A reply cut off at the output limit is never checked. Only then are the real values put into the checked text, with the first letter of a plain word fitted to its place in the sentence (case only; IDs, acronyms and status words are never changed) (`source: "llm:<model>"`). Any failure returns the template instead (`source: "template"`, `status: "guard-rejected:<reason>"`). **What this guarantees:** every value, block, action, grade and status shown is the rules'/models' own, each fact keeps its own blocks and counts, and the facts appear in the template's order. **What it does not:** it does not prove the wording reads well or that every sentence is read as the template means it. The wording stays close to the template by design; at the start of the reply or after the last placeholder a neutral word can still be awkward; the allowed words state no cause, negation, condition or limit themselves, but how a reader groups two neighbouring true facts is not something a word list can fully control. The template is always available (`template` field), and the reviewer acts on the facts, not the phrasing. The summary is advisory text only. Calls run outside the request's database work, with an overall deadline (`status: "timeout"`), one at a time, rate-capped, and cached by SHA-256 of (model, prompt version, facts). Free-text review notes are never sent. Summary text is **not** part of the evidence chain; `?llm=false` returns the template immediately.

**Review additions.** `POST /evidence/{id}/review` accepts optional `summary_source` (`template` or `llm:<model>`) and `summary_sha256` (64 hex), stored in the review record as `summary_seen`, so the text a reviewer saw is traceable without hashing it into the chain. For `ganoderma_screening` records, `override_action` ∈ `confirm_suspect | dismiss`.

**Record additions.** New `soil_recommendation` records carry `output.ml.path[]` (`feature, threshold, value, went`): the M6 decision path shown in the decision-flow view. `GET /meta` thresholds add `ph_typical_top` (5.5) for the chart bands.

## 4. Evidence record (stored, hashed)

```json
{
  "evidence_id": "ev_000023", "created_at": "2026-12-10T09:00:03Z", "kind": "soil_recommendation",
  "device_id": "soilnode-01", "block_id": "DEMO-A1",
  "record": {"input": {...payload, "captured_at": "...", "ec_derived": true}, "received_at": "...",
             "calibration": {"device_cal_id": "2026-12-09", "tds_baseline_ppm": 592, "tds_margin": 0.3},
             "output": {...recommendation, "ml": {"model_version": "m6-tree-0.1", "probs": {...}, "attributions": [...]}},
             "rules_version": "INTERFACES-v0.2.6"},
  "mspo": ["TRACEABILITY", "SOIL_FERTILITY", "FERTILISER_RECORDS"],
  "prev_hash": "…", "hash": "sha256(prev_hash + canonical JSON of the fields above)"
}
```
`kind` ∈ `soil_recommendation | ripeness | calibration | review | ganoderma_screening`. MSPO tags map to MS 2530:2022 clauses (`compliance.py`): 4.1.3.1, 4.1.3.4, 4.1.3.5, 4.2.2, 4.5.4, 4.5.5.

## 5. Configuration (environment variables)

| Variable | Default (local) | Cloud |
|---|---|---|
| `SAWIT_MODE` | `local` | `cloud` (dashboard shows CLOUD; enables fail-closed auth) |
| `SAWIT_DEVICE_KEYS` | demo keys (local only) | **required**: `soilnode-01:<key>,cam-01:<key>` |
| `SAWIT_ADMIN_TOKEN` | empty (open) | **required** |
| `SAWIT_RUNTIME_DIR` / `SAWIT_DB` | `src/runtime/` | persistent path, e.g. `/home/data` on App Service |
| `SAWIT_MODEL` | `models/m1_ripeness.onnx` (+ `.json`), looked up next to `app/` first (deploy zip), then in `03_software/models/` | optional override |
| `SAWIT_MODEL_URL` / `SAWIT_MODEL_META_URL` | unset | optional SAS URLs to download the model once if it is not on disk (user-delegation SAS ≤ 6 days, S-18). Not needed when the model ships in the zip |
| `SAWIT_HARVEST_ROUND_DAYS` | 10 | — |
| `SAWIT_M1_LABEL` | `PROVISIONAL` | Status label of the ripeness model card; `REAL_DATA` only after the model is validated on local bunches |
| `SAWIT_DRONE_MODEL` | `models/m34_drone.onnx` (+ `m34_drone.json` beside it, same name), next to `app/` first (deploy zip), then `03_software/models/` | optional override; missing files switch the drone panel to "not available" |
| `SAWIT_DRONE_THREADS` | 1 | ONNX Runtime threads for the drone detector (1 vCPU on B1) |
| `SAWIT_PRELOAD_MODELS` | `0` | `1`: load models at start-up |
| `SAWIT_LLM_API_KEY` | unset (templates only) | Secret for the OpenAI-compatible chat-completions endpoint used for summary phrasing; held only in the platform's settings store, never in the repository or logs. Setting it is the only step needed to enable phrasing |
| `SAWIT_LLM_BASE_URL` / `SAWIT_LLM_MODEL` | `https://llm.grafilab.ai/v1` / `gemini/gemini-3.6-flash` | Endpoint (`<base>/chat/completions`, non-streaming) and model ID |
| `SAWIT_LLM_TEMPERATURE` / `SAWIT_LLM_TOP_P` | 0.2 / 0.95 | Low temperature: the model only rewords the connecting words; a reply that changes a placeholder falls back to the template |
| `SAWIT_LLM_TIMEOUT_S` / `SAWIT_LLM_MAX_TOKENS` | 12 / 1500 | Overall deadline per call / reply budget (room for a reasoning model's hidden tokens; an empty or cut-off reply falls back to the template). Provider errors: invalid key, billing or unknown model → template; out of balance (HTTP 429) → no retry, 10-minute back-off; gateway 5xx → one retry inside the deadline |
| `SAWIT_LLM_REASONING_EFFORT` | `minimal` | Hidden-reasoning budget sent to the model (`off` = field not sent). Rewording placeholders needs no long reasoning; on an HTTP 400 the call is retried once without it; the field is dropped for the process only if that retry succeeds or the 400 body names it (P10a-m-2). `/models` → `nlp.reasoning_effort_sent` shows whether it is still sent |

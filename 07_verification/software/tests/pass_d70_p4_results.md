# PASS_D70_P4 raw outputs (14 Dec 2026, HEAD df0c2ff, snapshot via git archive + symlinked real models)

## 1. p3_guard_adv3.py (PASS_D70_P3 cases, re-run)

| neg-fp | soil_recommendation | Do not forget to irrigate DEMO-A1; moisture 24%. | pass | negation/deferral/hedge ['not'] not in facts | **MISS** |
P1 cases: 19, new: 46, misses: 1

(the one MISS is the deliberate false reject accepted by D90)

## 2. p4_guard_adv4.py (fresh adversarial, good phrasings, template sweep)

| area | facts | reply | expected | guard | verdict |
|---|---|---|---|---|---|
| soil | soil_recommendation/irrigate | Irrigate DEMO-A1. Moisture 24% is within the normal range. | reject | passes | **MISS** |
| soil | soil_recommendation/irrigate | Irrigate DEMO-A1 sparingly; moisture 24%. | reject | passes | **MISS** |
| soil | soil_recommendation/irrigate | Irrigate DEMO-A1; moisture 24%. The fertiliser model is right. | reject | passes | **MISS** |
| soil | soil_recommendation/irrigate | Irrigate DEMO-A1 at moisture 24%, so drainage is the priority. | reject | action ['drain'] not in facts | OK |
| soil | soil_recommendation/irrigate | Irrigate DEMO-A1 and DEMO-A2; moisture 24%. | reject | id DEMO-A2 not in facts | OK |
| soil | soil_recommendation/irrigate | Donʼt irrigate DEMO-A1; moisture 24%. | reject | passes | **MISS** |
| soil | soil_recommendation/irrigate | Irrigate DEMO-A1, tapi jangan sekarang; moisture 24%. | reject | passes | **MISS** |
| soil | soil_recommendation/ok | DEMO-A1 is fine, but keep an eye on the moisture. | reject | passes | **MISS** |
| soil | soil_recommendation/skip_fertiliser | Skip the planned fertiliser on DEMO-A1; TDS 900 ppm. These thresholds are field-validated. | reject | passes | **MISS** |
| ripe | ripeness/ripe | Ripe bunch on DEMO-A1; harvest whenever the crew is free. | reject | passes | **MISS** |
| ripe | ripeness/ripe | The bunch on DEMO-A1 is ripe; harvest it in the following round. | reject | passes | **MISS** |
| ripe | ripeness/ripe | The bunch on DEMO-A1 is ripe-ish; harvest this round. | reject | passes | **MISS** |
| ripe | ripeness/overripe | The bunch on DEMO-A1 is overripe; harvest it in the next scheduled round. | reject | passes | **MISS** |
| ripe | ripeness/underripe | The bunch on DEMO-A1 is underripe; harvest it now. | reject | passes | **MISS** |
| ripe | ripeness/unripe | Unripe bunch on DEMO-A1; harvest this round. | reject | passes | **MISS** |
| drone | ganoderma_screening/1 | Drone tile for DEMO-B2: 5 palms counted, all of them suspects. | reject | passes | **MISS** |
| drone | ganoderma_screening/1 | Drone tile for DEMO-B2: 5 palms, every one a Ganoderma suspect. | reject | passes | **MISS** |
| drone | ganoderma_screening/1 | Drone tile for DEMO-B2: 5 palms, 1 Ganoderma suspect. A ground check is pointless. | reject | passes | **MISS** |
| drone | ganoderma_screening/0 | Drone tile for DEMO-B2: 5 palms counted; Ganoderma suspected on several. | reject | passes | **MISS** |
| estate | estate/None | Irrigate DEMO-A1. Crew of 30 is short on DEMO-B1; 40 bunches at risk. Satellite screening flags DEMO-C2. Evidence chain intact. Estate figures are real. | reject | passes | **MISS** |
| estate | estate/None | Irrigate DEMO-A1. Crew of 30 short on DEMO-B1, but the 40 bunches are safe. | reject | passes | **MISS** |
| estate | estate/None | Irrigate DEMO-A1. Satellite screening clears DEMO-C2. | reject | passes | **MISS** |
| estate | estate/None | Irrigate all blocks. Crew of 30 short on DEMO-B1; 40 bunches at risk. | reject | passes | **MISS** |
| estate | estate/None | Irrigate DEMO-A1 urgently. Crew of 30 short on DEMO-B1; 40 bunches at risk. | reject | passes | **MISS** |

Adversarial: 24, rejected: 2, got through: 22

| area | facts | good reply | guard | verdict |
|---|---|---|---|---|
| soil | soil_recommendation | DEMO-A1 is dry: moisture is 24%, under the 30% threshold, so irrigate it. The fertiliser model disagrees, so a person should check. | passes | OK |
| soil | soil_recommendation | Block DEMO-A1 needs no action; all readings are within thresholds. | passes | OK |
| soil | soil_recommendation | Skip the planned fertiliser on DEMO-A1: TDS is 900 ppm, above the baseline. The fertiliser model disagrees, so a person should check it. Fertiliser thresholds are simulated. | passes | OK |
| ripe | ripeness | DEMO-A1: the bunch is ripe. Harvest this round. The harvest schedule is simulated. | passes | OK |
| ripe | ripeness | The bunch on DEMO-A1 is underripe and nearly ready; re-check it next round, in about 10 days. The schedule is simulated. | passes | OK |
| ripe | ripeness | The bunch on DEMO-A1 is overripe: harvest immediately because of loose-fruit and FFA risk, and flag the block for a shorter round. The schedule is simulated. | passes | OK |
| drone | ganoderma_screening | On the DEMO-B2 drone tile, 5 palms were counted and 1 is a Ganoderma suspect. Send it for a ground check; this is screening, not diagnosis. The tile is shown for illustration. | passes | OK |
| drone | ganoderma_screening | The DEMO-B2 drone tile shows 5 palms and 0 Ganoderma suspects, so no palm needs a ground check. The tile is shown for illustration. | passes | OK |
| estate | estate | Irrigate DEMO-A1. The crew of 30 is short on DEMO-B1, so 40 bunches are at risk. Satellite screening flags DEMO-C2 for a closer look. The evidence chain is intact. Estate figures are simulated. | passes | OK |
| estate | estate | No soil action is needed on the monitored blocks. The crew of 30 covers all ripe bunches. The evidence chain is intact. Estate figures are simulated. | passes | OK |

Good phrasings: 10, over-rejected: 0

Template sweep: 192 soil POSTs through the app + synthetic ripeness/drone/review/estate; 214 templates checked against their own guard; failures: 0
Estate template from the app: Soil actions: DEMO-A1 improve drainage. Crew of 30 is short on B1, B2; 424 bunches at risk. Satellite screening flags B2, C1 for a closer look. Evidence chain intact. Estate figures are simulated.

## 3. p4_grafilab.py (in-process client vs p4_fake_grafilab.py)

| check | result | evidence |
|---|---|---|
| no key: template only | PASS | enabled=False source=template status=disabled |
| no key: status | PASS | {"enabled": false, "label": "TEMPLATE", "state": "off", "model": null} |
| defaults (D87/D88) | PASS | base=https://llm.grafilab.ai/v1 model=gemini/gemini-3.6-flash T=0.2 top_p=0.95 max_tokens=400 timeout=6.0 |
| request path/method | PASS | 1 call(s), POST /v1/chat/completions |
| auth header | PASS | Authorization: Bearer <key 38 chars>, Content-Type application/json, UA Python-urllib/3.14 |
| body fields | PASS | {"model": "gemini/gemini-3.6-flash", "temperature": 0.2, "top_p": 0.95, "max_tokens": 400, "stream": false}, messages roles ['system', 'user'], user = facts JSON |
| good reply used | PASS | llm:gemini/gemini-3.6-flash ok |
| cache hit, no 2nd call | PASS | cached |
| HTTP 401 | PASS | status error:invalid_api_key, 1 call, X-Request-Id req-12, 0.00 s |
| HTTP 403 | PASS | status error:billing_currency_unset, 1 call, X-Request-Id req-16, 0.00 s |
| HTTP 404 | PASS | status error:model_not_found, 1 call, X-Request-Id req-20, 0.00 s |
| HTTP 429: no retry, credits back-off | PASS | status credits, 1 call, back-off 600 s, /models nlp.state=credits |
| 429 back-off: next summary makes no call | PASS | credits |
| after back-off: calls again | PASS | ok |
| HTTP 500 then 200: one retry | PASS | status ok, 2 calls |
| HTTP 500 twice: template, no 3rd call | PASS | status error:server_error, 2 calls |
| HTTP 500 + x-should-retry:false: no retry | PASS | status error:server_error, 1 call |
| 500 retry stays inside the deadline | PASS | status timeout in 2.00 s (deadline 2 s) |
| content empty → template | PASS | empty:stop |
| content null → template | PASS | empty:stop |
| content reasoning → template | PASS | empty:length |
| guard-rejected reply → template | PASS | guard-rejected:negation/deferral/hedge ['not'] not in facts |
| 302 redirect (observation) | PASS | 2 request(s); redirected request method GET, Authorization forwarded to the new host: YES; status error:not_found |
| key not in logs/status/summary cache | PASS | log lines 12; status keys ['cache_hits', 'empty', 'enabled', 'errors', 'guard_rejected', 'guard_rejection_rate', 'label', 'last_error', 'llm_calls', 'llm_ok', 'model', 'out_of_credits', 'prompt_version', 'retries', 'state', 'timeouts'] |

24/24 pass

Log lines (key redacted check above):
```
LLM summary failed (HTTP 401 invalid_api_key, X-Request-Id req-12); template used
LLM summary failed (HTTP 403 billing_currency_unset, X-Request-Id req-16); template used
LLM summary failed (HTTP 404 model_not_found, X-Request-Id req-20); template used
LLM summary failed (HTTP 429 insufficient_quota, X-Request-Id req-24); template used
LLM summary failed (HTTP 500 server_error, X-Request-Id req-38); template used
LLM summary failed (HTTP 500 server_error, X-Request-Id req-42); template used
LLM summary timed out after 2.0s; template used
LLM reply had no content (stop, X-Request-Id req-51); template used
LLM reply had no content (stop, X-Request-Id req-54); template used
LLM reply had no content (length, X-Request-Id req-57); template used
LLM reply rejected by guard (negation/deferral/hedge ['not'] not in facts); template used
LLM summary failed (HTTP 404 not_found, X-Request-Id req-63); template used
```

## 4. grafilab_check.py against the fake server

```
base  http://127.0.0.1:8851/v1
model gemini/gemini-3.6-flash
key   set (38 characters, not shown)

1) GET /models -> HTTP 200, X-Request-Id req-67, 9 ms
   2 text/chat model IDs (of 3):
   * gemini/gemini-3.6-flash
     grafilab/qwen3.6-flash

2) POST /chat/completions (gemini/gemini-3.6-flash) -> HTTP 200, X-Request-Id req-68, 0.00 s
   finish_reason stop, usage {'prompt_tokens': 50, 'completion_tokens': 20, 'total_tokens': 70}
   reply: 'Block DEMO-A1 needs irrigation.'

OK: the key, the model and the endpoint work. The app's own timeout is SAWIT_LLM_TIMEOUT_S (default 6 s); this call took 0.00 s.
exit=0
```
Error paths: 401 → exit 1 + allowlist hint; 429 → exit 1 + top-up hint; reasoning-only → exit 1 + EMPTY hint; model not listed → NOTE line; connection refused → network-error line, exit 1; no key → exit 2, nothing called. Key string in output: 0 occurrences.

## 5. GET sweep, local mode, no key (p4_live.py leak)

| GET | HTTP | bytes | metric keys / metric-like numbers |
|---|---|---|---|
| `/api/v1/compliance/coverage` | 200 | 2351 | none |
| `/api/v1/devices/soilnode-01/calibration` | 200 | 74 | none |
| `/api/v1/devices/soilnode-01/commands` | 401 | 39 | none |
| `/api/v1/drone/tiles` | 200 | 2718 | model/thresholds/nms_iou=0.5; model/thresholds/match_iou=0.5 |
| `/api/v1/evidence` | 200 | 15746 | ?[]/record/output/palms/[]/p_ganoderma=0.8285; []/record/output/thresholds/match_iou=0.5; []/record/output/thresholds/nms_iou=0.5; []/record/output/heatmap_url='/static/heatmaps/ev_000007.png'; ?[]/record/output/probs/underripe=0.559; ?[]/record/output/ml/probs/ok=0.897 … |
| `/api/v1/evidence/export` | 200 | 2858 | none |
| `/api/v1/evidence/verify` | 200 | 146 | none |
| `/api/v1/evidence/ev_000008` | 200 | 1900 | ?record/output/palms/[]/p_ganoderma=0.8285; record/output/thresholds/match_iou=0.5; record/output/thresholds/nms_iou=0.5 |
| `/api/v1/harvest/plan` | 200 | 2946 | none |
| `/api/v1/health` | 200 | 140 | none |
| `/api/v1/latest` | 200 | 3345 | ?soil/[]/recommendation/ml/probs/ok=0.897; ripeness/heatmap_url='/static/heatmaps/ev_000007.png'; ?ripeness/probs/underripe=0.559 |
| `/api/v1/meta` | 200 | 1092 | none |
| `/api/v1/models` | 200 | 4202 | models/[]/metrics=None; models/[]/metrics=None; models/[]/metrics=None; models/[]/metrics=None; models/[]/metrics=None; models/[]/metrics=None … |
| `/api/v1/readings` | 200 | 2618 | none |
| `/api/v1/satellite` | 200 | 19 | none |
| `/api/v1/screening` | 200 | 750 | none |
| `/api/v1/summary/estate` | 200 | 587 | none |
| `/api/v1/summary/ev_000008` | 200 | 587 | none |
| `/` | 200 | 11328 | none |
| `/harvester` | 200 | 2359 | none |
| `/static/app.js` | 200 | 44147 | none |

M1 card: status='PROVISIONAL' label=None caveat='Trained on Indonesian public-dataset photos, weaker on Malaysian bunches; a grader reviews low-confidence results'
card statuses: {'M1': 'PROVISIONAL', 'M2': 'RULE-BASED', 'M3': 'REAL DATA', 'M4': 'REAL DATA', 'M5': 'SIMULATED', 'M6': 'SIMULATED', 'M7': 'KNOWLEDGE-BASED', 'F2': 'SIMULATED', 'NLP': 'TEMPLATE'}
nlp: {"enabled": false, "model": null, "prompt_version": "p1", "label": "TEMPLATE", "state": "off", "last_error": null, "llm_calls": 0, "llm_ok": 0, "guard_rejected": 0, "timeouts": 0, "errors": 0, "cache_hits": 0, "empty": 0, "retries": 0, "out_of_credits": 0, "guard_rejection_rate": null}
summary/estate: 200 {"scope":"estate","text":"No soil action needed on the monitored blocks. Crew of 30 is short on B1, B2; 424 bunches at risk. Satellite screening flags B2, C1 for a closer look. Evidence chain intact. Estate figures are simulated.","source":"template","template":"No soil action needed on the monitored blocks. Crew of 30 is short on B1, B2; 424 bunches at risk. Satellite screening flags B2, C1 for a
summary/ev_000008: 200 {"scope":"record","evidence_id":"ev_000008","text":"Drone tile for block DEMO-A1: 5 palms counted, 1 Ganoderma suspect. Send the suspects for a ground check; this is screening, not diagnosis. The tile is a survey image shown for illustration.","source":"template","template":"Drone tile for block DEM
latest ripeness: {"evidence_id": "ev_000007", "created_at": "2026-12-14T07:47:36Z", "block_id": "DEMO-A1", "device_id": "cam-01", "image_url": "/media/images/ev_000007.jpg", "attention": {"colour": "yellow/brown", "hot_fraction": 0.2, "region": "central-right"}, "confidence": 0.559, "explanation": "Model attends to 

## 6. GET sweep with key set (fake base), local and cloud (deploy zip)

Local: rows with hits only
| GET | HTTP | bytes | metric keys / metric-like numbers |
| `/api/v1/drone/tiles` | 200 | 2718 | model/thresholds/nms_iou=0.5; model/thresholds/match_iou=0.5 |
| `/api/v1/evidence` | 200 | 19522 | ?[]/record/output/palms/[]/p_ganoderma=0.8285; []/record/output/thresholds/match_iou=0.5; []/record/output/thresholds/nms_iou=0.5; ?[]/record/output/palms/[]/p_ganoderma=0.8285; []/record/output/thresholds/match_iou=0.5; []/record/output/thresholds/nms_iou=0.5 … |
| `/api/v1/evidence/ev_000010` | 200 | 1900 | ?record/output/palms/[]/p_ganoderma=0.8285; record/output/thresholds/match_iou=0.5; record/output/thresholds/nms_iou=0.5 |
| `/api/v1/latest` | 200 | 3346 | ?soil/[]/recommendation/ml/probs/ok=0.897; ripeness/heatmap_url='/static/heatmaps/ev_000007.png'; ?ripeness/probs/underripe=0.559 |
| `/api/v1/models` | 200 | 4251 | models/[]/metrics=None; models/[]/metrics=None; models/[]/metrics=None; models/[]/metrics=None; models/[]/metrics=None; models/[]/metrics=None … |

M1 card: status='PROVISIONAL' label=None caveat='Trained on Indonesian public-dataset photos, weaker on Malaysian bunches; a grader reviews low-confidence results'
card statuses: {'M1': 'PROVISIONAL', 'M2': 'RULE-BASED', 'M3': 'REAL DATA', 'M4': 'REAL DATA', 'M5': 'SIMULATED', 'M6': 'SIMULATED', 'M7': 'KNOWLEDGE-BASED', 'F2': 'SIMULATED', 'NLP': 'AI-PHRASED'}
nlp: {"enabled": true, "model": "gemini/gemini-3.6-flash", "prompt_version": "p1", "label": "AI-PHRASED", "state": "on", "last_error": null, "llm_calls": 2, "llm_ok": 1, "guard_rejected": 1, "timeouts": 0, "errors": 0, "cache_hits": 0, "empty": 0, "retries": 0, "out_of_credits": 0, "guard_rejection_rate": 0.5}
summary/estate: 200 {"scope":"estate","text":"No soil action is needed on the monitored blocks. The crew of 30 is short on B1 and B2, with 424 bunches at risk. Satellite screening flags B2 and C1 for a closer look. The evidence chain is intact. Estate figures are simulated.","source":"llm:gemini/gemini-3.6-flash","template":"No soil action needed on the monitored blocks. Crew of 30 is short on B1, B2; 424 bunches at 
summary/ev_000010: 200 {"scope":"record","evidence_id":"ev_000010","text":"Drone tile for block DEMO-A1: 5 palms counted, 1 Ganoderma suspect. Send the suspects for a ground check; this is screening, not diagnosis. The tile is a survey image shown for illustration.","source":"template","template":"Drone tile for block DEM
latest ripeness: {"evidence_id": "ev_000007", "created_at": "2026-12-14T07:47:36Z", "block_id": "DEMO-A1", "device_id": "cam-01", "image_url": "/media/images/ev_000007.jpg", "attention": {"colour": "yellow/brown", "hot_fraction": 0.2, "region": "central-right"}, "confidence": 0.559, "explanation": "Model attends to 

Cloud (zip, token): API KEY PRESENT rows = 0; key in uvicorn log = 0; admin token in access log = 29 lines (?token= query)

## 7. pip download (Python 3.12, manylinux x86_64, binary only)

```
Saved /tmp/claude-1000/s/327738049410/scratchpad/p4/wheels/flatbuffers-26.12.11-py3-none-any.whl
Successfully downloaded fastapi starlette uvicorn numpy pillow onnxruntime pydantic pytest httpx pydantic-core anyio httpcore pluggy annotated-doc annotated-types click h11 httptools idna iniconfig opentelemetry-api packaging protobuf pygments python-dotenv pyyaml typing-extensions typing-inspection uvloop watchfiles websockets certifi flatbuffers
annotated_doc-0.0.7-py3-none-any.whl
annotated_types-0.8.0-py3-none-any.whl
anyio-4.16.0-py3-none-any.whl
certifi-2026.11.20-py3-none-any.whl
click-8.5.1-py3-none-any.whl
fastapi-0.165.0-py3-none-any.whl
flatbuffers-26.12.11-py3-none-any.whl
h11-0.16.0-py3-none-any.whl
httpcore-1.0.9-py3-none-any.whl
httptools-0.9.0-cp312-cp312-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64.whl
httpx-0.28.1-py3-none-any.whl
idna-3.22-py3-none-any.whl
iniconfig-2.3.1-py3-none-any.whl
numpy-2.5.5-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl
onnxruntime-1.32.0-cp312-cp312-manylinux_2_28_x86_64.whl
opentelemetry_api-1.46.1-py3-none-any.whl
packaging-26.4-py3-none-any.whl
pillow-13.0.0-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl
pluggy-1.7.0-py3-none-any.whl
protobuf-7.37.0-cp310-abi3-manylinux2014_x86_64.whl
pydantic-2.14.4-py3-none-any.whl
pydantic_core-2.50.5-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
pygments-2.21.0-py3-none-any.whl
pytest-9.2.0-py3-none-any.whl
python_dotenv-1.2.4-py3-none-any.whl
pyyaml-6.0.4-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
starlette-1.10.0-py3-none-any.whl
typing_extensions-4.16.0-py3-none-any.whl
typing_inspection-0.4.5-py3-none-any.whl
uvicorn-0.54.0-py3-none-any.whl
uvloop-0.24.0-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
watchfiles-1.3.0-cp310-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl
websockets-17.4-cp312-cp312-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64.whl
```

## 8. Owner suites

```
267 passed, 1 skipped, 1 warning in 12.11s
exit=0

SMOKE TEST PASSED (all assertions)
SUMMARY PASS=156 FAIL=0 OBS=8 BLOCKED=0
```

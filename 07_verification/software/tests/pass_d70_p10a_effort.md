PROMPT_VERSION = 'p4-d104'; fake server 127.0.0.1:8884

| check | result | evidence |
|---|---|---|
| defaults: max_tokens 1500, timeout 12, reasoning_effort minimal | PASS | {'max_tokens': 1500, 'timeout': 12.0, 'reasoning_effort': 'minimal'} |
| empty env values = defaults | PASS | minimal |
| default request body: reasoning_effort minimal, max_tokens 1500, stream false | PASS | {'reasoning_effort': 'minimal', 'max_tokens': 1500, 'temperature': 0.2, 'top_p': 0.95} |
| SAWIT_LLM_REASONING_EFFORT='off' -> field None | PASS | None |
| SAWIT_LLM_REASONING_EFFORT='OFF' -> field None | PASS | None |
| SAWIT_LLM_REASONING_EFFORT=' Off ' -> field None | PASS | None |
| SAWIT_LLM_REASONING_EFFORT='low' -> field 'low' | PASS | low |
| SAWIT_LLM_REASONING_EFFORT='high' -> field 'high' | PASS | high |
| SAWIT_LLM_REASONING_EFFORT='none' -> field 'none' | PASS | none |
| SAWIT_LLM_REASONING_EFFORT='default' -> field None | PASS | None |
| 400 on reasoning_effort -> exactly one retry without the field, reply used | PASS | 2 requests, status ok, retries 1 |
| retry body otherwise identical (messages, max_tokens) | PASS |  |
| next call: field not sent, single request | PASS | 1 requests |
| OBS: effort_refused is NOT exposed in status() / /models (cannot see that minimal effort was dropped) | PASS | not in status() keys |
| 400 (not about the field) with field sent -> 2 requests, then error -> template | PASS | 2 req, error:bad_request |
| ... and the field is then disabled for the process lifetime (observation) | PASS | True |
| 400 with field not sent -> no retry | PASS | 1 req, error:bad_request |
| 400 then 500 on the retry -> stop (no third request) | PASS | 2 req, error:server_error |
| 400 with < 0.5 s left -> no retry, template, within deadline | PASS | 1 req, error:invalid_request_error, 0.80 s |
| finish_reason length + valid placeholder text -> empty:length (never checked) | PASS | empty:length |
| finish_reason length + empty content -> empty:length | PASS | empty:length |
| summarise: cut-off reply -> template, source template, status empty:length | PASS | empty:length |
| cut-off is not cached as a rejection: next request calls again and is accepted | PASS | ok |
| finish_reason stop -> accepted (AI-PHRASED) | PASS | ok |
| finish_reason missing -> treated as complete | PASS | ok |
| finish_reason content_filter with text -> checked by the guard like any reply (observation) | PASS | ok |
| Authorization header carries the fake key (sanity) | PASS |  |
| fake key never in logs | PASS | 736 log chars |
| fake key never in status() | PASS |  |
| grafilab_check: SAWIT_LLM_MAX_TOKENS=777 used in steps 2 and 3 | PASS | rc 0, max_tokens [777, 777] |
| grafilab_check: step 3 = the app's body (reasoning_effort minimal, app messages) | PASS | minimal |
| grafilab_check prints finish_reason in steps 2 and 3 | PASS |  |
| grafilab_check never prints the key | PASS |  |
| grafilab_check default max_tokens 1500 | PASS | [1500, 1500] |
| grafilab_check: cut-off -> NOTE printed | PASS | ["   finish_reason length, usage {'prompt_tokens': 400, 'completion_tokens': 30, 'total_tokens': 430}", "   finish_reason length, usage {'prompt_tokens': 400, 'completion_tokens': 30, 'total_tokens': 430}", '   NOTE: the |
| grafilab_check: cut-off still says 'placeholder check: accepted' (observation) | PASS | ["placeholder check: accepted; shown as: 'Block DEMO-A1: irrigate. Reason: Soil moisture 24."] |
| grafilab_check: step 3 HTTP 400 with effort -> NOTE, exit code unchanged (0) | PASS | rc 0 |
| grafilab_check: effort off -> 'reasoning_effort not sent' | PASS |  |

38/38 pass

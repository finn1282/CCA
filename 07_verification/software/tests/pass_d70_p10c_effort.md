<frozen site>:101: RuntimeWarning: Unexpected value in sys.prefix, expected /home/zhen/Documents/taylors/CCA/03_software/.venv, got /home/zhen/Documents/taylors/CCA/03_software/src/../.venv
<frozen site>:101: RuntimeWarning: Unexpected value in sys.exec_prefix, expected /home/zhen/Documents/taylors/CCA/03_software/.venv, got /home/zhen/Documents/taylors/CCA/03_software/src/../.venv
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
| P10a-m-2 fixed: status() reasoning_effort_sent false after the provider named the field | PASS | False |
| status() reasoning_effort_sent true by default (key set) | PASS | True |
| status() reasoning_effort_sent false when off | PASS |  |
| 400 NOT naming the field, retry without it succeeds -> reply used, field then dropped (probe) | PASS | 2 req, ok, refused True |
| 400 (not about the field) with field sent -> 2 requests, then error -> template | PASS | 2 req, error:bad_request |
| P10a-m-2 fixed: ... and the field stays ON (400 had another cause, retry failed) | PASS | False |
| ... next call still sends reasoning_effort | PASS |  |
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
| fake key never in logs | PASS | 1016 log chars |
| fake key never in status() | PASS |  |
| grafilab_check: SAWIT_LLM_MAX_TOKENS=777 used in steps 2 and 3 | PASS | rc 0, max_tokens [777, 777] |
| grafilab_check: step 3 = the app's body (reasoning_effort minimal, app messages) | PASS | minimal |
| grafilab_check prints finish_reason in steps 2 and 3 | PASS |  |
| grafilab_check never prints the key | PASS |  |
| grafilab_check default max_tokens 1500 | PASS | [1500, 1500] |
| grafilab_check: cut-off -> NOTE printed | PASS | ["   finish_reason length, usage {'prompt_tokens': 400, 'completion_tokens': 30, 'total_tokens': 430}", "   finish_reason length, usage {'prompt_tokens': 400, 'completion_tokens': 30, 'total_tokens': 430}", '   NOTE: the |
| P10a-m-3 fixed: grafilab_check cut-off -> 'the app shows the template', no 'accepted' | PASS | ['cut off: the app shows the template (the placeholder check is not run on a partial reply).'] |
| grafilab_check: step 3 HTTP 400 with effort -> NOTE, exit code unchanged (0) | PASS | rc 0 |
| grafilab_check: effort off -> 'reasoning_effort not sent' | PASS |  |

42/42 pass

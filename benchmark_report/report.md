# Agent Smith benchmark report

## 1. Intermediary metrics

| Model | First read_file step | First edit_file step | First run_tests() step | Last final_answer() step | Tests-pass → final_answer gap | Pass % | Avg response sec | Avg retries |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| codestral-2508 | 2.14 | 6.33 | 7.33 | 10.33 | 2.17 | 57.14% (from 7) | 0.75 | 0.00 |
| deepseek-flash | 2.00 | 15.00 | 1.00 | 25.00 | 2.00 | 100.00% (from 1) | 2.30 | 0.00 |
| models/gemini-3.5-flash-lite | 2.14 | 8.29 | 9.57 | 8.80 | 1.40 | 71.43% (from 7) | 4.96 | 0.04 |
| models/gemini-3.6-flash | 1.25 | 2.67 | 3.67 | 5.00 | 0.67 | 75.00% (from 4) | 27.60 | 0.01 |
| nvidia/nemotron-3.5-lightning:free | 2.00 | 11.00 | 10.33 | 4.00 | 1.00 | 66.67% (from 3) | 1.36 | 0.00 |
| openai/gpt-oss-120b | 3.57 | 8.83 | 4.29 | 13.83 | 1.67 | 85.71% (from 7) | 0.54 | 0.56 |
| openai/gpt-oss-20b | 2.33 | 8.50 | 5.83 | 11.60 | 1.00 | 71.43% (from 7) | 0.46 | 0.52 |
| qwen3.8:27b-mlx | 1.86 | 6.57 | 7.00 | 10.00 | 1.67 | 85.71% (from 7) | 66.45 | 0.00 |

## 2. Provider reliability

| Provider | Runs | Average response sec | Average retries | Observed availability / limitations |
| --- | --- | --- | --- | --- |
| DeepSeek | 1 | 2.30 | 0.00 | 0/1 runs have a non-empty error field |
| Google Gemini | 11 | 13.19 | 0.03 | 4/11 runs have a non-empty error field: Error - The solution was not provided!
Maximum number of input tokens reached!
 Delay because of provider free API restriction: 90s / Error - The solution was not provided!
Maximum number of input tokens reached!
Delay because of provider free API restriction: 37s / Error: Can`t get llm response'!
All 1 API keys failed for provider OpenRouter Error code: 429 - [{'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.6-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.\nPlease retry in 18h15m24.004080971s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://aistudio.google.com/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'description': 'Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.', 'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier', 'quotaDimensions': {'location': 'global', 'model': 'gemini-3.6-flash'}, 'quotaValue': '20'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '65724s'}]}}] Error: Can`t get llm response'!
All 1 API keys failed for provider OpenRouter Error code: 429 - [{'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.6-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.\nPlease retry in 18h14m23.859379117s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://aistudio.google.com/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'description': 'Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.', 'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier', 'quotaDimensions': {'model': 'gemini-3.6-flash', 'location': 'global'}, 'quotaValue': '20'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '65663s'}]}}] Error - The solution was not provided!
 |
| Groq | 14 | 0.50 | 0.54 | 3/14 runs have a non-empty error field: Error - The solution was not provided!
Maximum number of input tokens reached!
 / Error: A third identical sanbox call in a row.Error - The solution was not provided!
 |
| Mistral | 7 | 0.75 | 0.00 | 2/7 runs have a non-empty error field: Error - The solution was not provided!
Maximum number of iterations reached!
 / Error - Can not check the solution!
 |
| OpenRouter | 3 | 1.36 | 0.00 | 1/3 runs have a non-empty error field: Error - The solution was not provided!
Maximum number of iterations reached!
 |
| telegreen.lv | 7 | 66.45 | 0.00 | 2/7 runs have a non-empty error field: Time is up!  (Duration: 2270s > Max time: 900s)
 / Error - The solution was not provided!
Maximum number of input tokens reached!
Time is up! (Duration: 6243s > Max time: 900s)
 |
| unknown | 43 | — | — | 0/43 runs have a non-empty error field |

## Notes on interpretation

- Step averages exclude runs where the corresponding event was not detected.
- Pass % is based on `SolutionOutput.success`, not an independent SWE-bench
  evaluation. For benchmark validity, use the evaluator's verified result if
  you have it.
- Response time is the mean of `StepMetrics.request_time_ms` values divided by
  1000. It is an average per recorded step/request, not end-to-end task time.
- Retries are averaged from `StepMetrics.retries` per recorded step.
- The tests-pass → final_answer gap is
  `last_final_answer_step - first_tests_pass_step`.
- Provider availability cannot be established from task-success flags. The
  provider table reports how many result files have a non-empty top-level
  `error` field and shows example errors. This is an observed run-level signal,
  not an uptime/SLA measurement.
- The test-pass detector is regex-based. Review or customize it for the exact
  output produced by your test runner.

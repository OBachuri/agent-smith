# Agent Smith Benchmark Report

## Setup

### Tasks:
| Task | Repository | Description |
| --- | --- | --- |
|	pydata__xarray-4629	|	Xarray	|	Existing baseline	|
|	sympy__sympy-14711	|	SymPy	|	Existing baseline	|
|	sympy__sympy-13480	|	SymPy	|	Existing baseline	|
|	sympy__sympy-18189	|	SymPy	|	Second SymPy problem	|
|	sympy__sympy-20428	|	SymPy	|	Challenge candidate. This task had very poor results in one public comparison, making it a useful challenge candidate.|
|	django__django-11066	|	Django	|	Easier baseline	|
|	django__django-13512	|	Django	|	More discriminative task. This task showed different success rates across agent implementations, making it interesting for distinguishing agent capabilities.	|



### Models:
|	Name	|	Id	|	Provider	|
| --- | --- | --- |
|	[GPT-OSS-120b](https://developers.openai.com/api/docs/models/gpt-oss-120b)	|	openai/gpt-oss-120b	|	groq.com	|
|	[GPT-OSS-20b](https://developers.openai.com/api/docs/models/gpt-oss-20b)	|	openai/gpt-oss-20b	|	groq.com	|
|	[Codestral-2508](https://docs.mistral.ai/models/codestral-25-08)	|	codestral-2508	|	mistral.ai	|
|	[Gemini 3.5 Flash-Lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite)	|	gemini-3.5-flash-lite	|	[Google AI Studio](https://googleapis.com)	|
|	[Gemini 3.6 Flash](https://aistudio.google.com/docs/pricing#gemini-3.6-flash) | gemini-3.6-flash | [Google AI Studio](https://googleapis.com) |
|	[NVIDIA: Nemotron 3.5 Lightning (free)](https://openrouter.ai/nvidia/nemotron-3.5-lightning:free)	|	nvidia/nemotron-3.5-lightning:free	|	[Open router](https://openrouter.ai/)	|
|	[Qwen3.8-27B-MLX](https://huggingface.co/Qwen/Qwen3.8-27B)	|	qwen3.8:27b-mlx	|	Ollama on Mac M4 24Gb RAM	|



## Results

### Results table:
| Task	|	Model	|	Success	|	Solution generated	|	Tokens	|	Input tokens	|	Output	tokens	|	Execution time	|	Iterations	|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	pydata__xarray-4629	|	openai/gpt-oss-120b	|	Pass	|	Yes	|	38962	|	37910	|	1052	|	51s	|	10	|
|	sympy__sympy-14711	|	openai/gpt-oss-120b	|	Pass	|	Yes	|	13432	|	12762	|	640	|	12s	|	6	|
|	sympy__sympy-13480	|	openai/gpt-oss-120b	|	Pass	|	Yes	|	55526	|	54735	|	791	|	153s	|	11	|
|	sympy__sympy-18189	|	openai/gpt-oss-120b	|	Pass	|	Yes	|	107834	|	106430	|	1404	|	48s	|	15	|
|	sympy__sympy-20428	|	openai/gpt-oss-120b	|	Fail: >300k input tokens	|	No	|	317461	|	315369	|	2092	|	54s	|	30	|
|	django__django-11066	|	openai/gpt-oss-120b	|	Pass	|	Yes	|	53734	|	52942	|	999	|	37s	|	11	|
|	django__django-13512	|	openai/gpt-oss-120b	|	Pass	|	Yes	|	135149	|	133741	|	1408	|	25s	|	20	|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	pydata__xarray-4629	|	openai/gpt-oss-20b	|	Pass	|	Yes	|	41747	|	41747	|	413	|	12s	|	9	|
|	sympy__sympy-14711	|	openai/gpt-oss-20b	|	Pass	|	Yes	|	31210	|	29734	|	1476	|	12s	|	11	|
|	sympy__sympy-13480	|	openai/gpt-oss-20b	|	Pass	|	Yes	|	10607	|	10242	|	365	|	16s	|	6	|
|	sympy__sympy-18189	|	openai/gpt-oss-20b	|	Pass	|	Yes	|	100896	|	100010	|	886	|	79s	|	17	|
|	sympy__sympy-20428	|	openai/gpt-oss-20b	|	Fail: >300k input tokens	|	No	|	307658	|	304880	|	2778	|	32s	|	29	|
|	django__django-11066	|	openai/gpt-oss-20b	|	Fail: (call the same tool in a loop)	|	No	|	36432	|	35882	|	550	|	3s	|	9	|
|	django__django-13512	|	openai/gpt-oss-20b	|	Pass	|	Yes	|	101301	|	100294	|	1007	|	22s	|	15	|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	pydata__xarray-4629	|	codestral-2508	|	Pass	|	Yes	|	11722	|	11604	|	118	|	14s	|	5	|
|	sympy__sympy-14711	|	codestral-2508	|	Fail: >30 steps (reads the same files in a loop)	|	No	|	102938	|	101964	|	974	|	29s	|	30	|
|	sympy__sympy-13480	|	codestral-2508	|	Pass	|	Yes	|	12907	|	12399	|	508	|	23s	|	7	|
|	sympy__sympy-18189	|	codestral-2508	|	Pass	|	Yes	|	22094	|	21879	|	215	|	55s	|	7	|
|	sympy__sympy-20428	|	codestral-2508	|	Fail: Solution not pass tests |	Yes, but it fail tests	|	275911	|	274762	|	1149	|	97s	|	30	|
|	django__django-11066	|	codestral-2508	|	Pass	|	Yes	|	19120	|	18901	|	219	|	28s	|	8	|
|	django__django-13512	|	codestral-2508	|	Fail: Solution not pass tests |	Yes, but it fail tests	|	11658	|	11528	|	130	|	27s	|	5	|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	pydata__xarray-4629	|	gemini-3.5-flash-lite	|	Pass	|	Yes	|	28079	|	27909	|	170	|	15s	|	6	|
|	sympy__sympy-14711	|	gemini-3.5-flash-lite	|	Fail: >300k input tokens	|	No - Passed the tests but newer called final_answer()	|	337315	|	336248	|	1067	|	60s	|	26	|
|	sympy__sympy-13480	|	gemini-3.5-flash-lite	|	Pass	|	Yes	|	12447	|	12291	|	156	|	41s	|	6	|
|	sympy__sympy-18189	|	gemini-3.5-flash-lite	|	Pass	|	Yes	|	13518	|	13318	|	200	|	53s	|	5	|
|	sympy__sympy-20428	|	gemini-3.5-flash-lite	|	Fail: >300k input tokens	|	No	|	309736	|	308695	|	1041	|	51s	|	22	|
|	django__django-11066	|	gemini-3.5-flash-lite	|	Pass	|	Yes	|	26049	|	25849	|	200	|	105s	|	7	|
|	django__django-13512	|	gemini-3.5-flash-lite	|	Pass	|	Yes	|	195416	|	194629	|	787	|	311s	|	20	|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	pydata__xarray-4629	|	gemini-3.6-flash	|	Pass	|	Yes	|	25135	|	23557	|	1578	|	42s	|	3	|
|	sympy__sympy-14711 | gemini-3.6-flash | Provider unavailable (HTTP 503) | No | 18371 | 18195 | 176 | 104s | 6 |
|	sympy__sympy-13480 | gemini-3.6-flash | Pass | Yes | 47835 | 47204 | 631 | 227s | 11 |
|	sympy__sympy-18189 | gemini-3.6-flash | Over budget (10,000 output-token limit) | Yes | 20142 | 2108 | 18034 | 129s | 1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	pydata__xarray-4629	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	13119	|	12991	|	136	|	128s	|	6	|
|	sympy__sympy-14711	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	65167	|	63731	|	1436	|	192s	|	18	|
|	sympy__sympy-13480	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	6537	|	6423	|	114	|	65s	|	4	|
|	sympy__sympy-18189	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	9666	|	9511	|	155	|	98s	|	4	|
|	sympy__sympy-20428	|	qwen3.8:27b-mlx	|	Fail: >300k input tokens	|	No	|	317914	|	315571	|	2343	|	6243s	|	28	|
|	django__django-11066	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	26305	|	25739	|	464	|	566s	|	7	|
|	django__django-13512	|	qwen3.8:27b-mlx	|	Fail: Duration > 900s	|	Yes	|	120358	|	120358	|	2017	|	2270s	|	21	|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	pydata__xarray-4629	|	nvidia/nemotron-3.5-lightning:free	|	Pass	|	Yes	|	15835	|	15373	|	462	|	14s	|	4	|
|	sympy__sympy-14711 | nvidia/nemotron-3.5-lightning:free | Fail: >30 steps  | No | 139756 | 137414 | 2342 | 53s | 30 |
|	sympy__sympy-13480	|	nvidia/nemotron-3.5-lightning:free	|	Pass	|	Yes	|	15877	|	15334	|	543	|	23s	|	8	|


### Provider reliability

| Provider	|	Average response, sec	|	Average retries | Runs | Overall availability, limitations	|
| --- | --- | --- | --- | --- |
| [Open router](https://openrouter.ai/)	|	1.36	|	0.00	|	3	| 50 free requests per day. There are no interesting free models in December 2026. |
| groq.com	|	0.50	|	0.54	|	14	| Free acoount - 8000 input tokens in minute. |
| [Google AI Studio](https://googleapis.com)	|	13.19 |	0.03	|	11	|For free tokens maximum for 30 requests per day, limit on request per minute, work only in weekend and from 1:00 to 8:00 (with limitation to 15:00) in workday  |
| mistral.ai	|	0.75	|	0.00	|	7	|	A specific selection of models. A bank card is required for registration.	|
| Ollama on Mac M4 24Gb RAM |	66.45	|	0	|	7	|	Too slow	|


Gemini 3.6 Flash was run on Agent Smith commit `9699aa9` at four requests per minute, with a 30-step cap, 300,000 input tokens, 10,000 output tokens, and a 900-second timeout. The three runs made 19 model requests. Google returned two HTTP 503 capacity errors and zero HTTP 429 responses. Elapsed times include request pacing. Fresh Docker runs verified both submitted patches, with 45 tests passing on `sympy__sympy-13480` and 43 passing on `sympy__sympy-18189`. The latter exceeded the output-token limit and counts as over budget.



### Intermediary metrics

|	Model 	|	First read file	|	First edit	file |	First run tests	|	final_answer step | Tests-pass -> final_answer gap | Pass % | Avg response, sec | Avg retries |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	[GPT-OSS-120b](https://developers.openai.com/api/docs/models/gpt-oss-120b)	| 3.57 | 8.83 | 4.29 | 13.83 | 1.67 | 85.71% (from 7) | 0.54 | 0.56 |
|	[GPT-OSS-20b](https://developers.openai.com/api/docs/models/gpt-oss-20b)	| 2.33 | 8.50 | 5.83 | 11.60 | 1.00 | 71.43% (from 7) | 0.46 | 0.52 |
|	[Codestral-2508](https://docs.mistral.ai/models/codestral-25-08)	| 2.14 | 6.33 | 7.33 | 10.33 | 2.17 | 57.14% (from 7) | 0.75 | 0.00 |
|	[Gemini 3.5 Flash-Lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite)	| 2.14 | 8.29 | 9.57 | 8.80 | 1.40 | 71.43% (from 7) | 4.96 | 0.04 |
|	[Gemini 3.6 Flash](https://aistudio.google.com/docs/pricing#gemini-3.6-flash) | 1.25 | 2.67 | 3.67 | 5.00 | 0.67 | 75.00% (from 4) | 27.60 | 0.01 |
|	[NVIDIA: Nemotron 3.5 Lightning (free)](https://openrouter.ai/nvidia/nemotron-3.5-lightning:free)	| 2.00 | 11.00 | 10.33 | 4.00 | 1.00 | 66.67% (from 3) | 1.36 | 0.00 |
|	[Qwen3.8-27B-MLX](https://huggingface.co/Qwen/Qwen3.8-27B)	| 1.86 | 6.57 | 7.00 | 10.00 | 1.67 | 85.71% (from 7) | 66.45 | 0.00 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-flash | 2.00 | 15.00 | 1.00 | 25.00 | 2.00 | 100.00% (from 1) | 2.30 | 0.00 |



## Ablation study

Before:
| Task	|	Model	|	Success	|	Solution generated	|	Tokens	|	Input tokens	|	Output	tokens	|	Execution time	|	Iterations	|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	django__django-13512	|	openai/gpt-oss-120b	|	Fail: >30 steps	|	No	|	302492	|	298923	|	3569	|	36s	|	40	|

After:
| Task	|	Model	|	Success	|	Solution generated	|	Tokens	|	Input tokens	|	Output	tokens	|	Execution time	|	Iterations	|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	django__django-13512	|	openai/gpt-oss-120b	|	Pass	|	Yes	|	135149	|	133741	|	1408	|	25s	|	20	|

This is result of addition following into system prompt:
```
	# Mandatory workflow:
	- There must be at list 3 steps:
	1) search code, read files
	2) change and then run tests `run_tests()`
	3) if test success: call `final_answer(get_patch())`
```

## Paid development diagnostic

DeepSeek V4.1 Flash 1017 ran through the direct DeepSeek API on Agent Smith commit `9699aa9` from [PR #65](https://github.com/kapustazh/agent-smith/pull/65). This paid, single-task run is outside the required free-tier comparison. It used a 50-step cap, a 500,000-input-token budget, a 20,000-output-token budget, and a 2,700-second timeout.

| Task | Model | Outcome | Input tokens | Output tokens | Time | Steps |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| sympy__sympy-14711 | `deepseek-flash` | Patch submitted, 4/4 tests passed in fresh Docker | 179,854 | 9,080 | 86s | 25 |

The run returned zero HTTP 429 responses. The submitted diff and tool traces are in the [run JSON](benchmark/deepseek-flash-diagnostic/sympy__sympy-14711/solution.json). The original task evaluation script was used for the [independent Docker verification](benchmark/deepseek-flash-diagnostic/sympy__sympy-14711/verification.json).

## Conclusions

For your final pipeline was selected gpt-oss-120b on groq.com - it delivered the best results during testing, and the provider itself has proven to be reliable.

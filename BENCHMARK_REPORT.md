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
|	GPT-OSS-120b	|	openai/gpt-oss-120b	|	groq.com	|
|	Codestral-2508	|	codestral-2508	|	mistral.ai	|
|	Qwen3.8-27B-MLX	|	qwen3.8:27b-mlx	|	Ollama on Mac M4 24Gb RAM	|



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
|	django__django-13512	|	openai/gpt-oss-120b	|	Fail: >30 steps	|	No	|	302492	|	298923	|	3569	|	36s	|	40	|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	pydata__xarray-4629	|	codestral-2508	|	Pass	|	Yes	|	11722	|	11604	|	118	|	14s	|	5	|
|	sympy__sympy-14711	|	codestral-2508	|	Fail: >30 steps (reads the same files in a loop)	|	No	|	102938	|	101964	|	974	|	29s	|	30	|
|	sympy__sympy-13480	|	codestral-2508	|	Pass	|	Yes	|	12907	|	12399	|	508	|	23s	|	7	|
|	sympy__sympy-18189	|	codestral-2508	|	Pass	|	Yes	|	22094	|	21879	|	215	|	55s	|	7	|
|	sympy__sympy-20428	|	codestral-2508	|	Fail: Solution not pass tests |	Yes, but it fail tests	|	275911	|	274762	|	1149	|	97s	|	30	|
|	django__django-11066	|	codestral-2508	|	Pass	|	Yes	|	19120	|	18901	|	219	|	28s	|	8	|
|	django__django-13512	|	codestral-2508	|	Fail: Solution not pass tests |	Yes, but it fail tests	|	11658	|	11528	|	130	|	27s	|	5	|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	pydata__xarray-4629	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	13119	|	12991	|	136	|	128s	|	6	|
|	sympy__sympy-14711	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	65167	|	63731	|	1436	|	192s	|	18	|
|	sympy__sympy-13480	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	6537	|	6423	|	114	|	65s	|	4	|
|	sympy__sympy-18189	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	9666	|	9511	|	155	|	98s	|	4	|
|	sympy__sympy-20428	|	qwen3.8:27b-mlx	|	Fail: >300k input tokens	|	No	|	317914	|	315571	|	2343	|	6243s	|	28	|
|	django__django-11066	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	26305	|	25739	|	464	|	566s	|	7	|
|	django__django-13512	|	qwen3.8:27b-mlx	|	Fail: Duration > 900s	|	Yes	|	120358	|	120358	|	2017	|	2270s	|	21	|


### Provider reliability


### Intermediary metrics

|	Model / Task	|	First read file	|	First edit	file |	First run tests	|	final_answer step | Tests-pass -> final_answer gap |
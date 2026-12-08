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
|	Qwen3.8-27B-MLX	|	qwen3.8:27b-mlx	|	Ollama on Mac M4 24Gb RAM	|
|	GPT-OSS-120b	|	openai/gpt-oss-120b	|	groq.com	|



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
|	pydata__xarray-4629	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	13119	|	12991	|	136	|	128s	|	6	|
|	sympy__sympy-14711	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	65167	|	63731	|	1436	|	192s	|	18	|
|	sympy__sympy-13480	|	qwen3.8:27b-mlx	|	Pass	|	Yes	|	6537	|	6423	|	114	|	65s	|	4	|
|	sympy__sympy-18189	|	qwen3.8:27b-mlx	|
|	sympy__sympy-20428	|	qwen3.8:27b-mlx	|
|	django__django-11066	|	qwen3.8:27b-mlx	|
|	django__django-13512	|	qwen3.8:27b-mlx	|



### Provider reliability


### Intermediary metrics

|	Model / Task	|	First read file	|	First edit	file |	First run tests	|	final_answer step | Tests-pass -> final_answer gap |
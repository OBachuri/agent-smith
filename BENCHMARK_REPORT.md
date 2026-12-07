# Agent Smith Benchmark Report

## Setup

### Tasks:
| Task | Repository | Description |
| --- | --- | --- |
|	sympy__sympy-14711	|	SymPy	|	Existing baseline	|
|	sympy__sympy-13480	|	SymPy	|	Existing baseline	|
|	sympy__sympy-18189	|	SymPy	|	Second SymPy problem	|
|	sympy__sympy-20428	|	SymPy	|	Challenge candidate. This task had very poor results in one public comparison, making it a useful challenge candidate.|
|	django__django-11066	|	Django	|	Easier baseline	|
|	django__django-13512	|	Django	|	More discriminative task. This task showed different success rates across agent implementations, making it interesting for distinguishing agent capabilities.	|
|	pydata__xarray-4629	|	Xarray	|	Existing baseline	|



### Models:
|	Name	|	Id	|	Provider	|
| --- | --- | --- |
|	Qwen3.8-27B-MLX	|	qwen3.8:27b-mlx	|	Ollama on Mac M4 24Gb RAM	|
|	GPT-OSS-120b	|	openai/gpt-oss-120b	|	groq.com	|



## Results

### Results table:
| Task	|	Model	|	Success	|	Solution generated	|	Tokens	|	Input tokens	|	Output	tokens	|	Execution time	|	Iterations	|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|	sympy__sympy-14711	|	GPT-OSS-120b	|	Pass	|
|	sympy__sympy-13480	|	GPT-OSS-120b	|	Pass	|
|	sympy__sympy-18189	|
|	sympy__sympy-20428	|
|	django__django-11066	|
|	django__django-13512	|
|	pydata__xarray-4629	|	GPT-OSS-120b	|	Pass	|



### Provider reliability


### Intermediary metrics

|	Model / Task	|	First read file	|	First edit	file |	First run tests	|	final_answer step | Tests-pass -> final_answer gap |
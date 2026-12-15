*This project has been created as part of the 42 curriculum by mnestere, obachuri, iiunusov.*

# Agent Smith

## Description

Agent Smith turns a Python programming task into a tested solution through a
**Thought → Code → Observation** loop. The model writes Python that calls
tools through the Model Context Protocol (MCP). The agent feeds the results
back to the model so it can revise its work.

| Benchmark | Input | Execution environment | Final answer |
| --- | --- | --- | --- |
| [MBPP](cache/mbpp_task.json) | A programming problem and assertions | Deno and Pyodide | Python source |
| [SWE-bench](cache/swebench_task.json) | A repository issue, Docker image and evaluation script | Docker workspace at `/testbed` | Git patch |

[Instructions](#instructions) · [Architecture](#system-architecture) · [Sandbox](#sandbox-design) · [MCP tools](#tool-implementation-details) · [Benchmarks](#benchmark-results-and-analysis) · [Resources](#resources)

## Instructions

### Install

Run commands from the repository root. Install [uv](https://docs.astral.sh/uv/)
and [Node.js with npm](https://nodejs.org/). The project requires Python 3.11
or newer. The agent sandbox requires Linux x86-64 with Landlock and seccomp.
You can also run the standalone MCP servers on macOS. For SWE-bench tasks,
start [Docker](https://docs.docker.com/engine/install/) and check `docker info`.

```bash
make install
```

This installs the locked Python dependencies including Deno, installs Pyodide
from the npm lockfile and creates the sandbox working directory.

### Try a tool without an API key

Run two assertions against a small function. This exercises the MBPP server
and its execution environment without an LLM, Docker or a dataset download.

```bash
uv run fastmcp call mcp_tools_mbpp.py run_tests \
  code='def add(a, b): return a + b' \
  test_list='["assert add(2, 3) == 5", "assert add(-1, 1) == 0"]'
```

![Ghostty showing the FastMCP result with success true and both tests passing](docs/mbpp-tests.png)

FastMCP wraps the tool's JSON string in `result`. Change the first expected
value to `6` to see a failure with `success=false` and an assertion error.

### Configure a model

Create a local `.env` in the repository root. Replace the placeholders with
an OpenAI-compatible provider's API base URL, model ID and key. Keep keys out
of version control. The standalone MCP servers do not need these credentials.

```dotenv
LLM_PROVIDER_NAME=Groq
LLM_PROVIDER_URL=https://api.groq.com/openai/v1
LLM_MODEL=openai/gpt-oss-120b
LLM_API_KEYS='["YOUR_API_KEY"]'
```

Use a JSON array for multiple keys. Set `LLM_REQUESTS_PER_MINUTE` or pass
`--rpm` to pace requests across keys and retries. The agent waits after each
attempt and rounds delays up, so actual throughput can be lower than the limit.

<details>
<summary>Optional settings and CLI help</summary>

See [.env.template](.env.template) for examples. Leave optional flags unset
to keep them off. The agents treat nonempty environment strings as enabled.

| Setting | Effect |
| --- | --- |
| `AS_LLM_REASONING` | Request model reasoning where supported |
| `AS_LLM_TOOL_SANDBOX` | Expose the sandbox as a model tool |
| `AS_LLM_DISABLE_TOOL_VALIDATION` | Disable tool validation |
| `AS_PRINT_DEBUG` | Print debugging information |

```bash
uv run python -m agent_mbpp --help
uv run python -m agent_swebench --help
```

</details>

### Run an agent

Choose one of the bundled tasks. Each command writes a separate solution JSON
file. Model requests consume provider quota. The first SWE-bench run may need
to download the task image.

```bash
uv run python -m agent_mbpp \
  --task-file cache/mbpp_task.json --output cache/mbpp_solution.json
```

```bash
uv run python -m agent_swebench \
  --task-file cache/swebench_task.json --output cache/swebench_solution.json
```

## System architecture

![Two benchmark agents share a sandbox and connect to their respective MCP servers](docs/agent-smith-architecture.svg)

The MBPP and SWE-bench agents each manage the model conversation and save
the answer. Both use the same sandbox program as an MCP client. The sandbox
discovers tools and builds a Python manual from their schemas. Each MCP server
owns its benchmark's execution environment.

## Agent loop explanation

![Agent loop from model decision through tool execution and observation](docs/agent_smith_loop.svg)

1. **Thought.** The model receives the task, tool manual and previous observations.
2. **Code.** The agent extracts Python and sends it to the sandbox. For example,
   the model can call `print(list_files(pattern="*.py"))` to locate source files.
3. **Observation.** The sandbox returns output or an error. The model can then
   read a file, edit it and run tests before deciding whether to revise the fix.

The sandbox built-in `final_answer` ends a successful loop. MBPP uses
`final_answer(solution_code)`. SWE-bench uses `final_answer(get_patch())`.

<details>
<summary>Follow one model request across process boundaries</summary>

![Task initialization, code extraction, MCP requests and results](docs/agent-smith-flow.svg)

</details>

## Sandbox design

A parent process manages MCP connections, validates tool arguments and
relays results. A restricted Python worker retains variables between turns.
The sandbox limits imports, filesystem access, execution time, memory and
output. The [configuration template](src/sandbox_template.json) sets the
limits. The benchmark servers run candidate tests separately from the worker.

Use `uv run sandbox --help` to see the connection options. For an interactive
session, follow the [connection guide](docs/integration.md). End each code
submission with `<<<END_COMMAND>>>` on its own line.

![Ghostty showing the sandbox CLI with the template path, stdio and server options](docs/sandbox-help.png)

See [sandbox design and restrictions](docs/sandbox.md) for the worker lifecycle.

## Tool implementation details

Discover the current signatures from either server. In sandbox Python, pass
tool arguments by keyword. Omit optional arguments to use their defaults.
Only pass `None` if the signature allows it.

```bash
uv run fastmcp list mcp_tools_mbpp.py
uv run fastmcp list mcp_tools_swebench.py
```

### MBPP MCP server

`run_tests(code, test_list, test_imports=None)` starts a fresh Deno process
running Python through Pyodide. It executes the supplied imports, solution
and assertions in order in one namespace. The JSON result contains `success`
and `output`. Errors identify the failing import, solution line or test.
The runtime uses an in-memory filesystem and has no network access.

See the [execution contract](docs/mbpp-sandbox-contract.md) for import
restrictions, watchdogs and output limits.

### SWE-bench MCP server

The agent calls `agent_smith_swebench_start_task` with the task's
`docker_image` and `eval_script` before the first model turn. The sandbox
omits the setup tool from the model's manual only when both its name and
the `agent-smith/internal` metadata flag match. Other servers can expose
`start_task` normally. Direct MCP clients must keep the same connection
open for setup and subsequent calls.

| Tool | What it does |
| --- | --- |
| `list_files` | Recursively list files matching a glob |
| `read_file` | Read a numbered range of lines |
| `search_code` | Find literal text or opt into regular expressions |
| `search_function_or_class_definition_in_code` | Locate Python definitions by exact name |
| `find_references` | Resolve references and aliases at a source line |
| `edit_file` | Replace one unique text match |
| `run_command` | Run a shell command and return output and exit status |
| `run_tests` | Run the evaluation script on a disposable copy of the workspace |
| `get_patch` | Build a Git diff including new files |

Read the test logs as well as the exit code. The evaluation script determines
what a zero exit code means. Before Docker setup, repository tools can operate
on the host checkout set by `TESTBED_PATH`, and shell commands run with the
server's permissions. See [SWE-bench server notes](docs/swebench-server.md).

### Test the integration

```bash
make lint
make test
make test-docker
```

The last command builds a Docker fixture and checks task execution and cleanup.
The [MCP run guide](docs/usage.md) walks through a failing test, an edit,
a passing test and the resulting patch. See [MCP architecture](docs/architecture.md)
for execution boundaries and [integration](docs/integration.md) for transports.

## Benchmark results and analysis

Five models completed the same seven SWE-bench tasks in the reported comparison.
Average response time measures one provider request, not the whole task.

| Model | Passed | Solve rate | Mean response time |
| --- | ---: | ---: | ---: |
| GPT-OSS-120B | 6/7 | 85.71% | 0.54 s |
| Qwen3.8-27B-MLX | 6/7 | 85.71% | 66.45 s |
| GPT-OSS-20B | 5/7 | 71.43% | 0.46 s |
| Gemini 3.5 Flash-Lite | 5/7 | 71.43% | 4.96 s |
| Codestral-2508 | 4/7 | 57.14% | 0.75 s |

GPT-OSS-120B on Groq tied Qwen on solved tasks and responded faster on
average. The team selected it for the final pipeline. One task changes the
solve rate by about 14 percentage points, so the ranking is sensitive to task
selection. The [full benchmark report](BENCHMARK_REPORT.md) includes partial
runs, provider retries, token usage and the ablation study.

## Resources

- [MBPP dataset](https://huggingface.co/datasets/google-research-datasets/mbpp) and [SWE-bench](https://www.swebench.com/original.html)
- [MCP Python SDK](https://modelcontextprotocol.github.io/python-sdk/) and [FastMCP](https://gofastmcp.com/)
- [Deno permissions](https://docs.deno.com/runtime/fundamentals/security/) and [Pyodide](https://pyodide.org/en/stable/)
- [Chat Completions API](https://platform.openai.com/docs/api-reference/chat), [Groq](https://console.groq.com/docs/) and [OpenRouter](https://openrouter.ai/)

### AI usage

The team used ChatGPT (GPT-5 and GPT-6) and Gemini (2.5 and 3.0) for
architecture discussions, README structure, CI configuration, MBPP runtime
and MCP implementation, and tests. Codex helped check the documentation
against the CLI and capture the Ghostty examples. The moulinette was unchanged.

## License

This project was created for educational use as part of the 42 curriculum.

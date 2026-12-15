*This project has been created as part of the 42 curriculum by mnestere, obachuri, iiunusov.*

# Agent Smith

## Description

Agent Smith takes a programming problem or a repository issue and produces
a Python function or a Git patch. The agent can test a proposed fix, inspect
the failure and try again before submitting its answer.

[Quick start](#instructions) · [Run an agent](#run-an-agent) · [Architecture](#system-architecture) · [MCP tools](#tool-implementation-details) · [Testing](#testing) · [Benchmarks](#benchmark-results-and-analysis)

| Benchmark | Input | Execution environment | Final answer |
| --- | --- | --- | --- |
| [MBPP](cache/mbpp_task.json) | A programming problem and assertions | Deno and Pyodide | Python source |
| [SWE-bench](cache/swebench_task.json) | A repository issue, Docker image and evaluation script | Docker workspace at `/testbed` | Git patch |

## How a task becomes a solution

![The agent repeats Thought, Code and Observation until it submits a final answer](docs/agent_smith_loop.svg)

<details>
<summary>See how the model, agent and sandbox exchange data</summary>

![The agent sends prompts to the model, runs Python in the sandbox and uses the observations to produce a solution JSON file.](docs/agent-loop-data-flow.svg)

</details>

1. **Load the task.** The agent reads the task JSON. The sandbox discovers
   tools through the Model Context Protocol (MCP) and turns their schemas
   into a Python reference for the model.
2. **Thought.** The model uses the task and previous observations to choose
   the next step. For a failing test, it might first locate the function under test.
3. **Code.** The agent sends the model's Python to the sandbox. A call such as
   `print(read_file(filepath="calc.py"))` asks the SWE-bench server for source lines.
4. **Observation.** The model sees the result, edits the function and runs
   tests. A failing assertion gives it evidence for the next iteration.
5. **Submit.** The sandbox built-in `final_answer` receives the solution code
   for MBPP or the result of `get_patch()` for SWE-bench. The agent writes
   the answer, step history and usage metrics to the output JSON.

## Instructions

### Install

Run commands from the repository root. Install [uv](https://docs.astral.sh/uv/)
and [Node.js with npm](https://nodejs.org/). The project requires Python 3.11
or newer. The agent sandbox runs on Linux x86-64 with Landlock and seccomp
or on macOS with Seatbelt, including Apple silicon (ARM64). For SWE-bench
tasks, start [Docker](https://docs.docker.com/engine/install/) and check
`docker info`.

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

Choose **one** provider and save its settings in a local `.env` at the
repository root. Replace the key placeholder and keep the file private.

**OpenRouter** routes each request to an available free model. The selected
model can vary between requests.

```dotenv
LLM_PROVIDER_NAME=OpenRouter
LLM_PROVIDER_URL=https://openrouter.ai/api/v1
LLM_MODEL=openrouter/free
LLM_API_KEYS='["YOUR_OPENROUTER_KEY"]'
```

**Groq** lets you select a specific model, such as the one used for the
final benchmark pipeline.

```dotenv
LLM_PROVIDER_NAME=Groq
LLM_PROVIDER_URL=https://api.groq.com/openai/v1
LLM_MODEL=openai/gpt-oss-120b
LLM_API_KEYS='["YOUR_GROQ_KEY"]'
```

### .env file options

Both agents read the provider settings above from `.env`. To use multiple
keys, replace `LLM_API_KEYS` with a JSON array such as
`LLM_API_KEYS='["key_1", "key_2", "key_3"]'`.

Uncomment only the options you need. Any nonempty value, including `False`,
enables an `AS_` flag. Leave it unset to keep it off.

```dotenv
# AS_LLM_REASONING=True                # --reasoning
# AS_LLM_TOOL_SANDBOX=True             # --tool-sandbox
# AS_LLM_DISABLE_TOOL_VALIDATION=True  # --disable-tool-validation
# AS_PRINT_DEBUG=True                  # --print-debug
# LLM_REQUESTS_PER_MINUTE=4            # --rpm 4
```

The request limit applies across keys and retries within one agent process.
Use `--provider-api-keys-file` to load another `.env` file. See the
[configuration template](.env.template) for all settings.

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

Open the output file and check `solution`, `steps` and `error`. The `success`
field records the agent's assessment. Run the benchmark tests to verify it.
For a repeatable comparison, [run the same task three times](docs/usage.md#repeat-an-agent-run).

### CLI options

```bash
uv run python -m agent_mbpp --help
uv run python -m agent_swebench --help
```

Both agents accept the same flags. The options below show the SWE-bench
defaults. MBPP has lower iteration, token and timeout limits.

```text
╭─ Options ────────────────────────────────────────────────────────────────────╮
│ *  --task-file                  <file>                 Path to the JSON file │
│                                                        containing tasks      │
│                                                        (must exist).         │
│                                                        [required]            │
│ *  --output                     <file>                 Path to the JSON file │
│                                                        for saving the        │
│                                                        generated solutions.  │
│                                                        [required]            │
│    --model-name                 <str>                  LLM Model name        │
│    --provider-url               <str>                  Provider API URL.     │
│    --provider-api-key           <str>                  Provider API KEY.     │
│    --provider-api-keys-file     <file>                 Path to a .env file   │
│                                                        containing API keys   │
│                                                        in LLM_API_KEYS.      │
│    --print-debug                                       Print additional      │
│                                                        information during    │
│                                                        run.                  │
│    --reasoning                                         Use the default       │
│                                                        reasoning settings.   │
│    --max-iterations             <int range>            Maximum steps to      │
│                                 [1<=x<=900]            solve the task.       │
│                                                        [default: 30]         │
│    --max-in-tokens              <int range>            Maximum input tokens. │
│                                 [100<=x<=2000000]      [default: 300000]     │
│    --max-out-tokens             <int range>            Maximum output        │
│                                 [100<=x<=1000000]      tokens.               │
│                                                        [default: 10000]      │
│    --timeout                    <int range>            Timeout - Maximum     │
│                                 [1<=x<=99000]          time in seconds.      │
│                                                        [default: 900]        │
│    --tool-sandbox                                      Expose the            │
│                                                        execute_sandbox tool  │
│                                                        to the model.         │
│    --disable-tool-validation                           Ask the provider to   │
│                                                        skip tool validation. │
│    --print-model-list                                  Print Provider model  │
│                                                        list.                 │
│    --rpm                        <int range>            Maximum requests per  │
│                                 [0<=x<=9000]           minute.               │
│                                                        [default: 0]          │
│    --help                                              Show this message and │
│                                                        exit.                 │
╰──────────────────────────────────────────────────────────────────────────────╯
```

See [SWE-bench agent options](docs/swebench-server.md#agent-cli-options)
for a terminal example and the differences between agents.

## System architecture

![Two benchmark agents share a sandbox and connect to their respective MCP servers](docs/agent-smith-architecture.svg)

The MBPP and SWE-bench agents each manage the model conversation and save
the answer. Both use the same sandbox program as an MCP client. The sandbox
discovers tools and builds a Python manual from their schemas. Each MCP server
owns its benchmark's execution environment.

<details>
<summary>Trace the calls between the agent, model, sandbox and MCP server</summary>

![Task initialization, code extraction, MCP requests and results](docs/agent-smith-flow.svg)

</details>

## Sandbox design

A parent process manages MCP connections, validates tool arguments and
relays results. A restricted Python worker retains variables between turns.
The sandbox limits imports, filesystem access, execution time, memory and
output. The [configuration template](src/sandbox_template.json) sets the
limits. The benchmark servers run candidate tests separately from the worker.

See [sandbox design](docs/sandbox.md) for restrictions and
[interactive setup](docs/integration.md) for connection options.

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

The agent starts a Docker workspace with the task's `docker_image` and
`eval_script`. The [setup call](docs/swebench-server.md) runs once before
the model starts using the following tools.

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

## Testing

| Command | What it checks |
| --- | --- |
| `make lint` | Python style and types with flake8 and mypy |
| `make test` | Unit tests, MCP transports and the MBPP runtime |
| `make test-docker` | SWE-bench execution, patch generation and container cleanup |

To test the pipeline without a provider key, follow the
[Docker walkthrough](docs/usage.md#test-swe-bench). The fixture starts with
`add(2, 3)` returning `-1`. After the edit, the test passes and the patch
shows exactly which line changed.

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

- **Benchmarks** — [MBPP source](https://github.com/google-research/google-research/tree/master/mbpp), [MBPP dataset](https://huggingface.co/datasets/google-research-datasets/mbpp), [SWE-bench](https://www.swebench.com/original.html)
- **MCP** — [Architecture](https://modelcontextprotocol.io/docs/learn/architecture), [Python SDK](https://modelcontextprotocol.github.io/python-sdk/), [FastMCP](https://gofastmcp.com/)
- **Execution** — [Deno permissions](https://docs.deno.com/runtime/fundamentals/security/), [Pyodide](https://pyodide.org/en/stable/), [Docker](https://docs.docker.com/engine/)

### LLM API providers

- [OpenRouter](https://openrouter.ai/) · [Quick start](https://openrouter.ai/docs/quickstart) · [Free model router](https://openrouter.ai/openrouter/free)
- [Groq](https://console.groq.com/docs/) · [Supported models](https://console.groq.com/docs/models)
- [OpenAI Chat Completions API](https://platform.openai.com/docs/api-reference/chat) for the request and response format used by compatible providers.

### AI usage

The team used ChatGPT and Gemini to discuss the architecture, draft documentation,
configure CI and develop the MBPP server, runtime and tests. Codex helped verify
CLI examples, capture terminal screenshots and test MCP tool discovery.

## License

This project was created as part of the 42 curriculum.

It is intended for educational purposes.

*This project has been created as part of the 42 curriculum by mnestere, obachuri, iiunusov.*

---

# Agent Smith
Building an agentic framework capable of autonomously solving coding challenges (create and fix code on Python).

Autonomous reasoning, code generation, and execution.

## Description

### System architecture


### Agent loop explanation

![Agent loop](docs/agent_smith_loop.svg)
Agent Smith operates in an iterative **Thought** → **Code** → **Observation** loop.
1. **Thought**: The LLM analyzes the task, considers the current state, and determines the next action.
2. **Code**: The LLM generates Python code containing calls to available MCP tools. The Agent passes this code to the Sandbox for execution.
3. **Observation**: The Sandbox executes the requested operations through the MCP Server and returns their results to the Agent. These results are added to the conversation context.

The Agent repeats this cycle, allowing the LLM to inspect code, modify files, run tests, and refine its solution.
The loop terminates when the LLM calls final_answer() with the completed solution




### Sandbox design

See the [Sandbox README](docs/sandbox.md)

### Tool implementation details

See the [MCP run guide](docs/usage.md) and [architecture](docs/architecture.md).

### Benchmark results and analysis

See the [BENCHMARK_REPORT.md](BENCHMARK_REPORT.md)

## Instructions

###  Requirement

Install uv, Deno and Node.js/npm for MBPP. Docker is required only for SWE-bench.

Docker install - https://docs.docker.com/engine/install/

Install uv: 
```
pip install uv
# or
curl -LsSf https://astral.sh/uv/install.sh | sh
# check 
uv --version
```

Install deno:
```
curl -fsSL https://deno.land/install.sh | sh
```

### Using 

MBPP Agent:
``` 
	uv run python -m agent_mbpp --task-file cache/mbpp_task.json --output cache/mbpp_solution.json
```

SWE Agent:
``` 
	uv run python -m agent_swebench --task-file cache/mbpp_task.json --output cache/mbpp_solution.json
```

```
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
│    --provider_api_keys_file     <file>                 Path to .env file     │
│                                                        containing API Keys   │
│                                                        (LLM_API_KEYS='["key… │
│                                                        "key_2"]').           │
│    --print-debug                                       Print additional      │
│                                                        information during    │
│                                                        run.                  │
│    --reasoning                                         Model can't work      │
│                                                        without reasoning.    │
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
│    --tool-sandbox                                      Expose to LLM         │
│                                                        "execute_sandbox(pyt… │
│                                                        in standart tools     │
│                                                        list.                 │
│    --disable-tool-validation                           Not generate error if │
│                                                        LLM try to call tool  │
│                                                        not from tools list.  │
│    --print-model-list                                  Print Provider model  │
│                                                        list.                 │
│    --rpm                        <int range>            Maximum request to    │
│                                 [0<=x<=9000]           LLM in minute.        │
│                                                        [default: 0]          │
│    --help                                              Show this message and │
│                                                        exit.                 │
╰──────────────────────────────────────────────────────────────────────────────╯
```
### .env file options

```
LLM_PROVIDER_NAME=Test1
LLM_PROVIDER_URL="https://example.com"
LLM_MODEL="gpt-42"
# Pass multiple keys as a JSON array string
LLM_API_KEYS='["key_1", "key_2", "key_3"]'
# --reasoning
AS_LLM_REASONING=True

# --tool_sandbox
AS_LLM_TOOL_SANDBOX=True

# --disable-tool-validation
AS_LLM_DISABLE_TOOL_VALIDATION=True

# --print-debug
AS_PRINT_DEBUG=True

# Optional pace for model requests, shared across the configured keys
# --rpm
LLM_REQUESTS_PER_MINUTE=4
```

Set `LLM_REQUESTS_PER_MINUTE` in `.env` or the file supplied with
`--provider-api-keys-file` to space model requests within one agent process.
The next request waits for the configured interval after the previous attempt
ends. This applies across all configured keys, including retries. For example,
`LLM_REQUESTS_PER_MINUTE=4` adds a 15-second pause between attempts.




### MBPP MCP server

This server checks a Python solution against the assertions passed to
`run_tests(code, test_list)`. It runs the solution with Python 3.10.2 through
Pyodide, a Python interpreter compiled to WebAssembly, inside a Deno process.

Run these commands from the repository root:

```bash
# Install Python dependencies and the Pyodide runtime.
make install
```

`make install` uses `uv.lock` for Python packages and `package-lock.json` for
Pyodide, which npm stores in `node_modules/pyodide/`. Each test call starts a
fresh, permission-restricted Deno process that loads these local files and runs
the supplied code and assertions. MBPP does not use Docker. Downloads happen
during installation; test calls need no network access, model API keys or
benchmark datasets.


```bash
# To get list of available tools
uv run fastmcp list mcp_tools_mbpp.py

# Run stdio: the MCP client launches this command
uv run python mcp_tools_mbpp.py --sandbox-config src/sandbox_template.json

# Streamable HTTP: connect to http://127.0.0.1:8000/mcp
uv run python mcp_tools_mbpp.py --transport http \
  --sandbox-config src/sandbox_template.json
```

The required `run_tests(code, test_list)` call remains supported. An optional
`test_imports: list[str]` argument accepts the task's import statements. The server
runs those imports, then the solution, then each assertion in the same isolated
namespace. Imports follow the configured allowlist. Results are JSON strings with
`success` and `output`. The metadata resource `agent://mbpp/task` and the
`mbpp_solver` prompt are also available. `final_answer` belongs to the agent
sandbox.

For example, from the repository root:

```bash
uv run fastmcp call mcp_tools_mbpp.py run_tests \
  code='def similar_elements(a, b): return tuple(set(a) & set(b))' \
  test_list='["assert set(similar_elements((3, 4, 5, 6), (5, 7, 4, 10))) == {4, 5}"]'
```

The tool returns `{"success":true,"output":"All 1 tests passed."}`. FastMCP may
display this string inside its MCP response envelope. For task-supplied imports,
add an argument such as `test_imports='["import math"]'`; these are execution
inputs, not imports to run in the host process.

Missing Deno or Pyodide returns `success: false` with a setup error, a statement
that no code or tests ran, and a recovery command for the server's project
directory. A partial Pyodide installation lists missing files; restore it with
`make install`. Assertions, syntax errors and import errors include
the exception and stage (`<solution>`, `<test imports>` or `<test N>`).
Timeouts explicitly report partial output. Truncation is reported even when the
same call also times out; all output, including diagnostics, shares the byte
budget. The server does not install dependencies during tool calls.

Execution policy comes from `SandboxConfig`, loaded once at server startup.
The defaults are 30 seconds of candidate execution, 512 MiB for the whole Deno
process and 8192 UTF-8 output bytes. These values are not MCP tool arguments.
Imports follow `authorized_imports`; `allowed_directories` refers to a fresh,
in-memory Python filesystem with no host mounts. Deno denies network access,
subprocesses, host writes and native addons, and revokes bootstrap read/environment
permissions before running the candidate. Cancellation and timeouts kill and reap
the runtime process. Failed assertions, exceptions and early exits report failure.

MBPP uses restricted Python: reflection, private attribute access, dynamic
attribute helpers and Python-to-JavaScript access are blocked. Configuration
can narrow the supported standard-library exports; it cannot expose arbitrary
modules. See the sandbox contract for the exact restrictions.

The runtime supports Linux and macOS. Process RSS is sampled every 20 ms, including
startup, and execution terminates when the memory limit is exceeded. This is a
watchdog, not a kernel-enforced hard memory ceiling; short allocation spikes may
exceed the limit between samples. V8 heap and WebAssembly memory have additional
caps. Runtime startup has a separate 30-second watchdog; the configured execution
time begins when the runtime is ready. Output is bounded even on failure or
truncation.

See the [sandbox contract](docs/mbpp-sandbox-contract.md) for configuration fields,
request/result models and the sandbox integration handoff. The interactive sandbox
CLI and agent loop still need their own integration with this executor.

```bash
uv run make test
make lint
```

Tests require Deno and the installed npm assets; missing runtime dependencies fail
explicitly. CI installs the assets and runs the real executor and MCP transport
checks without Docker.

### SWE-bench MCP Server

```bash
# To get list of available tools
uv run fastmcp list mcp_tools_swebench.py
```

Set `TESTBED_PATH` to the repository to inspect and start the server with
no arguments:

```bash
TESTBED_PATH=/absolute/path/to/repo uv run python mcp_tools_swebench.py
```

File tools, `run_command`, and `get_patch` use that checkout.
`run_tests` needs a container. Read the task JSON and call
`start_task(docker_image, eval_script)` through the MCP client using those
two fields. Pull the image before calling `start_task`.

Docker keeps a private `/testbed` copy, shared config limits, and no network.
See [the SWE-bench server notes](docs/swebench-server.md).
Test runs preserve installed dependencies in a temporary container image,
then remove that image and the evaluation workspace.
`run_tests` returns script logs/exit code, not a benchmark verdict.
Run `make test-docker` for real container, patch and cleanup checks.


## Resources
- MBPP (Mostly Basic Python Problems) benchmark:
	- https://mcpbr.org/mbpp
	- https://github.com/google-research/google-research/tree/master/mbpp
	- https://huggingface.co/datasets/google-research-datasets/mbpp
- SWE-bench https://www.swebench.com/original.html

- Model Context Protocol Python SDK documentation: https://modelcontextprotocol.github.io/python-sdk/
- MCP Server/Client architecture https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture 
- OpenAI-compatible chat completions API documentation: https://platform.openai.com/docs/api-reference/chat

### LLM API Providers:
- Openrouter: https://openrouter.ai
- Groq:  https://console.groq.com/docs/


### AI Usage

Tools Used: ChatGPT (GPT-5, GPT-6), Gemini 2.5 and 3.0

AI assisted with architecture discussions, README structure, CI configuration,
MBPP MCP/runtime implementation and tests. Changes were reviewed and exercised
with automated checks; the moulinette was not modified.

## License

This project was created as part of the 42 curriculum.

It is intended for educational purposes.


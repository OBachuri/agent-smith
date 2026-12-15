# Connect the MCP servers

Run `make install` from the checkout root. The [sandbox](sandbox.md) uses
Landlock and seccomp on Linux x86-64 and Seatbelt on macOS, including
Apple silicon (ARM64).

Run `uv run sandbox --help` to see the connection options.

![Ghostty showing the sandbox CLI with the template path, stdio and server options](sandbox-help.png)

## 1. Start SWE-bench

On the machine running MCP, start Docker Desktop or Docker Engine.
Replace `IMAGE_FROM_TASK` with `docker_image` from the task JSON.

```bash
docker info
docker pull IMAGE_FROM_TASK
uv run sandbox src/sandbox_template.json \
  --mcp-stdio "uv run python mcp_tools_swebench.py --sandbox-config src/sandbox_template.json"
```

The SWE-bench agent handles setup before the first model turn. For a manual
session, replace the placeholders with the task values. End each Python
submission with `<<<END_COMMAND>>>` on a separate line.

```python
print(agent_smith_swebench_start_task(docker_image="IMAGE_FROM_TASK", eval_script="SCRIPT_FROM_TASK"))
```

Wait for successful setup. MCP creates the container. Keep the same connection
for the entire task. Then use `read_file`, `edit_file`, `run_command`, `run_tests`
and `get_patch`. Print tool results for model observations.

## 2. Connect MBPP

Use the same sandbox command with `mcp_tools_mbpp.py`. Pass the candidate source
and the task's `test_list` and `test_imports` to `run_tests`.

```python
print(run_tests(code="def add(a, b): return a + b",
                test_list=["assert add(2, 3) == 5"], test_imports=[]))
```

## 3. Read results and finish

The sandbox unwraps FastMCP's `result` field before returning it to Python.
Parse MBPP test JSON and check `success`. For SWE-bench, inspect test logs,
`exit_code`, `timed_out` and `truncated`. Pass the complete patch to `final_answer`.

```python
final_answer(get_patch())
```

For MBPP, finish with `final_answer(solution_code)`. Save the solution before
closing the connection. Allow enough client wait time for Docker and test calls.
The agent's `SandboxClient.run_tool` defaults to 30 seconds.
The SWE-bench agent allows 777 seconds for initial Docker setup.

[Runnable tests and expected output](usage.md)

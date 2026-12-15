# SWE-bench MCP server

To launch the server with its default settings from the repository root, run

```bash
uv run sandbox --mcp-stdio "python mcp_tools_swebench.py"
```

`TESTBED_PATH` is the host repository root for that process. Repository tools,
`run_command`, and `get_patch` use it when no container is running. `run_command`
treats the default workdir `/testbed` as that checkout. `run_tests` needs an
eval script, so it reports that no task has been started.

Read `docker_image` and `eval_script` from the task JSON, then call
`agent_smith_swebench_start_task(docker_image, eval_script)` through the connected MCP client.
The sandbox hides the setup call from the model manual only when both the
name and the `agent-smith/internal` flag match. Third-party tools called
`start_task` remain visible. Keep setup and tool calls on the same connection.

The setup call closes any current container and starts a new one from those two fields.
Missing images are pulled before startup; the agent allows 777 seconds for
this first call. Sandbox replies are read as complete JSON lines.

`list_files(directory=".")` lists the task root. `search_code` searches literal
text by default; use `use_regex=True` explicitly for regular expressions.

Inside the container the repository stays at `/testbed`, with no network and a
128-process limit. `run_tests` runs `eval_script` in a disposable copy and
returns logs plus an exit code. `get_patch` builds a `git -c core.fileMode=false`
diff, including new files. SIGTERM still runs container cleanup, including after
a task switch.

## Agent CLI options

To see the options for the SWE-bench agent, run

```bash
uv run python -m agent_swebench --help
```

SWE-bench defaults to 30 iterations, a 900-second timeout, 300,000 input
tokens and 10,000 output tokens.

The screenshot below shows **MBPP** help. Both agents accept the
[same flags](../README.md#cli-options), but their default limits differ.

[![MBPP help output showing the shared agent flags and MBPP defaults in Ghostty](mbpp-options.png)](mbpp-options.png)

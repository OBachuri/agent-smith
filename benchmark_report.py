#!/usr/bin/env python3
"""
Aggregate Agent Smith SWE-bench SolutionOutput JSON files.

Usage:
    python benchmark_report.py ./results --out ./benchmark_report

Outputs:
    task_metrics.csv       One row per JSON result
    model_metrics.csv      Intermediary metrics grouped by model
    provider_metrics.csv   Reliability/latency grouped by API provider
    report.md              Human-readable Markdown tables

The event and test-pass detectors are intentionally configurable because
sandbox output formats differ between agents and test environments.

Author: OpenAI ChatGPT (GPT-6)
Created with assistance from the Agent Smith project owner.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


DEFAULT_TEST_PASS_REGEX = (
    r"(?im)(?:"
    r"\b\d+\s+passed\b|"
    r"\btests?\s+passed\b|"
    r"\ball\s+tests?\s+(?:passed|pass)\b|"
    r"\bOK\s*\(\d+\s+tests?\)|"
    r"\bno\s+tests?\s+failed\b"
    r")"
)


def as_int(value: Any, default: int = 0) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return default


def as_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value or 0.0)
    except (TypeError, ValueError):
        return default


def provider_from_url(url: str) -> str:
    if not url:
        return "unknown"
    host = urlparse(url).hostname or url
    host = host.lower()
    # Group common API subdomains under their provider's root domain.
    known = {
        "openrouter.ai": "OpenRouter",
        "api.groq.com": "Groq",
        "generativelanguage.googleapis.com": "Google Gemini",
        "api.openai.com": "OpenAI",
        "api.deepseek.com": "DeepSeek",
        "api.cerebras.ai": "Cerebras",
        "api.together.xyz": "Together AI",
        "api.mistral.ai": "Mistral",
    }
    if host in known:
        return known[host]
    if host.endswith(".ollama.com") or host in {"localhost", "127.0.0.1"}:
        return "Ollama / local"
    # Use the registrable-looking last two labels as a useful fallback.
    parts = host.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def has_function_call(text: str, function_name: str) -> bool:
    """Recognize Python-style calls such as
       read_file(path=...) or final_answer(...)."""
    return bool(re.search(
        rf"(?<![\w.]){re.escape(function_name)}\s*\(",
        text or ""
    ))


def step_text(step: dict[str, Any]) -> str:
    # Search both model output and code actually submitted to the sandbox.
    return "\n".join(str(step.get(k) or "") for k in (
        "llm_output", "sandbox_input", "sandbox_output"
    ))


def first_step(steps: list[dict[str, Any]], function_name: str) -> int | None:
    for step in steps:
        if has_function_call(step_text(step), function_name):
            return as_int(step.get("step"))
    return None


def last_step(steps: list[dict[str, Any]], function_name: str) -> int | None:
    found = [
        as_int(step.get("step"))
        for step in steps
        if has_function_call(step_text(step), function_name)
    ]
    return max(found) if found else None


def first_test_pass_step(
    steps: list[dict[str, Any]], test_pass_pattern: re.Pattern[str]
) -> int | None:
    for step in steps:
        output = str(step.get("sandbox_output") or "")
        if test_pass_pattern.search(output):
            return as_int(step.get("step"))
    return None


def mean_or_none(values: list[float]) -> float | None:
    return statistics.mean(values) if values else None


def fmt(value: Any, digits: int = 2) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def load_result(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    # Also accept a wrapper such as {"result": {...}}.
    if isinstance(data, dict) and isinstance(data.get("result"), dict):
        data = data["result"]
    if not isinstance(data, dict):
        raise ValueError("JSON root must be an object")
    return data


def analyze_file(
    path: Path,
    test_pass_pattern: re.Pattern[str],
) -> dict[str, Any]:
    data = load_result(path)
    steps = data.get("steps") or []
    if not isinstance(steps, list):
        steps = []

    model_names = [
        str(s.get("model_name") or "").strip()
        for s in steps if isinstance(s, dict)
    ]
    model = next((m for m in model_names if m), "unknown")

    api_urls = [
        str(s.get("api_url") or "").strip()
        for s in steps if isinstance(s, dict)
    ]
    api_url = next((u for u in api_urls if u), "")
    providers = {
        provider_from_url(u) for u in api_urls if u
    }
    provider = next(iter(providers)) if len(providers) == 1 else (
        "mixed" if providers else "unknown"
    )

    valid_steps = [s for s in steps if isinstance(s, dict)]
    first_read = first_step(valid_steps, "read_file")
    first_edit = first_step(valid_steps, "edit_file")
    first_tests = first_step(valid_steps, "run_tests")
    last_tests = last_step(valid_steps, "run_tests")
    last_final = last_step(valid_steps, "final_answer")
    first_pass = first_test_pass_step(valid_steps, test_pass_pattern)

    # Gap is measured in agent-step numbers, not elapsed seconds.
    # Negative values are retained if final_answer appears before test pass.
    gap = (
        abs(last_final - last_tests)
        if last_final is not None and last_tests is not None
        else None
    )

    response_times = [
        as_float(s.get("request_time_ms")) / 1000.0
        for s in valid_steps
        if s.get("request_time_ms") is not None
    ]
    retries = [as_float(s.get("retries")) for s in valid_steps]
    total_requests = as_int(data.get("total_requests"))

    return {
        "file": path.name,
        "task_id": data.get("task_id", ""),
        "benchmark": data.get("benchmark", ""),
        "model": model,
        "provider": provider,
        "api_url": api_url,
        "success": bool(data.get("success", False)),
        "iterations": as_int(data.get("iterations")),
        "total_requests": total_requests,
        "total_input_tokens": as_int(data.get("total_input_tokens")),
        "total_output_tokens": as_int(data.get("total_output_tokens")),
        "total_time_seconds": as_float(data.get("total_time_seconds")),
        "first_read_file_step": first_read,
        "first_edit_file_step": first_edit,
        "first_run_tests_step": first_tests,
        "first_tests_pass_step": first_pass,
        "last_run_tests_step": last_tests,
        "last_final_answer_step": last_final,
        "tests_pass_to_final_answer_gap": gap,
        "avg_response_time_per_step_sec": mean_or_none(response_times),
        "avg_retries_per_step": mean_or_none(retries),
        "sum_step_retries": sum(retries),
        "error": str(data.get("error") or ""),
        "step_count": len(valid_steps),
    }


def aggregate_by_model(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[row["model"]].append(row)

    output = []
    for model, items in sorted(groups.items()):
        def avg(field: str) -> float | None:
            vals = [float(x[field]) for x in items if x[field] is not None]
            return mean_or_none(vals)

        output.append({
            "model": model,
            "tasks": len(items),
            "first_read_file_step_avg": avg("first_read_file_step"),
            "first_edit_file_step_avg": avg("first_edit_file_step"),
            "first_run_tests_step_avg": avg("first_run_tests_step"),
            "last_final_answer_step_avg": avg("last_final_answer_step"),
            "tests_pass_to_final_answer_gap_avg": avg(
                "tests_pass_to_final_answer_gap"),
            "pass_percent": 100.0 * sum(
                x["success"] for x in items) / len(items),
            "avg_response_time_per_request_sec": avg(
                "avg_response_time_per_step_sec"),
            "avg_retries_needed": avg(
                "avg_retries_per_step"),
        })
    return output


def aggregate_by_provider(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[row["provider"]].append(row)

    output = []
    for provider, items in sorted(groups.items()):
        request_times = [
            float(x["avg_response_time_per_step_sec"])
            for x in items if x["avg_response_time_per_step_sec"] is not None
        ]
        retry_values = [
            float(x["avg_retries_per_step"])
            for x in items if x["avg_retries_per_step"] is not None
        ]
        errors = [x for x in items if x["error"]]
        error_examples = list(dict.fromkeys(x["error"] for x in errors))
        output.append({
            "provider": provider,
            "runs": len(items),
            "avg_response_time_per_request_sec": mean_or_none(request_times),
            "avg_retries_needed": mean_or_none(retry_values),
            "runs_with_error_field": len(errors),
            "observed_availability_limitations": (
                f"{len(errors)}/{len(items)} runs have a non-empty error field"
                + (": " + " | ".join(
                    error_examples[:3]) if error_examples else "")
            ),
        })
    return output


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def markdown_table(headers: list[str], rows: list[list[Any]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(str(v) for v in row) + " |" for row in rows)
    return "\n".join(lines)


def write_markdown(
    path: Path,
    model_rows: list[dict[str, Any]],
    provider_rows: list[dict[str, Any]],
) -> None:
    model_table = markdown_table(
        [
            "Model", "First read_file step", "First edit_file step",
            "First run_tests() step", "Last final_answer() step",
            "Tests-pass → final_answer gap", "Pass %", "Avg response sec",
            "Avg retries",
        ],
        [[
            x["model"],
            fmt(x["first_read_file_step_avg"]),
            fmt(x["first_edit_file_step_avg"]),
            fmt(x["first_run_tests_step_avg"]),
            fmt(x["last_final_answer_step_avg"]),
            fmt(x["tests_pass_to_final_answer_gap_avg"]),
            fmt(x["pass_percent"]) + "% (from " + fmt(x["tasks"]) + ")",
            fmt(x["avg_response_time_per_request_sec"]),
            fmt(x["avg_retries_needed"]),
        ] for x in model_rows],
    )

    provider_table = markdown_table(
        [
            "Provider", "Runs", "Average response sec",
            "Average retries", "Observed availability / limitations",
        ],
        [[
            x["provider"], x["runs"],
            fmt(x["avg_response_time_per_request_sec"]),
            fmt(x["avg_retries_needed"]),
            x["observed_availability_limitations"].replace("|", "/"),
        ] for x in provider_rows],
    )

    content = f"""# Agent Smith benchmark report

## 1. Intermediary metrics

{model_table}

## 2. Provider reliability

{provider_table}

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
"""
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input_dir", type=Path,
                        default=Path("benchmark"),
                        help="Directory containing JSON result files")
    parser.add_argument("--out", type=Path,
                        default=Path("benchmark_report"))
    parser.add_argument("--recursive", action="store_true",
                        default=True,
                        help="Search subdirectories recursively")
    parser.add_argument(
        "--test-pass-regex",
        default=DEFAULT_TEST_PASS_REGEX,
        help="Regex used to identify a passing test run in sandbox_output",
    )
    args = parser.parse_args()

    if not args.input_dir.is_dir():
        parser.error(f"Input directory does not exist: {args.input_dir}")

    test_pass_pattern = re.compile(args.test_pass_regex)
    files = sorted(
        args.input_dir.rglob("*.json") if args.recursive
        else args.input_dir.glob("*.json")
    )
    args.out.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, Any]] = []
    failures: list[str] = []
    for file_path in files:
        try:
            rows.append(analyze_file(file_path, test_pass_pattern))
        except Exception as exc:
            failures.append(f"{file_path}: {exc}")

    model_rows = aggregate_by_model(rows)
    provider_rows = aggregate_by_provider(rows)

    write_csv(args.out / "task_metrics.csv", rows)
    write_csv(args.out / "model_metrics.csv", model_rows)
    write_csv(args.out / "provider_metrics.csv", provider_rows)
    write_markdown(args.out / "report.md", model_rows, provider_rows)

    print(f"Processed {len(rows)} JSON files.")
    print(f"Output directory: {args.out.resolve()}")
    print("Created: task_metrics.csv, model_metrics.csv,"
          " provider_metrics.csv, report.md")
    if failures:
        print(f"\nSkipped {len(failures)} file(s):")
        for failure in failures:
            print(" -", failure)


if __name__ == "__main__":
    main()

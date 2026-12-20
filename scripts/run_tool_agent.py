# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the tool-loop topology with a local Ollama model and prints what the model did.

Usage, with Ollama running and the model pulled:
    uv run python scripts/run_tool_agent.py --task "Write the word hello to {workdir}/out.txt."
    uv run python scripts/run_tool_agent.py --read-only --task "List the files in {workdir}."

--task        the task in plain English; {workdir} becomes the working folder (required)
--model       an Ollama model (default qwen2.5-coder:7b)
--workdir     the folder the agent works in (default a new temporary folder)
--max-steps   the most tool calls (default 6)
--max-tokens  the most tokens per model call (default 0: 32768 for a local model, no limit for an
              Ollama cloud model)
--read-only   leaves out the tools that edit, write and run commands
--think       turns on the model's thinking mode
--timeout     seconds allowed per model call (default 300)

Without --read-only the tools edit files and run shell commands on this machine, and nothing asks
first, so --workdir should name a scratch folder. The run record is written to <workdir>/record.
docs/tool-loop/tool-loop-agent.md is the guide.
"""

from __future__ import annotations

import argparse
import asyncio
import tempfile
from pathlib import Path

from msgspec import convert

from example_topologies.tool_loop import FinalAnswer, ToolCall, ToolLoop, ToolResult
from example_topologies.tool_loop.model_step import model_step
from substrate import RunResult, RunStatus, read_record
from substrate_language_models.ollama.responder import OllamaResponder
from substrate_tools.background_tasks import TaskTable
from substrate_tools.suite import file_and_shell_suite
from substrate_tools.tool import Tool

READ_ONLY_TOOLS = {"read_file", "list_dir", "glob", "grep", "web_fetch"}
TOLD_EVENTS = {
    event_type.__name__: event_type for event_type in (ToolCall, ToolResult, FinalAnswer)
}


def workspace_suite(root: Path) -> dict[str, Tool]:
    return file_and_shell_suite(
        root,
        owner=str(root.resolve()),
        tasks=TaskTable(root / "tasks"),
        environment_exclusions=frozenset(),
    )


def read_only_suite(root: Path) -> dict[str, Tool]:
    return {name: tool for name, tool in workspace_suite(root).items() if name in READ_ONLY_TOOLS}


async def _run_loop(
    arguments: argparse.Namespace, suite: dict[str, Tool], task: str, record: Path
) -> RunResult:
    model = OllamaResponder(
        arguments.model,
        max_tokens=arguments.max_tokens,
        think=arguments.think,
        timeout=arguments.timeout,
    )
    loop = ToolLoop(
        model_step=model_step(model, suite, task),
        tools=suite,
        deterministic=False,
        max_steps=arguments.max_steps,
    )
    return await loop.run(record)


def _told(event: ToolCall | ToolResult | FinalAnswer) -> str:
    if isinstance(event, ToolCall):
        return f"  → ToolCall  {event.tool}({event.args})"
    if isinstance(event, ToolResult):
        said = str(event.output)[:100] if event.ok else event.error
        return f"  ← ToolResult ok={event.ok} {said}"
    return f"  ✓ FinalAnswer: {event.text[:200]}"


def _print_events(record: Path) -> None:
    for frame in read_record(record, resolve_blobs=True):
        if event_type := TOLD_EVENTS.get(frame["kind"]):
            print(_told(convert(frame["payload"], event_type)))


def _run(arguments: argparse.Namespace) -> int:
    workdir = Path(arguments.workdir or tempfile.mkdtemp(prefix="agent-"))
    workdir.mkdir(parents=True, exist_ok=True)
    record = workdir / "record"
    task = arguments.task.replace("{workdir}", str(workdir))
    suite = read_only_suite(workdir) if arguments.read_only else workspace_suite(workdir)
    tools = "read-only" if arguments.read_only else "file-and-shell"
    print(f"model={arguments.model}  workdir={workdir}  tools={tools}")
    print(f"task: {task}\n")

    result = asyncio.run(_run_loop(arguments, suite, task, record))

    print(f"status: {result.status}")
    _print_events(record)
    print(f"\nfull replayable record: {record}")
    print("view it: uv run python ../substrate-ui/server.py --port 8799  →  http://127.0.0.1:8799/")
    return 0 if result.status == RunStatus.FINALISED else 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run a local LLM as a tool-using agent on Substrate."
    )
    parser.add_argument(
        "--task", required=True, help="the plain-English task; {workdir} is substituted"
    )
    parser.add_argument(
        "--model", default="qwen2.5-coder:7b", help="an Ollama model (default: qwen2.5-coder:7b)"
    )
    parser.add_argument(
        "--workdir", default=None, help="scratch dir the agent may use (default: a temp dir)"
    )
    parser.add_argument("--max-steps", type=int, default=6, help="tool-call budget (default: 6)")
    parser.add_argument(
        "--max-tokens", type=int, default=0, help="per model call; 0 = no cap (default)"
    )
    parser.add_argument(
        "--read-only", action="store_true", help="inspect-only suite (no edit/write/bash)"
    )
    parser.add_argument(
        "--think",
        action="store_true",
        help="enable the model's thinking mode (for reasoning models)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=300.0,
        help="per model-call timeout in seconds (raise for slow local reasoning models)",
    )
    return _run(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())

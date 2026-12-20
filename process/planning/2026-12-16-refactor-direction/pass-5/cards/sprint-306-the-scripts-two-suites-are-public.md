---
id: 306
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 306 — the script's two suites are public

## scope

`scripts/run_tool_agent.py` offers `workspace_suite` and `read_only_suite` by public names, reads the events of the loop by their types, and tells each in one function. Its test imports the script and checks each suite in a test of its own.

## prerequisites

- 014, 061 (change its imports)
- 178 (makes `ToolLoop`, and renames the function in this file)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/run_tool_agent.py`, as card 178 leaves it
- `tests/scripts/test_run_tool_agent.py`
- `example_topologies/tool_loop/events.py`, as card 178 leaves it
- `Dockerfile.arena`, which runs the script

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `--task`, `--model`, `--workdir`, `--max-steps`, `--max-tokens`, `--read-only`, `--think` and `--timeout` stay, with their defaults and help.
- The lines printed stay, and `FinalAnswer:` still stands before the answer, because `scripts/agent_arena.py` looks for it.
- The record is at `<workdir>/record`, and the script exits 0 when the run is finalised and 1 otherwise.

## artifact contract

### Files created

- none

### Files modified

- `scripts/run_tool_agent.py`
- `tests/scripts/test_run_tool_agent.py`

### Edits

**`scripts/run_tool_agent.py`**. The docstring, lines 1–22, stays. What follows it, to the line before `def main() -> int:`, becomes:

```python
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
TOLD_EVENTS = {event_type.__name__: event_type for event_type in (ToolCall, ToolResult, FinalAnswer)}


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


```

In `main`, `ap` becomes `parser` in its ten lines, by this command, and the last line calls `_run` itself:

```
perl -pi -e 's/\bap\b/parser/g; s/return asyncio\.run\(_run\(parser\.parse_args\(\)\)\)/return _run(parser.parse_args())/' scripts/run_tool_agent.py
```

**`tests/scripts/test_run_tool_agent.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the two tool suites of the script that the guide of the tool loop names."""

from scripts.run_tool_agent import read_only_suite, workspace_suite


def test_the_workspace_suite_reads_writes_and_runs_commands(tmp_path):
    assert {"bash", "write_file", "read_file"} <= workspace_suite(tmp_path).keys()


def test_the_read_only_suite_reads_and_changes_nothing(tmp_path):
    suite = read_only_suite(tmp_path)

    assert "read_file" in suite
    assert suite.keys().isdisjoint({"bash", "write_file", "edit_file"})
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format scripts/run_tool_agent.py tests/scripts/test_run_tool_agent.py`.

### Content assertions

- `sh -c '! grep -nE "\bap\b|runtime\.(execution|run_result)" scripts/run_tool_agent.py'`
- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 python scripts/run_tool_agent.py --help | grep -cE "^  --(task|model|workdir|max-steps|max-tokens|read-only|think|timeout)")" -eq 8'`
- The three events are told as before:

```
uv run --locked --extra dev --python 3.12 python -c '
from scripts.run_tool_agent import _told
from example_topologies.tool_loop import FinalAnswer, ToolCall, ToolResult
assert _told(ToolCall("1", "grep", ["a"], 0)).endswith("ToolCall  grep([" + chr(39) + "a" + chr(39) + "])")
assert _told(ToolResult("1", "grep", "x" * 200, 0)).endswith("ok=True " + "x" * 100)
assert _told(ToolResult("1", "grep", None, 0, ok=False, error="no file")).endswith("ok=False no file")
assert _told(FinalAnswer("done", 1)).endswith("FinalAnswer: done")
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/run_tool_agent.py tests/scripts/test_run_tool_agent.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904,SIM115,PT011 scripts/run_tool_agent.py tests/scripts/test_run_tool_agent.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/run_tool_agent.py tests/scripts/test_run_tool_agent.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/scripts/test_run_tool_agent.py` returns 0

## observation contract

None; the card changes no behavior. Where Docker runs, `docker run --rm substrate-arena --help` shows that the image still runs the script.

## rules

- 12: the Topology runs itself, and `RunStatus` and `read_record` come from the face of `substrate`.
- 14: the run, the telling of an event and the printing are apart.
- 16: an event is read as its type.
- 21: the test calls what the script's own `_run` calls, where it loaded the file by its path and reached for two private names. Its assertions are in the two tests, none less.

## done criteria

The test needs no private name of the script.

## notes

`scripts` is imported from the repository's root, as `tests/scripts/test_gen_topology_records.py` does: `pythonpath` of `pyproject.toml` holds it. The card that changes `scripts/agent_arena.py` (304) keeps its search for `FinalAnswer:`.

An output too large for the record's own line is now printed, where the old reading raised a `KeyError`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] A script and its test, one concept.

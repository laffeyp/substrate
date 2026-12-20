---
id: 073
status: pending
phase: 5
pass_kind: functional
---

# Sprint 073 — a runner runs the tools of one run

## scope

`src/substrate_tools/runner.py` defines `ToolRunner(tools)`, one for each run. Its `run(tool, arguments, call_id)` yields a `ToolOutput(chunk, offset, eof)` for each piece a running tool reports, and last one `ToolOutcome(output, ok, error)`. `tests/substrate_tools/test_runner.py` tests each refusal, the cap, the second write of one file, the order of the reports and the cancel.

## prerequisites

- 061 (makes the package; takes the line of `runner.py` out of the form's tree)
- 062, 064, 070 (type the parts it calls)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the table under "The packages that leave"
- `src/substrate/topologies/tool_loop/tool_runner.py`, the old form
- `src/substrate_tools/tool.py`, `tool_arguments.py` and `utils.py`, as cards 064, 070 and 062 leave them
- `src/substrate/topology/run_result.py`
- `src/substrate/utils.py`, `describe_error`

## signal contract

### Emits

- none; the runner knows no event

### Consumes

- the files under `context_files`

### Invariants

- `tool_runner.py` and everything that uses it stay as they are.
- Every refusal has the text it has in `tool_runner.py`, and the checks come in the same order.
- The module imports no topology of `substrate.topologies`, and no event.

## artifact contract

### Files created

- `src/substrate_tools/runner.py`
- `tests/substrate_tools/test_runner.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of a tree (checklist F4)

### Edits

**`FORM-substrate.md`**, in the tree `substrate_tools/` of "The packages that leave". Old:

```
  record_tools.py
  shell_tool.py
```

New:

```
  record_tools.py
  runner.py
  shell_tool.py
```

**`src/substrate_tools/runner.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the tools of one run: refuses a bad call, passes on what a tool reports, caps its output."""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncGenerator, Callable
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.encoding import canonical_bytes
from substrate.topology.run_result import CURRENT_RUNTIME, current_record_root
from substrate.utils import describe_error
from substrate_tools.tool import TOOL_NAME_READ_FILE, TOOL_NAME_WRITE_FILE, Tool, ToolContext
from substrate_tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    decode_arguments,
    required_parameters,
)
from substrate_tools.utils import resolve_path

_MAX_OUTPUT_BYTES = 48_000
_MARKER_BYTES = 200


class ToolOutput(Struct, frozen=True):
    chunk: str
    offset: int
    eof: bool


class ToolOutcome(Struct, frozen=True):
    output: Any
    ok: bool
    error: str


class _Write:
    def __init__(self, file: Path, path: str) -> None:
        self._file = file
        self._path = path

    @property
    def file(self) -> Path:
        return self._file

    @property
    def path(self) -> str:
        return self._path


class ToolRunner:
    def __init__(self, tools: dict[str, Tool]) -> None:
        self._tools = tools
        self._last_write: _Write | None = None

    async def run(
        self, tool: str, arguments: list[Any], call_id: str
    ) -> AsyncGenerator[ToolOutput | ToolOutcome, None]:
        last_write, self._last_write = self._last_write, None
        refusal = _refusal(tool, arguments, self._tools)
        if refusal is not None:
            yield _failed(refusal)
            return
        write = _write_of(tool, self._tools[tool], arguments)
        if write is not None and last_write is not None and write.file == last_write.file:
            self._last_write = last_write
            yield _failed(
                f"you already wrote {last_write.path} and have not run or read it — run it "
                "(bash) or read it to verify before writing it again"
            )
            return
        reports: asyncio.Queue[ToolOutput | None] = asyncio.Queue()
        cancel_hooks: list[Callable[[], None]] = []
        context = _context(call_id, reports, cancel_hooks)
        work = asyncio.create_task(
            asyncio.to_thread(_capped_output, tool, self._tools[tool], arguments, context)
        )
        work.add_done_callback(lambda _: reports.put_nowait(None))
        try:
            while (report := await reports.get()) is not None:
                yield report
        finally:
            if not work.done():
                await _cancel(work, cancel_hooks)
        outcome = await _outcome(work)
        if outcome.ok:
            self._last_write = write
        yield outcome


def _failed(error: str) -> ToolOutcome:
    return ToolOutcome(output="", ok=False, error=error)


def _refusal(tool: str, arguments: list[Any], tools: dict[str, Tool]) -> str | None:
    if tool not in tools:
        return f"unknown tool '{tool}'"
    if (
        len(arguments) == 1
        and isinstance(arguments[0], dict)
        and ARGUMENT_ERROR_KEY in arguments[0]
    ):
        return str(arguments[0][ARGUMENT_ERROR_KEY])
    missing = required_parameters(tool, tools)[len(arguments) :]
    if missing:
        return f"{tool}: missing required argument(s): {', '.join(missing)}"
    return None


def _write_of(tool: str, entry: Tool, arguments: list[Any]) -> _Write | None:
    if tool != TOOL_NAME_WRITE_FILE or not arguments:
        return None
    path = str(arguments[0])
    return _Write(Path(os.path.abspath(resolve_path(entry.workspace or Path(), path))), path)


def _context(
    call_id: str,
    reports: asyncio.Queue[ToolOutput | None],
    cancel_hooks: list[Callable[[], None]],
) -> ToolContext:
    loop = asyncio.get_running_loop()

    def report_progress(chunk: str, *, offset: int, eof: bool) -> None:
        report = ToolOutput(chunk=chunk, offset=offset, eof=eof)
        loop.call_soon_threadsafe(reports.put_nowait, report)

    record_root = current_record_root()
    return ToolContext(
        runtime=CURRENT_RUNTIME.get(),
        record_root=str(record_root) if record_root is not None else None,
        call_id=call_id,
        report_progress=report_progress,
        on_cancel=cancel_hooks.append,
    )


def _capped_output(tool: str, entry: Tool, arguments: list[Any], context: ToolContext) -> object:
    output = entry.run(decode_arguments(entry, arguments), context)
    size = len(canonical_bytes(output))
    if size <= _MAX_OUTPUT_BYTES:
        return output
    if tool == TOOL_NAME_READ_FILE and isinstance(output, str) and arguments:
        return _first_lines(output, arguments[0])
    return f"[{tool} output was {size} bytes — too large to inline; narrow the request]"


def _first_lines(numbered: str, path: object) -> str:
    lines = numbered.split("\n")
    room = _MAX_OUTPUT_BYTES - _MARKER_BYTES
    kept: list[str] = []
    for line in lines:
        room -= len(canonical_bytes(line))
        if room < 0:
            break
        kept.append(line)
    last_number = kept[-1].split("\t", 1)[0] if kept else ""
    following = int(last_number) + 1 if last_number.isdigit() else 1
    marker = (
        f"… {len(lines) - len(kept)} more line(s); "
        f"{TOOL_NAME_READ_FILE}({path!r}, {following}) for the rest"
    )
    return "\n".join([*kept, marker])


async def _outcome(work: asyncio.Task[object]) -> ToolOutcome:
    try:
        return ToolOutcome(output=await work, ok=True, error="")
    except Exception as error:  # noqa: BLE001 — whatever a tool raises is an answer for the model
        return _failed(describe_error(error))


async def _cancel(work: asyncio.Task[object], hooks: list[Callable[[], None]]) -> None:
    work.cancel()
    for hook in list(hooks):
        try:
            hook()
        except Exception:  # noqa: BLE001, S110 — a failed stop must not skip the rest
            pass
    await asyncio.gather(work, return_exceptions=True)
```

**`tests/substrate_tools/test_runner.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests a run's tool runner: its refusals, the cap, the reports in order, a cancel."""

import asyncio
import threading
from contextlib import aclosing

import pytest
from msgspec import Struct

from substrate import Initial, Producer, Topology, read_record
from substrate.encoding import canonical_bytes
from substrate_tools.background_tasks import TaskTable
from substrate_tools.calculator import CALCULATOR
from substrate_tools.runner import ToolOutcome, ToolOutput, ToolRunner
from substrate_tools.suite import file_and_shell_suite
from substrate_tools.tool import Tool
from substrate_tools.tool_arguments import parse_tool_call

CAP_BYTES = 48_000
WAIT_SECONDS = 10


def _tool(run):
    return {"probe": Tool("probe", "probe()", False, run)}


async def _pieces(runner, tool, arguments):
    return [piece async for piece in runner.run(tool, arguments, "c0")]


async def _outcome(runner, tool, arguments):
    return (await _pieces(runner, tool, arguments))[-1]


@pytest.fixture
def files(tmp_path):
    tasks = TaskTable(tmp_path / "bash")
    return ToolRunner(
        file_and_shell_suite(
            tmp_path, owner="test", tasks=tasks, environment_exclusions=frozenset()
        )
    )


async def test_the_answer_of_a_tool_is_its_outcome():
    assert await _pieces(ToolRunner(CALCULATOR), "add", [2, 3]) == [
        ToolOutcome(output=5, ok=True, error="")
    ]


async def test_a_tool_that_is_not_there_is_refused():
    assert await _pieces(ToolRunner(CALCULATOR), "divide", [1, 0]) == [
        ToolOutcome(output="", ok=False, error="unknown tool 'divide'")
    ]


async def test_a_call_with_an_unknown_argument_is_refused_with_its_reason():
    function = {"name": "add", "arguments": {"a": 1, "b": 2, "c": 3}}
    _, (tool, arguments) = parse_tool_call({"tool_calls": [{"function": function}]}, CALCULATOR)

    outcome = await _outcome(ToolRunner(CALCULATOR), tool, arguments)

    assert outcome == ToolOutcome("", False, "add: unknown argument(s) ['c']; it takes a, b")


async def test_a_call_without_a_required_argument_is_refused():
    outcome = await _outcome(ToolRunner(CALCULATOR), "add", [1])

    assert outcome == ToolOutcome("", False, "add: missing required argument(s): b")


async def test_an_error_of_a_tool_is_a_failed_outcome():
    outcome = await _outcome(ToolRunner(CALCULATOR), "add", ["x", 1])

    assert outcome == ToolOutcome(
        "", False, "ValueError: invalid literal for int() with base 10: 'x'"
    )


async def test_an_answer_that_cannot_be_recorded_is_a_failed_outcome():
    outcome = await _outcome(ToolRunner(_tool(lambda args, ctx: float("nan"))), "probe", [])

    assert not outcome.ok
    assert outcome.output == ""
    assert outcome.error


@pytest.mark.parametrize("second", ["a/main.py", "./a/../a/main.py", "{root}/a/main.py"])
async def test_a_second_write_of_one_file_is_refused_however_it_is_spelled(files, tmp_path, second):
    await _outcome(files, "write_file", ["a/main.py", "first"])

    outcome = await _outcome(files, "write_file", [second.format(root=tmp_path), "second"])

    assert outcome == ToolOutcome(
        "",
        False,
        "you already wrote a/main.py and have not run or read it — run it (bash) or read it to "
        "verify before writing it again",
    )
    assert (tmp_path / "a" / "main.py").read_text() == "first"


async def test_a_write_stays_refused_until_another_tool_has_run(files):
    outcomes = [await _outcome(files, "write_file", ["main.py", "x"]) for _ in range(3)]
    await _outcome(files, "read_file", ["main.py"])
    outcomes.append(await _outcome(files, "write_file", ["main.py", "x"]))

    assert [outcome.ok for outcome in outcomes] == [True, False, False, True]


async def test_the_same_name_in_two_folders_is_two_files(files):
    first = await _outcome(files, "write_file", ["a/main.py", "x"])
    second = await _outcome(files, "write_file", ["b/main.py", "x"])

    assert first.ok and second.ok


async def test_a_failed_write_is_not_the_last_write(files):
    paths = ["main.py", "bad\0name", "main.py"]

    outcomes = [await _outcome(files, "write_file", [path, "x"]) for path in paths]

    assert [outcome.ok for outcome in outcomes] == [True, False, True]


async def test_each_runner_keeps_its_own_last_write(tmp_path):
    tools = file_and_shell_suite(
        tmp_path, owner="test", tasks=TaskTable(tmp_path), environment_exclusions=frozenset()
    )

    outcomes = [await _outcome(ToolRunner(tools), "write_file", ["main.py", "x"]) for _ in range(2)]

    assert [outcome.ok for outcome in outcomes] == [True, True]


async def test_an_output_at_the_cap_is_whole():
    text = "x" * (CAP_BYTES - len(canonical_bytes("")))

    outcome = await _outcome(ToolRunner(_tool(lambda args, ctx: text)), "probe", [])

    assert outcome == ToolOutcome(text, True, "")


async def test_an_output_over_the_cap_is_replaced_by_its_size():
    outcome = await _outcome(ToolRunner(_tool(lambda args, ctx: "x" * CAP_BYTES)), "probe", [])

    assert outcome.output == (
        f"[probe output was {CAP_BYTES + 2} bytes — too large to inline; narrow the request]"
    )


@pytest.mark.parametrize("line", ["the quick brown fox " * 2, "\u6587" * 60, '"\\\t' * 30])
async def test_a_long_read_keeps_its_first_lines_and_says_where_to_go_on(files, tmp_path, line):
    (tmp_path / "long.txt").write_text(f"{line}\n" * 1500, encoding="utf-8")

    outcome = await _outcome(files, "read_file", ["long.txt"])

    *kept, marker = outcome.output.split("\n")
    assert kept[0] == f"1\t{line}"
    assert marker == (
        f"… {1500 - len(kept)} more line(s); read_file('long.txt', {len(kept) + 1}) for the rest"
    )
    assert len(canonical_bytes(outcome.output)) <= CAP_BYTES


async def test_the_reports_come_in_order_and_the_outcome_last():
    def count(args, ctx):
        for number in range(200):
            ctx.report_progress(str(number), offset=number, eof=number == 199)
        return "counted"

    pieces = await _pieces(ToolRunner(_tool(count)), "probe", [])

    assert pieces == [
        *(ToolOutput(str(number), number, number == 199) for number in range(200)),
        ToolOutcome("counted", True, ""),
    ]


async def test_a_report_comes_while_the_tool_still_runs():
    heard = threading.Event()

    def wait_to_be_heard(args, ctx):
        ctx.report_progress("working", offset=0, eof=False)
        return heard.wait(WAIT_SECONDS)

    pieces = []
    async for piece in ToolRunner(_tool(wait_to_be_heard)).run("probe", [], "c0"):
        pieces.append(piece)
        heard.set()

    assert pieces == [ToolOutput("working", 0, False), ToolOutcome(True, True, "")]


async def test_the_lines_of_bash_come_before_its_outcome(files):
    *reports, outcome = await _pieces(files, "bash", ["echo one; echo two; printf three"])

    assert reports == [
        ToolOutput("one\n", 0, False),
        ToolOutput("two\n", 4, False),
        ToolOutput("three", 8, True),
    ]
    assert outcome.output["stdout"] == "one\ntwo\nthree"


class _Waiting:
    def __init__(self):
        self.stopped = threading.Event()
        self.hooks_run = []

    def run(self, args, ctx):
        ctx.on_cancel(self._fail)
        ctx.on_cancel(self._stop)
        ctx.report_progress("started", offset=0, eof=False)
        self.stopped.wait(WAIT_SECONDS)

    def _fail(self):
        self.hooks_run.append("fail")
        raise RuntimeError("cannot stop")

    def _stop(self):
        self.hooks_run.append("stop")
        self.stopped.set()


async def test_a_cancel_runs_every_hook_and_is_passed_on():
    tool, has_started = _Waiting(), asyncio.Event()

    async def consume():
        async for _ in ToolRunner(_tool(tool.run)).run("probe", [], "c0"):
            has_started.set()

    consumer = asyncio.create_task(consume())
    await has_started.wait()
    consumer.cancel()

    with pytest.raises(asyncio.CancelledError):
        await consumer
    assert tool.hooks_run == ["fail", "stop"]


async def test_a_call_that_is_closed_early_stops_its_tool():
    tool = _Waiting()

    async with aclosing(ToolRunner(_tool(tool.run)).run("probe", [], "c0")) as pieces:
        async for _ in pieces:
            break

    assert tool.hooks_run == ["fail", "stop"]


async def test_the_hooks_of_a_tool_that_has_ended_are_not_run():
    hooks_run = []

    def register(args, ctx):
        ctx.on_cancel(lambda: hooks_run.append("stop"))

    await _pieces(ToolRunner(_tool(register)), "probe", [])

    assert hooks_run == []


async def test_a_tool_is_told_of_its_call_and_of_no_record_outside_a_run():
    def tell(args, ctx):
        return [ctx.call_id, ctx.record_root, ctx.runtime is None]

    outcome = await _outcome(ToolRunner(_tool(tell)), "probe", [])

    assert outcome.output == ["c0", None, True]


class Told(Struct, frozen=True):
    record_root: str
    has_runtime: bool


async def test_a_tool_is_told_of_the_run_it_is_in(tmp_path):
    def tell(args, ctx):
        return [ctx.record_root, ctx.runtime is not None]

    async def ask(given):
        outcome = await _outcome(ToolRunner(_tool(tell)), "probe", [])
        yield Told(*outcome.output)

    asker = Producer(ask, (Told,))
    await Topology(producers=(asker,), initial=(Initial(asker, None),)).run(tmp_path)

    (told,) = [frame["payload"] for frame in read_record(tmp_path) if frame["kind"] == "Told"]
    assert told == {"record_root": str(tmp_path), "has_runtime": True}
```

### Content assertions

- `sh -c '! grep -n "NamedTuple" src/substrate_tools/runner.py'`
- `sh -c '! grep -nE "topologies|ToolProgress|ToolResult|inject_event" src/substrate_tools/runner.py'`
- `uv run --locked --extra dev --python 3.12 python -c 'import inspect; from substrate_tools.runner import ToolOutcome, ToolOutput, ToolRunner; assert list(inspect.signature(ToolRunner.run).parameters) == ["self", "tool", "arguments", "call_id"]; assert ToolOutput.__struct_fields__ == ("chunk", "offset", "eof"); assert ToolOutcome.__struct_fields__ == ("output", "ok", "error")'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/runner.py tests/substrate_tools/test_runner.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 src/substrate_tools/runner.py tests/substrate_tools/test_runner.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/runner.py tests/substrate_tools/test_runner.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_runner.py tests/test_structure.py` returns 0

## observation contract

The tests run real tools: files are written and read, `bash` reports its lines, and a tool that waits is stopped by a cancel and by an early close. One test runs a Topology and reads from its record what the tool was told.

## rules

- 12: `required_parameters`, `decode_arguments`, `resolve_path`, `canonical_bytes` and `describe_error` do what they do for the old form.
- 15: the file last written is the state of a run, held by the class that refuses the second write. The old form kept it in a dict shared by two functions.
- 16: the outcome and the reports have types; the call has parameters in place of a dict of unknown keys.
- 19: whatever a tool raises is told to the model; the line says so. A hook that fails does not keep the next from running.
- 20: `run` starts the work and waits for it, or cancels it and waits for that. The thread hands its reports to the loop, and only the loop touches the queue.
- 21: the tests use `ToolRunner` as its callers do.

## done criteria

A caller gets from `ToolRunner` everything `tool_runner` gave it, but for the events, which it builds itself.

## notes

Build correction (E5, 2026-12-20): `_Write` shows its constructor under rule 15 and keeps its fields read-only. The repeated-write guard compares `write.file` with `last_write.file`, not the containers; no caller uses tuple operations. If the earlier version of this card is already built, apply only this class replacement and remove `NamedTuple` from its typing import, preserve later edits and tests, and run this card's assertions and commands before committing the correction.

The runner is not told the step of a call. The old form put it on the events it built; the caller builds them now, and has the step.

`runner.py` stands beside `tool_runner.py` until its two callers have moved: the session in the group `session-events`, and the tool loop in `example-topologies`, which removes the old module. The deck lists what each must do.

`substrate.topology.run_result` is the core's, and tells which run the calling code is in. The topologies the tools may not import are those of `substrate.topologies`.

A thread cannot be ended from outside. A cancel ends the wait for it and runs the hooks, and the tool's own hook ends the tool, as before.

The size of an answer is measured in the tool's thread, where the loop measured it before, so a large answer does not hold up the loop.

A probe of this shape in the writer's scratch folder gave a thousand reports in order in each of thirty runs, ran both hooks on a cancel and on an early close, and left no task behind.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files and a line of the form, one concept.

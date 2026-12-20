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

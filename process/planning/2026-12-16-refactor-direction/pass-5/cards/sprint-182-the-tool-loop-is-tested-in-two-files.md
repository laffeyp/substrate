---
id: 182
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 182 — the tool loop is tested with the calculator and with real tools

## scope

`tests/example_topologies/tool_loop/test_topology.py` tests the loop with the calculator, and `test_real_tools.py` tests it with the file and shell tools. The five older files become these two, and `tests/support/tool_loop.py` goes. The test of the oracles in `research/`, which took its loop from there, builds it from `ToolLoop`.

## prerequisites

- 1142, 181 (take the model's step and the tools' own tests out of the older files)
- 013 (changes an import of `test_assay_oracle.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `example_topologies/tool_loop/`, its modules
- `tests/example_topologies/tool_loop/test_topology.py`, `test_tool_loop.py`, `test_tool_loop_declared.py`, `test_tool_context.py`, `test_tool_output_caps.py` and `test_tool_progress.py`
- `tests/support/tool_loop.py`, `tool_argument_suite.py`, `host_tools.py`, `recorded_events.py` and `trigger_firings.py`
- `research/tests/assay/test_assay_oracle.py`, as card 013 leaves it

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the old tests check is still checked; the notes say where.

## artifact contract

### Files created

- `tests/example_topologies/tool_loop/test_real_tools.py`, by `git mv` from `test_tool_loop.py`

### Files modified

- `tests/example_topologies/tool_loop/test_topology.py`
- `research/tests/assay/test_assay_oracle.py`, an import and two calls
- removed: `test_tool_loop_declared.py`, `test_tool_context.py`, `test_tool_output_caps.py` and `test_tool_progress.py` of the same folder, and `tests/support/tool_loop.py`

### Edits

```
git mv tests/example_topologies/tool_loop/test_tool_loop.py tests/example_topologies/tool_loop/test_real_tools.py
git rm tests/example_topologies/tool_loop/test_tool_loop_declared.py tests/example_topologies/tool_loop/test_tool_context.py tests/example_topologies/tool_loop/test_tool_output_caps.py tests/example_topologies/tool_loop/test_tool_progress.py tests/support/tool_loop.py
```

**`test_topology.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the tool loop with the calculator: its steps, its failed calls, its budget and its end."""

import msgspec
import pytest

from example_topologies.tool_loop import (
    FinalAnswer,
    ToolCall,
    ToolLoop,
    ToolProgress,
    ToolResult,
    listed,
    scripted_step,
)
from substrate import RunStatus, Topology, all_divergences, read_record
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import ProducerEmittedInvalidEvent, ProducerFailed, ProducerStarted
from substrate_testing.time_budget import run_as_recorded
from substrate_tools import Tool
from substrate_tools.calculator import CALCULATOR
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings


def _loop(*calls, tools=CALCULATOR, **settings):
    return ToolLoop(model_step=scripted_step(listed(calls)), tools=tools, **settings)


def _usual_loop():
    return ToolLoop(model_step=scripted_step(), tools=CALCULATOR)


def _tool(run, *, deterministic):
    return Tool("probe", "probe()", deterministic, run)


@pytest.mark.timeout(15)
async def test_the_model_calls_the_tools_and_answers(tmp_path):
    result = await _usual_loop().run(tmp_path)
    events = list(read_record(tmp_path))

    calls = [(call.tool, call.args) for call in recorded(tmp_path, ToolCall)]
    started = {start.producer.kind for start in recorded(tmp_path, ProducerStarted)}
    assert calls == [("add", [2, 3]), ("mul", [5, 4])]
    assert result.status is RunStatus.FINALISED
    assert [result.output for result in recorded(tmp_path, ToolResult)] == [5, 20]
    assert all(result.ok for result in recorded(tmp_path, ToolResult))
    assert len(firings(events, "continue")) == 2
    assert recorded(tmp_path, FinalAnswer) == [FinalAnswer(text="20", steps=2)]
    assert started == {"model", "tool"}
    assert events[-1]["kind"] == RUN_FINALISED


async def test_each_result_is_given_to_the_model(tmp_path):
    events = await run_as_recorded(tmp_path, _usual_loop)

    results = recorded(tmp_path, ToolResult)
    given = [
        msgspec.convert(firing["payload"]["resolved_input"]["results"], list[ToolResult])
        for firing in firings(events, "continue")
    ]
    assert given == [results[:1], results]


async def test_the_loop_makes_the_calls_of_the_script_it_is_given(tmp_path):
    await _loop(("mul", [6, 7]), ("add", [1, 1]), ("add", [2, 2])).run(tmp_path)

    assert [result.output for result in recorded(tmp_path, ToolResult)] == [42, 2, 4]


@pytest.mark.timeout(15)
@pytest.mark.parametrize("max_steps", [1, 3])
async def test_the_loop_ends_on_an_answer_when_its_steps_are_spent(tmp_path, max_steps):
    calls = [("add", [1, 1])] * 9

    result = await _loop(*calls, max_steps=max_steps).run(tmp_path)
    events = list(read_record(tmp_path))

    assert result.status is RunStatus.FINALISED
    assert len(recorded(tmp_path, ToolCall)) == max_steps
    assert len(firings(events, "continue")) == max_steps - 1
    assert len(firings(events, "wrap-up")) == 1
    assert recorded(tmp_path, FinalAnswer) == [FinalAnswer(text="2", steps=max_steps)]
    assert events[-1]["kind"] == RUN_FINALISED


@pytest.mark.parametrize("max_steps", [0, -1])
async def test_a_loop_without_steps_makes_one_call_and_answers(tmp_path, max_steps):
    calls = [("add", [1, 1])] * 9

    events = await run_as_recorded(tmp_path, lambda: _loop(*calls, max_steps=max_steps))

    assert len(recorded(tmp_path, ToolCall)) == 1
    assert firings(events, "continue") == []
    assert len(firings(events, "wrap-up")) == 1
    assert recorded(tmp_path, FinalAnswer) == [FinalAnswer(text="2", steps=1)]
    assert events[-1]["kind"] == RUN_FINALISED


@pytest.mark.timeout(15)
@pytest.mark.parametrize(
    ("call", "error"),
    [
        (("divide", [1, 0]), "unknown tool 'divide'"),
        (("add", [1]), "add: missing required argument(s): b"),
    ],
)
async def test_a_call_that_fails_is_a_result_and_ends_the_script(tmp_path, call, error):
    run = await _loop(call, ("add", [1, 1])).run(tmp_path)

    (result,) = recorded(tmp_path, ToolResult)
    (answer,) = recorded(tmp_path, FinalAnswer)
    assert run.status is RunStatus.FINALISED
    assert len(recorded(tmp_path, ToolCall)) == 1
    assert (result.ok, result.output, result.error) == (False, "", error)
    assert answer.text == f"stopped after 1 failed tool call(s): {error}"
    assert recorded(tmp_path, ProducerFailed) == []


@pytest.mark.timeout(15)
async def test_an_answer_that_cannot_be_recorded_is_a_failed_result(tmp_path):
    tools = {"probe": _tool(lambda arguments, context: float("nan"), deterministic=False)}

    run = await _loop(("probe", []), tools=tools).run(tmp_path)

    assert run.status is RunStatus.FINALISED
    assert [result.ok for result in recorded(tmp_path, ToolResult)] == [False]
    assert recorded(tmp_path, ProducerFailed) == []
    assert recorded(tmp_path, ProducerEmittedInvalidEvent) == []


@pytest.mark.timeout(15)
async def test_two_runs_write_the_same_events(tmp_path):
    first = await run_as_recorded(tmp_path / "first", _usual_loop)
    second = await run_as_recorded(tmp_path / "second", _usual_loop)

    assert all_divergences(first, second) == []


async def test_three_runs_write_the_same_events(tmp_path):
    first = await run_as_recorded(tmp_path / "first", _usual_loop)
    for number in (2, 3):
        other = await run_as_recorded(tmp_path / f"run-{number}", _usual_loop)
        assert all_divergences(first, other) == []


def test_the_loop_names_its_parts_and_starts_with_the_model():
    loop = _usual_loop()

    assert isinstance(loop, Topology)
    assert [producer.kind for producer in loop.producers] == ["model", "tool"]
    assert loop.producers[1].emits == (ToolProgress, ToolResult)
    assert [trigger.id for trigger in loop.triggers] == ["run-tool", "continue", "wrap-up"]
    assert [view.wire_name for view in loop.views] == ["results"]
    assert [initial.producer.kind for initial in loop.initial] == ["model"]


@pytest.mark.parametrize(
    ("asked", "tool_is", "loop_is"),
    [(True, True, True), (True, False, False), (False, True, False)],
)
def test_a_loop_can_be_repeated_only_if_every_tool_can(asked, tool_is, loop_is):
    tools = {**CALCULATOR, "probe": _tool(lambda arguments, context: 1, deterministic=tool_is)}

    loop = _loop(tools=tools, deterministic=asked)

    assert {producer.deterministic for producer in loop.producers} == {loop_is}
```

**`test_real_tools.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the tool loop with the file and shell tools: their results, reports, caps and context."""

import struct
import zlib

import pytest

from example_topologies.tool_loop import ToolLoop, ToolProgress, ToolResult, listed, scripted_step
from substrate import BlobRef, RunStatus, read_record
from substrate.encoding import canonical_bytes
from substrate.event.lifecycle import PredicateQuarantined, ProducerFailed
from substrate.record.blobstore import BlobStore
from substrate.topology.run_result import CURRENT_RUNTIME, current_record_root
from substrate_tools import Tool
from substrate_tools.tool import ToolContext
from tests.support.host_tools import requires_sips
from tests.support.recorded_events import recorded
from tests.support.tool_argument_suite import file_and_shell_tools

CAP_BYTES = 48_000


def _loop(tools, *calls):
    return ToolLoop(
        model_step=scripted_step(listed(calls)), tools=tools, deterministic=False, max_steps=8
    )


async def _results(folder, *calls):
    run = await _loop(file_and_shell_tools(folder), *calls).run(folder / "run")
    assert run.status is RunStatus.FINALISED
    assert recorded(folder / "run", ProducerFailed) == []
    return recorded(folder / "run", ToolResult)


def _red_png(width, height):
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    rows = b"".join(b"\x00" + b"\xff\x00\x00" * width for _ in range(height))
    chunks = [(b"IHDR", header), (b"IDAT", zlib.compress(rows)), (b"IEND", b"")]
    return b"\x89PNG\r\n\x1a\n" + b"".join(
        struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
        for tag, data in chunks
    )


@pytest.mark.timeout(20)
async def test_a_file_is_written_read_and_edited(tmp_path):
    results = await _results(
        tmp_path,
        ("write_file", ["work.txt", "alpha\nbeta\n"]),
        ("read_file", ["work.txt"]),
        ("edit_file", ["work.txt", "beta", "BETA"]),
        ("read_file", ["work.txt"]),
        ("edit_file", ["work.txt", "nope", "x"]),
    )

    assert [result.ok for result in results] == [True, True, True, True, False]
    assert [results[1].output, results[3].output] == ["1\talpha\n2\tbeta", "1\talpha\n2\tBETA"]
    assert "search text not found" in results[4].error


@pytest.mark.timeout(20)
async def test_an_edit_that_fits_two_places_changes_nothing(tmp_path):
    code = tmp_path / "code.py"
    code.write_text("x = 1\ny = x = 12\n", encoding="utf-8")

    (result,) = await _results(tmp_path, ("edit_file", ["code.py", "x = 1", "x = 99"]))

    assert not result.ok
    assert "not unique" in result.error
    assert code.read_text(encoding="utf-8") == "x = 1\ny = x = 12\n"


@pytest.mark.timeout(20)
async def test_a_call_without_an_argument_names_it(tmp_path):
    (result,) = await _results(tmp_path, ("write_file", ["x.txt"]))

    assert not result.ok
    assert result.error == "write_file: missing required argument(s): text"


async def test_a_second_write_is_refused_in_one_run_and_not_in_the_next(tmp_path):
    loop = _loop(
        file_and_shell_tools(tmp_path),
        ("write_file", ["app.py", "v1"]),
        ("write_file", ["app.py", "v2"]),
    )

    for number in (1, 2):
        run = await loop.run(tmp_path / f"run-{number}")
        assert run.status is RunStatus.FINALISED

    for number in (1, 2):
        first, second = recorded(tmp_path / f"run-{number}", ToolResult)
        assert first.ok
        assert not second.ok
        assert second.error.startswith("you already wrote app.py and have not run or read it")
    assert (tmp_path / "app.py").read_text(encoding="utf-8") == "v1"


@pytest.mark.timeout(20)
async def test_an_answer_too_large_for_the_record_does_not_stop_the_loop(tmp_path):
    files = [f"{'long' * 50}_{number}.py" for number in range(250)]
    for name in files:
        (tmp_path / name).write_text("x = 1\n", encoding="utf-8")

    (result,) = await _results(tmp_path, ("glob", ["**/*.py", str(tmp_path)]))

    assert result.ok
    assert result.step == 0
    (payload,) = [
        frame["payload"] for frame in read_record(tmp_path / "run") if frame["kind"] == "ToolResult"
    ]
    assert "step" in payload and "$blob" not in payload
    assert recorded(tmp_path / "run", PredicateQuarantined) == []


@pytest.mark.timeout(20)
@pytest.mark.parametrize("line", ["the quick brown fox jumped", "\u6587" * 60, '"\\\t' * 30])
async def test_a_long_read_is_cut_by_the_bytes_it_takes_on_the_record(tmp_path, line):
    (tmp_path / "long.txt").write_text(f"{line}\n" * 3000, encoding="utf-8")

    (result,) = await _results(tmp_path, ("read_file", ["long.txt"]))

    assert result.output.startswith(f"1\t{line}\n")
    assert "read_file('long.txt', " in result.output
    assert result.output.endswith(" for the rest")
    assert "too large to inline" not in result.output
    assert "narrow the request" not in result.output
    assert len(result.output.encode("utf-8")) <= CAP_BYTES
    assert len(canonical_bytes(result.output)) <= CAP_BYTES


@requires_sips
@pytest.mark.timeout(20)
async def test_the_pixels_of_an_image_are_kept_beside_the_record(tmp_path):
    image = tmp_path / "red.png"
    image.write_bytes(_red_png(32, 16))

    await _results(tmp_path, ("read_image", ["red.png"]))

    (output,) = [
        frame["payload"]["output"]
        for frame in read_record(tmp_path / "run")
        if frame["kind"] == "ToolResult"
    ]
    blob = BlobRef(sha256=output["$blob"], bytes=output["bytes"])
    assert set(output) == {"$blob", "bytes", "width", "height"}
    assert output["$blob"].startswith("sha256:")
    assert "PNG" not in str(output)
    assert (output["width"], output["height"]) == (32, 16)
    assert BlobStore(tmp_path / "run").get(blob) == image.read_bytes()


@pytest.mark.timeout(30)
async def test_the_lines_of_a_command_are_recorded_before_its_result(tmp_path):
    command = "echo one; sleep 0.2; echo two; sleep 0.2; printf 'tail-no-newline'"

    (result,) = await _results(tmp_path, ("bash", [command]))

    frames = [
        frame
        for frame in read_record(tmp_path / "run")
        if frame["kind"] in {"ToolProgress", "ToolResult"}
    ]
    progress = recorded(tmp_path / "run", ToolProgress)
    assert progress == [
        ToolProgress("c0", "bash", 0, "one\n", 0),
        ToolProgress("c0", "bash", 0, "two\n", 4),
        ToolProgress("c0", "bash", 0, "tail-no-newline", 8, eof=True),
    ]
    assert [frame["kind"] for frame in frames] == ["ToolProgress"] * 3 + ["ToolResult"]
    assert {frame["producer"]["kind"] for frame in frames} == {"tool"}
    assert result.output["stdout"] == "".join(piece.chunk for piece in progress)


@pytest.mark.timeout(30)
async def test_a_command_that_ends_its_last_line_reports_its_end_by_itself(tmp_path):
    command = "echo one; sleep 0.05; echo two; sleep 0.05; echo three"
    (result,) = await _results(tmp_path, ("bash", [command]))

    progress = recorded(tmp_path / "run", ToolProgress)
    chunks = [piece for piece in progress if not piece.eof]
    ends = [piece for piece in progress if piece.eof]
    assert len(chunks) >= 3
    assert len(ends) == 1
    assert ends[0].chunk == ""
    offset = 0
    for piece in chunks:
        assert piece.offset == offset
        offset += len(piece.chunk)
    stdout = "".join(piece.chunk for piece in chunks)
    assert result.output["stdout"] == stdout
    assert all(line in stdout for line in ("one\n", "two\n", "three\n"))
    assert {
        frame["producer"]["kind"]
        for frame in read_record(tmp_path / "run")
        if frame["kind"] == "ToolProgress"
    } == {"tool"}


@pytest.mark.timeout(30)
async def test_a_tool_is_told_of_its_call_and_its_run(tmp_path):
    told = {}

    def probe(arguments, context):
        assert isinstance(context, ToolContext)
        told["call"] = context.call_id
        told["root"] = context.record_root
        told["is_this_run"] = (
            context.runtime is CURRENT_RUNTIME.get() is not None
            and context.record_root == str(current_record_root())
        )
        context.report_progress("ab", offset=0, eof=False)
        context.report_progress("cde", offset=2, eof=False)
        return "ok"

    await _loop({"probe": Tool("probe", "probe()", False, probe)}, ("probe", [])).run(tmp_path)

    assert told == {"call": "c0", "root": str(tmp_path), "is_this_run": True}
    assert recorded(tmp_path, ToolProgress) == [
        ToolProgress("c0", "probe", 0, "ab", 0),
        ToolProgress("c0", "probe", 0, "cde", 2),
    ]
```

**`research/tests/assay/test_assay_oracle.py`**. Old:

```python
from substrate.runtime.execution import Runtime
from research.assay.oracle import (
```

New:

```python
from substrate.runtime.execution import Runtime
from example_topologies.tool_loop import ToolLoop, scripted_step
from research.assay.oracle import (
```

Old:

```python
from tests.support.tool_loop import scripted_loop
```

New:

```python
from substrate_tools.calculator import CALCULATOR
```

Old, once in `test_log_projection_oracle_grades_off_the_record` and once in `test_log_projection_oracle_is_a_pure_function_of_the_record`:

```python
    await Runtime(tmp_path / "run").run(scripted_loop())
```

New, in both:

```python
    await Runtime(tmp_path / "run").run(ToolLoop(model_step=scripted_step(), tools=CALCULATOR))
```

The format:

```
uv run --locked --extra dev --python 3.12 ruff format tests/example_topologies/tool_loop
```

### Content assertions

- `sh -c '! git grep -n "support.tool_loop" -- "*.py"'`
- `sh -c 'test "$(ls tests/example_topologies/tool_loop/test_*.py | wc -l)" -eq 5'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/example_topologies/tool_loop research/tests/assay/test_assay_oracle.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,RUF006,PT011 tests/example_topologies/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/example_topologies/tool_loop research/tests/assay/test_assay_oracle.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/tool_loop tests/test_structure.py research/tests/assay/test_assay_oracle.py` returns 0

## observation contract

The tests run the loop with real files and commands and read its record.

## rules

- 7, 12: the loop has a scripted step and the tests of the tools a suite, so no helper of its own is needed.
- 21: each test is named for a behavior and reads the events as their types.

## done criteria

The folder has five files of tests: the topology, the model's step, the real tools, the command and the live model.

## notes

E5 correction, 2026-12-20: the first preservation stop found missing limits and assertions. The replacement retains the original 15-, 20- and 30-second markers, finalised run statuses, successful calculator results and two continuation firings, declared Topology type, separate three-run comparison, two context progress pieces, three-line newline stream and exact `tail-no-newline` stream, and image and large-output checks. The helper for real-tool runs checks status for every caller, and those loops retain `deterministic=False`. The explicitly described state and cancel-hook replacements below are unchanged.

Where the old tests are now. In `test_topology.py`: the seven it had; `test_tool_loop_runs_to_final_answer`, `test_failed_tool_is_an_observation_not_a_crash`, `test_step_budget_ends_on_a_final_answer`, `test_tool_loop_is_deterministic` and `test_run_is_reproducible`, `test_non_encodable_tool_output_is_an_observation_not_an_emit_crash`, and the two of the declaration. In `test_real_tools.py`: the file that is written, read and edited, the edit that fits two places, the call without an argument, the second write, the large answer, the two of a long read, the image, the two of the reports of `bash` and the context.

`test_a_loop_without_steps_makes_one_call_and_answers` is new: it shows that the class does with a `max_steps` below 1 what the function did. The refusal is the command's, and `test_no_steps_is_a_usage_error` of `test_command_line.py` tests it.

`test_tool_producer_uses_state_for_prev_write` asked whether the Producer has a `state`. What it is for is tested now: one loop is run twice, and the first write of the second run is taken. The hooks a tool leaves are tested in `test_runner.py`, where a cancel runs them. `test_tool_progress_struct_shape` read back the fields of a Struct; each field is in the events the new tests compare.

`tests/example_topologies/tool_loop/test_command_line.py` and `test_real_model.py` were read. Since card 178 they import from the one package, and they need no other change.

`test_assay_oracle.py` is the one file outside the folder that still imports `tests/support/tool_loop.py`. `scripted_loop()` without arguments gave the loop of `scripted_step()` with the calculator and the defaults, which is the loop the test builds now. The rest of the file is for cards 223 and 237; the deck holds its text as this card leaves it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] The tests of one topology, one concept.

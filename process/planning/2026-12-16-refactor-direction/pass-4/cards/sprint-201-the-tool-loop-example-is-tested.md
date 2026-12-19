---
id: 201
status: pending
phase: 4
pass_kind: observation
---

# Sprint 201 — the calculator's tool loop is tested

## scope

`tests/examples/tool_loop/test_topology.py` is created. It checks that the included loop runs: its tools are called, each result reaches the model, and the run ends on an answer.

## prerequisites

- 101 (creates `recorded`)
- 197, 198 (the class and its stand-in)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/tool_loop/topology.py` and `ci_configuration.py`, as cards 197 and 198 create them
- `src/substrate/testing_support/time_budget.py`
- `tests/support/trigger_firings.py`
- `tests/support/recorded_events.py`, as card 101 creates it

## signal contract

### Emits

- none of its own; the events are the library's

### Consumes

- the files under `context_files`

### Invariants

- The test runs the real tools of the calculator.

## artifact contract

### Files created

- `tests/examples/tool_loop/test_topology.py`

### Files modified

- none

### Edits

**`tests/examples/tool_loop/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the included tool loop runs the calculator's tools until the model answers."""

import msgspec

from examples.tool_loop import ToolLoop
from examples.tool_loop.ci_configuration import TASK, scripted_model
from substrate import all_divergences
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import ProducerStarted
from substrate.testing_support.time_budget import run_as_recorded
from substrate.topologies.tool_loop import FinalAnswer, ToolCall, ToolResult
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings


def _loop(max_steps=4):
    return ToolLoop(TASK, model=scripted_model(), max_steps=max_steps, deterministic=True)


async def test_the_model_calls_the_tools_and_answers(tmp_path):
    events = await run_as_recorded(tmp_path, _loop)

    results = [(result.tool, result.output) for result in recorded(tmp_path, ToolResult)]
    started = {start.producer.kind for start in recorded(tmp_path, ProducerStarted)}
    assert results == [("add", 5), ("mul", 20)]
    assert recorded(tmp_path, FinalAnswer) == [FinalAnswer(text="20", steps=2)]
    assert started == {"model", "tool"}
    assert events[-1]["kind"] == RUN_FINALISED


async def test_each_result_is_given_to_the_model(tmp_path):
    events = await run_as_recorded(tmp_path, _loop)

    results = recorded(tmp_path, ToolResult)
    given = [
        msgspec.convert(firing["payload"]["resolved_input"]["results"], list[ToolResult])
        for firing in firings(events, "continue")
    ]
    assert given == [results[:1], results]


async def test_the_loop_ends_on_an_answer_when_its_steps_are_spent(tmp_path):
    events = await run_as_recorded(tmp_path, lambda: _loop(max_steps=1))

    assert len(recorded(tmp_path, ToolCall)) == 1
    assert len(firings(events, "wrap-up")) == 1
    assert len(recorded(tmp_path, FinalAnswer)) == 1


async def test_two_runs_write_the_same_events(tmp_path):
    first = await run_as_recorded(tmp_path / "first", _loop)
    second = await run_as_recorded(tmp_path / "second", _loop)

    assert all_divergences(first, second) == []
```

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/tool_loop/test_topology.py)" -eq 4'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/tool_loop/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/tool_loop/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/tool_loop/test_topology.py tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- The loop on the scripted model, with four steps and with one.

### Expected runtime signals

- Two tool results, 5 and 20, then one `FinalAnswer`; with one step, one call and one `FinalAnswer` from the wrap-up.

## rules

- 12: `run_as_recorded` and `firings` exist; `recorded`, of card 101, reads the events.
- 21: each test reads the record, as a reader of a run would.

## done criteria

The four tests pass.

## notes

`CHUNKS.md` asks of an example that includes a ready-made topology a test that the included part ran. The first test is that one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.

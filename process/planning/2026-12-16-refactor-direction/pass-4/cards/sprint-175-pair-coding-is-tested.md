---
id: 175
status: pending
phase: 4
pass_kind: observation
---

# Sprint 175 — the turns of pair coding are tested

## scope

`tests/examples/pair_coding/test_topology.py` takes the place of `tests/examples/test_pair_coding.py`, whose example it replaces.

## prerequisites

- 008 (creates `examples/prompts.py`)
- 101 (creates `recorded`)
- 170, 171 (the class and its templates)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/pair_coding/topology.py`, as card 170 creates it
- `tests/examples/test_pair_coding.py`
- `tests/examples/test_topology_pressure.py`, lines 139–173
- `src/substrate/testing_support/time_budget.py`
- `tests/support/trigger_firings.py`
- `tests/support/recorded_events.py`, as card 101 creates it

## signal contract

### Emits

- none of its own; the events are the example's

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the old file checked is checked in the new one.

## artifact contract

### Files created

- `tests/examples/pair_coding/test_topology.py`

### Files modified

- `tests/examples/test_pair_coding.py`, removed

### Edits

**`tests/examples/pair_coding/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the driver writes each chunk on the navigator's suggestion about the one before."""

import msgspec
import pytest

from examples.pair_coding import CodeChunk, PairCoding, Suggestion
from examples.pair_coding.topology import DriverTurn
from examples.prompts import prompt_environment
from substrate import all_divergences
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import InjectionApplied, ProducerStarted
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import ModelUsage
from substrate.testing_support.time_budget import run_as_recorded
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings

_PROMPTS = prompt_environment("examples.pair_coding")


def _pair(chunks=3):
    return PairCoding(
        "write solve()",
        driver=DeterministicResponder(seed=1),
        navigator=DeterministicResponder(seed=2),
        prompts=_PROMPTS,
        chunks=chunks,
        deterministic=True,
    )


@pytest.mark.parametrize("chunks", [1, 3, 10])
async def test_the_driver_writes_the_chunks_it_is_asked_for_in_order(tmp_path, chunks):
    events = await run_as_recorded(tmp_path, lambda: _pair(chunks))

    written = [chunk.chunk_index for chunk in recorded(tmp_path, CodeChunk)]
    assert written == list(range(chunks))
    assert len(recorded(tmp_path, ModelUsage)) == 2 * chunks
    assert len(firings(events, "next-chunk")) == chunks - 1
    assert events[-1]["kind"] == RUN_FINALISED


@pytest.mark.parametrize("chunks", [0, -1])
def test_fewer_than_one_chunk_is_refused(chunks):
    with pytest.raises(ValueError, match=f"chunks must be >= 1, got {chunks}"):
        _pair(chunks)


async def test_each_chunk_starts_the_driver_once_and_the_navigator_once(tmp_path):
    await run_as_recorded(tmp_path, _pair)

    started = [start.producer.kind for start in recorded(tmp_path, ProducerStarted)]
    assert started == ["drive", "navigate"] * 3


async def test_a_suggestion_names_the_event_of_its_chunk(tmp_path):
    events = await run_as_recorded(tmp_path, _pair)

    chunks = [event["seq"] for event in events if event["kind"] == "CodeChunk"]
    assert [suggestion.anchor_seq for suggestion in recorded(tmp_path, Suggestion)] == chunks


async def test_the_next_chunk_is_given_the_code_so_far_and_the_suggestion(tmp_path):
    events = await run_as_recorded(tmp_path, _pair)

    first, second, _ = recorded(tmp_path, CodeChunk)
    given = [
        msgspec.convert(firing["payload"]["resolved_input"], DriverTurn)
        for firing in firings(events, "next-chunk")
    ]
    assert [turn.written for turn in given] == [(first,), (first, second)]
    assert [turn.suggestion for turn in given] == recorded(tmp_path, Suggestion)[:2]
    assert len(recorded(tmp_path, InjectionApplied)) == 3


async def test_two_runs_write_the_same_events(tmp_path):
    first = await run_as_recorded(tmp_path / "first", _pair)
    second = await run_as_recorded(tmp_path / "second", _pair)

    assert all_divergences(first, second) == []


def test_the_first_prompt_holds_the_task_alone():
    prompt = _PROMPTS.get_template("drive.j2").render(
        task="add two numbers", file_path="sum.py", chunks=[], suggestion=""
    )

    assert prompt == (
        "Write sum.py one part at a time. The task: add two numbers\n\n"
        "Reply with only the code of the next part."
    )


def test_a_later_prompt_holds_the_code_so_far_and_the_suggestion():
    prompt = _PROMPTS.get_template("drive.j2").render(
        task="add two numbers", file_path="sum.py", chunks=["a = 1", "b = 2"], suggestion="Add."
    )

    assert prompt == (
        "Write sum.py one part at a time. The task: add two numbers\n\n"
        "The parts so far:\na = 1\nb = 2\n\n"
        "Your partner's suggestion: Add.\n\n"
        "Reply with only the code of the next part."
    )
```

**`tests/examples/test_pair_coding.py`**: `git rm tests/examples/test_pair_coding.py`.

### Content assertions

- `sh -c 'test ! -e tests/examples/test_pair_coding.py'`
- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/pair_coding/test_topology.py)" -eq 8'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/pair_coding/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/pair_coding/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/pair_coding/test_topology.py tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- The pair on two stand-ins, with 1, 3 and 10 chunks, and with 0 and -1, which are refused.

### Expected runtime signals

- A `Suggestion` for each `CodeChunk`, one firing of `next-chunk` fewer than there are chunks, and `substrate.RunFinalised` last.

## rules

- 12: `run_as_recorded` and `firings` exist; `recorded`, of card 101, reads the events. One test still reads the frames, for the sequence number of a chunk.
- 21: each test reads the record, as a reader of a run would.

## done criteria

The eight tests, eleven cases in all, pass, and the old file is gone.

## notes

C12, the old checks and their new places: the count of chunks, their order and the end of the run are in the first test; the starts of driver and navigator in the third; the Route and the carried suggestion in the fifth. The second checks that fewer than one chunk is refused, where the old driver wrote nothing for an empty list.

The cases of 1 and 10 chunks and the repeated run take over the tests of pair coding in `test_topology_pressure.py`, which the closing group removes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

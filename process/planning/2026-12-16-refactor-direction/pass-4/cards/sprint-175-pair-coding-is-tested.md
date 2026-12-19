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

- 170, 171 (the class and its templates)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/pair_coding/topology.py`, as card 170 creates it
- `tests/examples/test_pair_coding.py`
- `tests/examples/test_topology_pressure.py`, lines 139–173
- `src/substrate/testing_support/time_budget.py`
- `tests/support/trigger_firings.py`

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

import pytest

from examples.pair_coding import PairCoding
from examples.prompts import prompt_environment
from substrate import all_divergences
from substrate.event.kinds import INJECTION_APPLIED, PRODUCER_STARTED, RUN_FINALISED
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.testing_support.time_budget import run_as_recorded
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


def _payloads(events, kind):
    return [event["payload"] for event in events if event["kind"] == kind]


@pytest.mark.parametrize("chunks", [1, 3, 10])
async def test_the_driver_writes_the_chunks_it_is_asked_for_in_order(tmp_path, chunks):
    events = await run_as_recorded(tmp_path, lambda: _pair(chunks))

    written = _payloads(events, "CodeChunk")
    assert [chunk["chunk_index"] for chunk in written] == list(range(chunks))
    assert len(firings(events, "next-chunk")) == chunks - 1
    assert events[-1]["kind"] == RUN_FINALISED


async def test_each_chunk_starts_the_driver_once_and_the_navigator_once(tmp_path):
    events = await run_as_recorded(tmp_path, _pair)

    started = [payload["producer"]["kind"] for payload in _payloads(events, PRODUCER_STARTED)]
    assert started == ["drive", "navigate"] * 3


async def test_a_suggestion_names_the_event_of_its_chunk(tmp_path):
    events = await run_as_recorded(tmp_path, _pair)

    chunks = [event["seq"] for event in events if event["kind"] == "CodeChunk"]
    assert [item["anchor_seq"] for item in _payloads(events, "Suggestion")] == chunks


async def test_the_next_chunk_is_given_the_code_so_far_and_the_suggestion(tmp_path):
    events = await run_as_recorded(tmp_path, _pair)

    written, suggested = _payloads(events, "CodeChunk"), _payloads(events, "Suggestion")
    given = [firing["payload"]["resolved_input"] for firing in firings(events, "next-chunk")]
    assert [turn["written"] for turn in given] == [written[:1], written[:2]]
    assert [turn["suggestion"] for turn in given] == suggested[:2]
    assert len(_payloads(events, INJECTION_APPLIED)) == 3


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
- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/pair_coding/test_topology.py)" -eq 7'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/pair_coding/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/pair_coding/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/pair_coding/test_topology.py tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- The pair on two stand-ins, with 1, 3 and 10 chunks.

### Expected runtime signals

- A `Suggestion` for each `CodeChunk`, one firing of `next-chunk` fewer than there are chunks, and `substrate.RunFinalised` last.

## rules

- 12: `run_as_recorded` and `firings` exist.
- 21: each test reads the record, as a reader of a run would.

## done criteria

The seven tests, nine cases in all, pass, and the old file is gone.

## notes

C12, the old checks and their new places: the count of chunks, their order and the end of the run are in the first test; the starts of driver and navigator in the second; the Route and the carried suggestion in the fourth.

The cases of 1 and 10 chunks and the repeated run take over the tests of pair coding in `test_topology_pressure.py`, which the closing group removes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

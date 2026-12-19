---
id: 231
status: pending
phase: 4
pass_kind: observation
---

# Sprint 231 — the pipeline is tested by its record

## scope

`tests/examples/pipeline/test_pipeline.py` is created. It checks the retry, the escalation, the malformed row, the pause and the resume, and it checks the two faults that card 229 mends. It checks what the `r2` test of `test_reference_topologies.py` and `test_pipeline_cascade_halt_and_resume` check.

## prerequisites

- 101 (creates `recorded`)
- 221 (creates `Echoes`)
- 230 (creates the rows, the faults and the override)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/pipeline/topology.py` and `examples/pipeline/ci_configuration.py`, as cards 229 and 230 create them
- `tests/examples/spec_references/test_reference_topologies.py`, lines 83–142
- `tests/examples/test_real_model_demos.py`, lines 217–281
- `tests/support/trigger_firings.py`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `Pipeline`

### Consumes

- the files under `context_files`

### Invariants

- The two old test files do not change here.

## artifact contract

### Files created

- `tests/examples/pipeline/test_pipeline.py`

### Files modified

- none

### Edits

**`tests/examples/pipeline/test_pipeline.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests how the pipeline retries, escalates, pauses for the operator and goes on."""

import asyncio

from examples.pipeline import (
    OPERATOR,
    Faults,
    Pipeline,
    Recovered,
    RetryExhausted,
    Transformed,
)
from examples.pipeline.ci_configuration import FAULTS, OVERRIDE, ROWS
from substrate import Initial, read_record
from substrate.event.lifecycle import (
    InjectionApplied,
    InputBuildFailed,
    ProducerEmittedInvalidEvent,
    RunFinalised,
    TerminationMatched,
)
from tests.support.echoing_model import Echoes
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings

RETRY = "transform-may-retry-on-producer-emitted-invalid-event"


class SlowlyEchoes(Echoes):
    async def respond(self, request):
        await asyncio.sleep(0.1)
        return await super().respond(request)


def _pipeline(faults=FAULTS, transformer=None):
    return Pipeline(ROWS, transformer=transformer or Echoes(), faults=faults)


async def _paused(record_root, transformer=None):
    return await _pipeline(transformer=transformer).run(record_root, persistent=True)


async def test_rows_without_a_fault_are_all_transformed(tmp_path):
    result = await _pipeline(Faults()).run(tmp_path)

    assert [row.out for row in recorded(tmp_path, Transformed)] == list(ROWS)
    assert result.status == "finalised"


async def test_an_event_no_producer_declares_is_refused_with_its_reason(tmp_path):
    await _paused(tmp_path)

    refused = recorded(tmp_path, ProducerEmittedInvalidEvent)
    assert [invalid.reason for invalid in refused] == ["unknown_kind"] * 3
    assert "BadEmission" not in {event["kind"] for event in read_record(tmp_path)}


async def test_a_row_refused_once_is_tried_again_with_its_own_text(tmp_path):
    await _paused(tmp_path)

    assert Transformed(row=1, out="beta", attempt=2) in recorded(tmp_path, Transformed)


async def test_a_retry_is_handed_the_reason_of_the_refusal(tmp_path):
    await _paused(tmp_path)

    retries = firings(list(read_record(tmp_path)), RETRY)
    reasons = [retry["payload"]["resolved_input"]["prior_reason"] for retry in retries]
    assert reasons == ["unknown_kind"] * 2
    assert recorded(tmp_path, InjectionApplied)


async def test_a_row_refused_twice_is_escalated(tmp_path):
    await _paused(tmp_path)

    (exhausted,) = recorded(tmp_path, RetryExhausted)
    assert exhausted == RetryExhausted(row=2, reason="unknown_kind", attempts=2)


async def test_a_malformed_row_is_recorded_and_stops_no_other(tmp_path):
    await _paused(tmp_path)

    (failure,) = recorded(tmp_path, InputBuildFailed)
    assert failure.trigger_id == "transform-on-row"
    assert "malformed row 3" in failure.error
    assert [row.row for row in recorded(tmp_path, Transformed)] == [0, 1]


async def test_the_run_pauses_only_when_every_other_row_is_done(tmp_path):
    result = await _paused(tmp_path, SlowlyEchoes())

    assert result.status == "paused"
    assert {row.row for row in recorded(tmp_path, Transformed)} == {0, 1}
    assert recorded(tmp_path, TerminationMatched)[-1].decision == "pause-await-input"
    assert recorded(tmp_path, RunFinalised) == []


async def test_the_operator_recovers_the_row_on_the_same_record(tmp_path):
    paused = await _paused(tmp_path)
    resumed = await _pipeline().resume(tmp_path, Initial(OPERATOR, OVERRIDE))

    assert (resumed.status, resumed.run_id) == ("finalised", paused.run_id)
    assert recorded(tmp_path, Recovered) == [Recovered(row=2, by="operator")]
    positions = [event["seq"] for event in read_record(tmp_path)]
    assert positions == list(range(len(positions)))
```

### Content assertions

- `sh -c 'test "$(grep -c "^async def test_" tests/examples/pipeline/test_pipeline.py)" -eq 8'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/pipeline/test_pipeline.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/pipeline/test_pipeline.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/pipeline/test_pipeline.py` returns 0

## observation contract

### Input fixtures

- The four rows of the CI configuration, with its faults and with none, and a Responder that gives back its prompt, at once or after a tenth of a second.

### Expected runtime signals

- Three `substrate.ProducerEmittedInvalidEvent`: row 1 once and row 2 twice.
- `Transformed` for row 1 with the text "beta" and the attempt 2.
- One `RetryExhausted`, one `substrate.InputBuildFailed`, then the pause, and no `substrate.RunFinalised` before the resume.
- One `Recovered` after the resume, and positions without a gap.

## rules

- 21: each test checks one behavior, and `Echoes` lets it read from the record what the model was asked.

## done criteria

The eight tests pass.

## notes

`test_a_row_refused_once_is_tried_again_with_its_own_text` and `test_the_run_pauses_only_when_every_other_row_is_done` are the tests of the two faults.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.

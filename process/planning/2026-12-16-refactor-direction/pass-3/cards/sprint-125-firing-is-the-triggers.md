---
id: 125
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 125 — firing is the Trigger's

## scope

`trigger/firing.py` is created and holds `Firing`, one Trigger during one run: it asks the Predicate, keeps that Trigger's budget, cooldown and firing memory, and answers an event with the Producer start it causes, the failure it records, or nothing. `tests/trigger/test_firing.py` covers each answer. The old `Firing` in `runtime/trigger_firing.py`, which holds the state of every Trigger at once, stays until nothing uses it.

## prerequisites

- 073, 075 (create `trigger/trigger.py` and `tests/trigger/`)
- 123 (gives `admit` its two parameters and the Trigger its policy and cooldown)
- 124 (creates `producer/start.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `Firing`
- `docs/specs/kernel_spec/v17.md`, "6. Trigger"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/runtime/trigger_firing.py`
- `src/substrate/trigger/trigger.py`
- `src/substrate/trigger/context.py`
- `src/substrate/producer/start.py`
- `src/substrate/record/sidecar.py`

## signal contract

### Emits

- none — no run uses the new class until card 134

### Consumes

- the files under `context_files`

### Invariants

- The order of the steps stays: Predicate, budget, cooldown, policy, input.
- The diagnostic sidecar gets the same two entries, a Predicate that says no and a budget that is exceeded.

## artifact contract

### Files created

- `src/substrate/trigger/firing.py`
- `tests/trigger/test_firing.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/trigger/firing.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Firing, one Trigger during one run: what it answers to each event it listens to."""

from __future__ import annotations

import time
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

from msgspec import UNSET, UnsetType

from ..event import Event
from ..event.lifecycle import InputBuildFailed, PredicateQuarantined
from ..producer.start import ProducerStart, prepare_start
from ..utils import describe_error
from .context import Ctx
from .trigger import Logical, Trigger

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..record.sidecar import DiagnosticSidecar
    from ..view.view import View


class Firing:
    def __init__(
        self,
        trigger: Trigger[Any, Any],
        record: RecordWriter,
        *,
        budget_us: int,
        hysteresis_k: int,
        diagnostics: DiagnosticSidecar | None = None,
    ) -> None:
        self._trigger = trigger
        self._record = record
        self._budget_us = budget_us
        self._hysteresis_k = hysteresis_k
        self._diagnostics = diagnostics
        self._seen: set[bytes] = set()
        self._matches = 0
        self._last_fired_match: int | None = None
        self._over_budget_in_a_row = 0
        self._is_quarantined = False

    @property
    def kinds(self) -> frozenset[str]:
        return self._trigger.kinds

    @property
    def is_quarantined(self) -> bool:
        return self._is_quarantined

    def answer(
        self, event: Event, views: Mapping[str, View[Any]], staged: Mapping[str, Any]
    ) -> ProducerStart | InputBuildFailed | PredicateQuarantined | None:
        if self._is_quarantined:
            return None
        self._matches += 1
        context: Ctx[Any] = Ctx(event, self._trigger.event_types[0], views, staged)
        started_at = time.perf_counter()
        try:
            holds = self._trigger.when(context)
        except Exception as exc:  # noqa: BLE001 — a Predicate that raises is quarantined and recorded
            return self._quarantine("exception", error=describe_error(exc))
        elapsed_us = (time.perf_counter() - started_at) * 1e6
        self._count_against_budget(event.seq, elapsed_us)
        if self._over_budget_in_a_row >= max(1, self._hysteresis_k):
            return self._quarantine("budget", measured_us=elapsed_us)
        if not holds:
            self._note_refusal(event.seq, elapsed_us)
            return None
        if self._is_cooling_down():
            return None
        return self._fire(event, context)

    def _count_against_budget(self, seq: int, elapsed_us: float) -> None:
        if elapsed_us <= self._budget_us:
            self._over_budget_in_a_row = 0
            return
        self._over_budget_in_a_row += 1
        if self._diagnostics is not None:
            self._diagnostics.budget_violation(
                seq=seq,
                predicate_id=self._trigger.id,
                measured_us=elapsed_us,
                count=self._over_budget_in_a_row,
            )

    def _note_refusal(self, seq: int, elapsed_us: float) -> None:
        if self._diagnostics is not None and elapsed_us <= self._budget_us:
            self._diagnostics.predicate_evaluated(
                seq=seq, predicate_id=self._trigger.id, result=False, elapsed_us=elapsed_us
            )

    def _is_cooling_down(self) -> bool:
        cooldown = self._trigger.effective_cooldown
        return (
            isinstance(cooldown, Logical)
            and self._last_fired_match is not None
            and self._matches - self._last_fired_match < cooldown.appends
        )

    def _fire(self, event: Event, context: Ctx[Any]) -> ProducerStart | InputBuildFailed | None:
        trigger = self._trigger
        firing_key: object = None
        try:
            is_admitted, firing_key = trigger.firing_policy.admit(event, self._seen)
            if not is_admitted:
                return None
            start = prepare_start(
                self._record,
                trigger.start.kind,
                trigger.input(context),
                trigger_id=trigger.id,
                firing_key=firing_key,
                parent=event.producer.instance if event.producer is not None else None,
            )
        except Exception as exc:  # noqa: BLE001 — a policy's key or an input that raises is recorded
            return InputBuildFailed(
                trigger_id=trigger.id, firing_key=firing_key, error=describe_error(exc)
            )
        self._last_fired_match = self._matches
        return start

    def _quarantine(
        self, reason: str, *, measured_us: float = 0.0, error: str | UnsetType = UNSET
    ) -> PredicateQuarantined:
        self._is_quarantined = True
        return PredicateQuarantined(
            predicate_id=self._trigger.id,
            trigger_id=self._trigger.id,
            reason=reason,
            measured_us=measured_us,
            k=self._hysteresis_k,
            error=error,
        )
```

**`tests/trigger/test_firing.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what one Trigger answers to an event: a start, a recorded failure, or nothing."""

import pytest
from msgspec import Struct

from substrate.event import Event, ProducerRef
from substrate.event.lifecycle import InputBuildFailed, PredicateQuarantined
from substrate.producer.producer import Producer
from substrate.producer.start import ProducerStart
from substrate.record.record_writer import RecordWriter
from substrate.trigger import Logical, Once, PerKey, Trigger
from substrate.trigger.firing import Firing


class Draft(Struct, frozen=True):
    words: int


async def judge(_draft):
    yield None


_WRITER = ProducerRef(kind="writer", instance="01WRITER")


def _draft(words):
    return Event(
        seq=words,
        kind="Draft",
        schema="Draft@1",
        producer=_WRITER,
        t=0.0,
        payload={"words": words},
    )


@pytest.fixture
def record(tmp_path):
    writer = RecordWriter(tmp_path)
    yield writer
    writer.close()


def _firing(record, *, build=lambda context: context.event, budget_us=10**9, **declared):
    trigger = Trigger(on=Draft, start=Producer(judge, ()), input=build, **declared)
    return Firing(trigger, record, budget_us=budget_us, hysteresis_k=2)


def _answers(firing, *words):
    return [firing.answer(_draft(count), {}, {}) for count in words]


def _started(answers):
    return [isinstance(answer, ProducerStart) for answer in answers]


def test_a_trigger_that_holds_starts_its_producer_under_the_event_s_producer(record):
    (start,) = _answers(_firing(record), 7)

    assert start.producer.kind == "judge"
    assert start.producer.parent == _WRITER.instance
    assert start.input == Draft(words=7)
    assert start.fired.trigger_id == "judge-on-draft"


def test_a_predicate_that_says_no_starts_nothing(record):
    firing = _firing(record, when=lambda context: context.event.words > 5)

    assert _started(_answers(firing, 3, 8)) == [False, True]


@pytest.mark.parametrize(
    ("declared", "started"),
    [
        ({}, [True, True, True]),
        ({"policy": Once()}, [True, False, False]),
        ({"policy": PerKey(lambda event: event.payload["words"])}, [True, False, True]),
        ({"cooldown": Logical(2)}, [True, False, True]),
    ],
)
def test_the_policy_and_the_cooldown_decide_how_often_it_fires(record, declared, started):
    assert _started(_answers(_firing(record, **declared), 1, 1, 2)) == started


def test_a_predicate_that_raises_is_quarantined_for_the_run(record):
    firing = _firing(record, when=lambda context: context.event.missing)

    first, second = _answers(firing, 1, 2)

    assert isinstance(first, PredicateQuarantined)
    assert first.reason == "exception"
    assert second is None
    assert firing.is_quarantined


def test_a_predicate_over_its_budget_k_times_in_a_row_is_quarantined(record):
    first, second = _answers(_firing(record, budget_us=-1), 1, 2)

    assert isinstance(first, ProducerStart)
    assert isinstance(second, PredicateQuarantined)
    assert second.reason == "budget"


def test_an_input_that_raises_is_recorded_with_its_firing_key(record):
    def build(_context):
        raise LookupError("no such draft")

    policy = PerKey(lambda event: event.payload["words"])
    (failed,) = _answers(_firing(record, build=build, policy=policy), 4)

    assert failed == InputBuildFailed(
        trigger_id="judge-on-draft", firing_key=4, error="LookupError: no such draft"
    )
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 073 leaves it. Old:

```
    context.py
    definition.py
    trigger.py
```

New:

```
    context.py
    definition.py
    firing.py
    trigger.py
```

### Content assertions

- `test -s src/substrate/trigger/firing.py`
- `test -s tests/trigger/test_firing.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/firing.py tests/trigger/test_firing.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/firing.py tests/trigger/test_firing.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/trigger tests/test_structure.py` returns 0

## observation contract

None beyond the tests; no run uses the class yet.

## rules

- 11: the Bus gives a Trigger an event and gets one answer; the budget, cooldown and policy are behind it.
- 14: one function of 90 lines becomes steps that are named.
- 15: the five mappings keyed by a Trigger's place in a list become the fields of the object that Trigger has.
- 19: each `except` takes what user code raises and turns it into the event that records it.

## done criteria

`Firing` answers for one Trigger, and each kind of answer is tested.

## notes

This answers the first half of comment 5. The face of `trigger/` does not name `Firing`, because only the Bus uses it.

A `WallClock` cooldown still changes only the replay ceiling, as today. A refusal that was over budget is not noted as evaluated, as today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.

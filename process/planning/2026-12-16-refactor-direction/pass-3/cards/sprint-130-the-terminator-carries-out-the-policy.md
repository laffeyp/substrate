---
id: 130
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 130 — the end of a run is in `termination/`

## scope

`termination/terminator.py` is created and holds `Terminator`, which asks a run's TerminationPolicy after each event and carries out its Decision on the open Bus. It joins `runtime/run_terminator.py` and `runtime/run_finalisation.py` and reads no Runtime. `tests/termination/test_terminator.py` covers each Decision.

## prerequisites

- 128 (creates `OpenBus`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the rows of `TermContext` and "The rest of `runtime/`"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/runtime/run_terminator.py`
- `src/substrate/runtime/run_finalisation.py`
- `src/substrate/termination/policy.py`
- `src/substrate/bus/open_bus.py`

## signal contract

### Emits

- none — no run uses the new class until card 134

### Consumes

- the files under `context_files`

### Invariants

- `TerminationMatched` is written before `RunFinalised`, and the payload is asked for between the two.
- A payload that cannot be had or recorded is dropped with its reason, and the run is still finalised.
- The text of the stuck-quiescent error does not change.

## artifact contract

### Files created

- `src/substrate/termination/terminator.py`
- `tests/termination/test_terminator.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/termination/terminator.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Terminator, which asks a run's TerminationPolicy and carries out what it decides."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from ..bus.phase import RunPhase
from ..encoding import try_canonical
from ..event import Event
from ..event.lifecycle import RunFailureReason, RunFinalised, TerminationMatched
from ..utils import describe_error
from .policy import Decision, TermContext, TerminationPolicy

if TYPE_CHECKING:
    from ..bus.open_bus import OpenBus
    from ..record.record_writer import RecordWriter


class Terminator:
    def __init__(
        self,
        policy: TerminationPolicy,
        bus: OpenBus,
        record: RecordWriter,
        cancel_others: Callable[[Event | None, str], None],
    ) -> None:
        self._policy = policy
        self._bus = bus
        self._record = record
        self._cancel_others = cancel_others
        self._finalisation_payload: Any | None = None

    @property
    def finalisation_payload(self) -> Any | None:  # noqa: ANN401 — a policy may finalise with any value
        return self._finalisation_payload

    def consult(self, event: Event | None) -> None:
        if self._bus.phase is not RunPhase.RUNNING:
            return
        context = TermContext(
            event=event,
            quiescent=event is None,
            running=self._bus.running,
            started=self._bus.started,
            completed=self._bus.ended,
            counts=self._bus.count,
        )
        decision = self._policy.decide(context)
        if decision is Decision.FINALISE_RUN:
            self._finalise(context)
        elif decision is Decision.PAUSE_AWAIT_INPUT:
            self._pause()
        elif decision is Decision.CANCEL_OTHERS:
            self._cancel_others(event, self._policy.name)

    def fail_stuck_quiescent(self) -> None:
        policy = self._policy.name
        message = (
            f"RunStuckQuiescent: the run went quiescent (no inflight Producers, no queued or "
            f"control work) but TerminationPolicy {policy!r} returned CONTINUE, so it can never "
            f"finalise. A resumable run MUST finalise on a PROCESS-LOCAL condition (quiescence "
            f"or a count threshold), not all_completed — see Runtime.resume / pause_await_input."
        )
        self._bus.fail(
            RunFinalised(reason=RunFailureReason.STUCK_QUIESCENT, policy=policy, error=message)
        )

    def _finalise(self, context: TermContext) -> None:
        self._bus.process(
            TerminationMatched(policy=self._policy.name, decision=Decision.FINALISE_RUN.value)
        )
        self._bus.process(self._run_finalised(context))
        self._bus.finish(RunPhase.FINALISED)

    def _pause(self) -> None:
        self._bus.process(
            TerminationMatched(
                policy=self._policy.name,
                decision=Decision.PAUSE_AWAIT_INPUT.value,
                resume_condition=self._policy.resume_condition,
            )
        )
        self._bus.finish(RunPhase.PAUSED)

    def _run_finalised(self, context: TermContext) -> RunFinalised:
        try:
            payload = self._policy.finalisation_payload(context)
        except Exception as exc:  # noqa: BLE001 — a policy's callback that raises is recorded, and the run still ends
            return _without_payload(f"finalisation callback raised: {describe_error(exc)}")
        if payload is None:
            return RunFinalised()
        canonical = try_canonical(payload)
        if not canonical.ok:
            return _without_payload(
                f"finalisation payload not canonical: {canonical.reason} at {canonical.at_path}"
            )
        self._finalisation_payload = canonical.builtins
        stub = self._record.offload(canonical)
        return RunFinalised(finalisation_payload=canonical.builtins if stub is None else stub)


def _without_payload(reason: str) -> RunFinalised:
    return RunFinalised(finalisation_payload_dropped=reason)
```

**`tests/termination/test_terminator.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that each Decision of a TerminationPolicy is carried out on the Bus and recorded."""

import pytest

from substrate.bus.open_bus import OpenBus
from substrate.bus.phase import RunPhase
from substrate.event import Event
from substrate.event.kinds import RUN_FINALISED, TERMINATION_MATCHED
from substrate.record.record_reader import read_record
from substrate.record.record_writer import RecordWriter
from substrate.termination.policy import Decision, TerminationPolicy
from substrate.termination.terminator import Terminator

_EVENT = Event(seq=0, kind="Draft", schema="Draft@1", producer=None, t=0.0, payload={})


@pytest.fixture
def record(tmp_path):
    writer = RecordWriter(tmp_path)
    yield writer
    writer.close()


def _deciding(decision, **declared):
    return TerminationPolicy("the-policy", lambda context: decision, **declared)


def _consulted(record, policy):
    cancelled = []
    bus = OpenBus(record, producers=(), admission=1)
    terminator = Terminator(policy, bus, record, lambda *asked: cancelled.append(asked))
    terminator.consult(_EVENT)
    return bus, terminator, cancelled


def _recorded(tmp_path):
    return [(frame["kind"], frame["payload"]) for frame in read_record(tmp_path)]


def test_a_run_that_continues_records_nothing(record, tmp_path):
    bus, _, _ = _consulted(record, _deciding(Decision.CONTINUE))

    assert bus.phase is RunPhase.RUNNING
    assert _recorded(tmp_path) == []


def test_a_finalised_run_records_the_policy_and_its_payload(record, tmp_path):
    policy = _deciding(Decision.FINALISE_RUN, finalisation=lambda context: {"answer": 42})

    bus, terminator, _ = _consulted(record, policy)

    assert bus.phase is RunPhase.FINALISED
    assert terminator.finalisation_payload == {"answer": 42}
    assert _recorded(tmp_path) == [
        (TERMINATION_MATCHED, {"policy": "the-policy", "decision": "finalise-run"}),
        (RUN_FINALISED, {"finalisation_payload": {"answer": 42}}),
    ]


def _raise(_context):
    raise LookupError("no answer")


@pytest.mark.parametrize(
    ("finalisation", "reason"),
    [
        (_raise, "finalisation callback raised: LookupError: no answer"),
        (lambda context: float("nan"), "finalisation payload not canonical"),
    ],
)
def test_a_payload_that_cannot_be_recorded_is_dropped_with_its_reason(
    record, tmp_path, finalisation, reason
):
    policy = _deciding(Decision.FINALISE_RUN, finalisation=finalisation)

    bus, terminator, _ = _consulted(record, policy)

    assert bus.phase is RunPhase.FINALISED
    assert terminator.finalisation_payload is None
    assert _recorded(tmp_path)[-1][1]["finalisation_payload_dropped"].startswith(reason)


def test_a_paused_run_records_what_it_waits_for(record, tmp_path):
    policy = _deciding(Decision.PAUSE_AWAIT_INPUT, resume_condition="Approval")

    bus, _, _ = _consulted(record, policy)

    assert bus.phase is RunPhase.PAUSED
    assert _recorded(tmp_path)[-1][1]["resume_condition"] == "Approval"


def test_the_others_are_cancelled_for_the_event_that_asked(record):
    _, _, cancelled = _consulted(record, _deciding(Decision.CANCEL_OTHERS))

    assert cancelled == [(_EVENT, "the-policy")]


def test_a_run_that_cannot_end_fails_and_names_its_policy(record, tmp_path):
    bus, terminator, _ = _consulted(record, _deciding(Decision.CONTINUE))

    terminator.fail_stuck_quiescent()

    assert bus.phase is RunPhase.FAILED
    ((kind, payload),) = _recorded(tmp_path)
    assert kind == RUN_FINALISED
    assert (payload["reason"], payload["policy"]) == ("stuck_quiescent", "the-policy")
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree. Old:

```
    policy.py
    recipes.py
```

New:

```
    policy.py
    recipes.py
    terminator.py
```

### Content assertions

- `sh -c '! grep -nE "runtime|_phase" src/substrate/termination/terminator.py'`
- `test -s tests/termination/test_terminator.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/termination/terminator.py tests/termination/test_terminator.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select SLF001,FBT001 src/substrate/termination/terminator.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/termination/terminator.py tests/termination/test_terminator.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/termination tests/test_structure.py` returns 0

## observation contract

None beyond the tests; no run uses the class yet.

## rules

- 11: how a Decision is carried out is in the part that decides.
- 12: `RecordWriter.offload` chooses the blob, and the `offload` callback that carried the choice goes.
- 14: `consult` names the three ways, and each is one function.
- 16: a run is quiescent when no event is asked about, so the flag that said so beside the missing event goes.
- 21: each test gives a Decision and reads the record and the phase.

## done criteria

A Decision is carried out by `termination/terminator.py`, through the methods of the open Bus.

## notes

`TermContext` is already in `termination/policy.py`, as the plan's row asks; the last module outside the part that builds one goes in card 161.

A policy built with `resume_condition=None` still records it as null in a pause, which `tests/runtime/test_resume.py` holds.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.

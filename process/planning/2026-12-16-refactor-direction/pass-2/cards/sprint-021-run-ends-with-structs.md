---
id: 021
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 021 — a run ends with lifecycle Structs

## scope

`runtime/run_finalisation.py` returns a `TerminationMatched` and `RunFinalised`s, under names that say so, and `FailureTerminal` goes. `runtime/run_terminator.py` hands them to the Bus, and writes the two frames outside the append cycle with `Bus.write_event`.

## prerequisites

- 019 (lets `process_event` take a Struct, adds `write_event` and `resolve_lifecycle`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §2
- `src/substrate/runtime/run_finalisation.py`
- `src/substrate/runtime/run_terminator.py`
- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/event/lifecycle.py`
- `src/substrate/bus/bus.py`

## signal contract

### Emits

- none — behavior-preserving; the frames are those of today

### Consumes

- the files under `context_files`

### Invariants

- A pause records `resume_condition` even when it is `null`; every other decision records no such key.
- The two frames written outside the cycle are not counted and are not noted as the last event.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/run_finalisation.py`
- `src/substrate/runtime/run_terminator.py`

### Edits

**`src/substrate/runtime/run_finalisation.py`**, the whole file, lines 1–87 as they stand at `2ffa17b3`, is replaced by:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds the lifecycle events a run records when it ends, pauses or fails."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from ..encoding import SafeCanonical, try_canonical
from ..event.lifecycle import RunFailureReason, RunFinalised, TerminationMatched
from ..termination.policy import Decision, TermContext, TerminationPolicy
from ..utils import describe_error


@dataclass(frozen=True)
class Finalisation:
    event: RunFinalised
    result_payload: Any | None


def build_termination_matched(
    termination: TerminationPolicy, decision: Decision
) -> TerminationMatched:
    if decision is Decision.PAUSE_AWAIT_INPUT:
        return TerminationMatched(
            policy=termination.name,
            decision=decision.value,
            resume_condition=termination.resume_condition,
        )
    return TerminationMatched(policy=termination.name, decision=decision.value)


def build_finalisation(
    termination: TerminationPolicy,
    context: TermContext,
    offload: Callable[[SafeCanonical], tuple[Any, Any]],
) -> Finalisation:
    try:
        payload = termination.finalisation_payload(context)
    except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
        return _without_payload(f"finalisation callback raised: {describe_error(exc)}")
    if payload is None:
        return Finalisation(event=RunFinalised(), result_payload=None)
    canonical = try_canonical(payload)
    if not canonical.ok:
        return _without_payload(
            f"finalisation payload not canonical: {canonical.reason} at {canonical.at_path}"
        )
    recorded, live = offload(canonical)
    return Finalisation(event=RunFinalised(finalisation_payload=recorded), result_payload=live)


def _without_payload(reason: str) -> Finalisation:
    finalised = RunFinalised(finalisation_payload_dropped=reason)
    return Finalisation(event=finalised, result_payload=None)


def build_kernel_error_finalised(exc: Exception) -> RunFinalised:
    return RunFinalised(reason=RunFailureReason.KERNEL_ERROR, error=describe_error(exc))


def build_stuck_quiescent_finalised(termination: TerminationPolicy) -> RunFinalised:
    policy = termination.name
    message = (
        f"RunStuckQuiescent: the run went quiescent (no inflight Producers, no queued or "
        f"control work) but TerminationPolicy {policy!r} returned CONTINUE, so it can never "
        f"finalise. A resumable run MUST finalise on a PROCESS-LOCAL condition (quiescence "
        f"or a count threshold), not all_completed — see Runtime.resume / pause_await_input."
    )
    return RunFinalised(reason=RunFailureReason.STUCK_QUIESCENT, policy=policy, error=message)
```

**`src/substrate/runtime/run_terminator.py`**, lines 9–18. Old:

```python
from ..event import Event
from ..event.kinds import LIFECYCLE_SCHEMA_VERSION, RUN_FINALISED, TERMINATION_MATCHED
from ..termination.policy import Decision, TermContext, TerminationPolicy
from .payload_resolution import Lifecycle, offload_payload
from .run_finalisation import (
    finalisation_payloads,
    kernel_error_terminal,
    matched_payload,
    stuck_quiescent_terminal,
)
```

New:

```python
from ..event import Event
from ..termination.policy import Decision, TermContext, TerminationPolicy
from .payload_resolution import offload_payload, resolve_lifecycle
from .run_finalisation import (
    build_finalisation,
    build_kernel_error_finalised,
    build_stuck_quiescent_finalised,
    build_termination_matched,
)
```

**`src/substrate/runtime/run_terminator.py`**, lines 45–93 before the edit above, the end of the file. Old:

```python
        if decision is Decision.FINALISE_RUN:
            bus.process_event(
                Lifecycle(TERMINATION_MATCHED, matched_payload(self._termination, decision))
            )
            finalisation = finalisation_payloads(
                self._termination, context, lambda sc: offload_payload(rt._record, sc)
            )
            self.final_payload = finalisation.result_payload
            bus.process_event(Lifecycle(RUN_FINALISED, finalisation.frame_payload))
            if rt._phase is RunPhase.RUNNING:
                rt._phase = RunPhase.FINALISED
        elif decision is Decision.PAUSE_AWAIT_INPUT:
            bus.process_event(
                Lifecycle(TERMINATION_MATCHED, matched_payload(self._termination, decision))
            )
            rt._phase = RunPhase.PAUSED
        elif decision is Decision.CANCEL_OTHERS:
            rt._supervisor.cancel_others(event, self._termination.name)

    def fail_stuck_quiescent(self) -> None:
        rt = self._runtime
        terminal = stuck_quiescent_terminal(self._termination)
        rt._kernel_error = terminal.error
        if not rt._record_closed:
            try:
                rt._bus.append_envelope(
                    RUN_FINALISED,
                    f"{RUN_FINALISED}@{LIFECYCLE_SCHEMA_VERSION}",
                    None,
                    terminal.payload,
                )
            except Exception:  # noqa: BLE001, S110 — the writer boundary: a failure in user code or the record is recorded, never a crash
                pass
        rt._phase = RunPhase.FAILED

    def record_kernel_error(self, exc: Exception) -> None:
        rt = self._runtime
        bus = getattr(rt, "_bus", None)
        if not rt._established or bus is None or rt._record_closed:
            return
        try:
            bus.append_envelope(
                RUN_FINALISED,
                f"{RUN_FINALISED}@{LIFECYCLE_SCHEMA_VERSION}",
                None,
                kernel_error_terminal(exc).payload,
            )
        except Exception:  # noqa: BLE001, S110 — the writer boundary: a failure in user code or the record is recorded, never a crash
            pass
```

New:

```python
        if decision is Decision.FINALISE_RUN:
            bus.process_event(build_termination_matched(self._termination, decision))
            finalisation = build_finalisation(
                self._termination, context, lambda sc: offload_payload(rt._record, sc)
            )
            self.final_payload = finalisation.result_payload
            bus.process_event(finalisation.event)
            if rt._phase is RunPhase.RUNNING:
                rt._phase = RunPhase.FINALISED
        elif decision is Decision.PAUSE_AWAIT_INPUT:
            bus.process_event(build_termination_matched(self._termination, decision))
            rt._phase = RunPhase.PAUSED
        elif decision is Decision.CANCEL_OTHERS:
            rt._supervisor.cancel_others(event, self._termination.name)

    def fail_stuck_quiescent(self) -> None:
        rt = self._runtime
        finalised = build_stuck_quiescent_finalised(self._termination)
        if not rt._record_closed:
            try:
                rt._bus.write_event(resolve_lifecycle(finalised))
            except Exception:  # noqa: BLE001, S110 — the writer boundary: a failure in user code or the record is recorded, never a crash
                pass
        rt._phase = RunPhase.FAILED

    def record_kernel_error(self, exc: Exception) -> None:
        rt = self._runtime
        bus = getattr(rt, "_bus", None)
        if not rt._established or bus is None or rt._record_closed:
            return
        try:
            bus.write_event(resolve_lifecycle(build_kernel_error_finalised(exc)))
        except Exception:  # noqa: BLE001, S110 — the writer boundary: a failure in user code or the record is recorded, never a crash
            pass
```

### Content assertions

- `sh -c '! grep -n "Lifecycle(\|append_envelope\|FailureTerminal\|_kernel_error = " src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_terminator.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_terminator.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_terminator.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_terminator.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime tests/record/test_record_integrity.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 14: `build_finalisation` returns each bad case first and ends on the main path, where one variable held the reason and was tested three times.
- 16: the events have their types, `event: RunFinalised`; a second copy of the error beside the event is gone with `FailureTerminal`.
- 17: each function says what it builds, `build_stuck_quiescent_finalised(…) -> RunFinalised`.
- 11: `Runtime._kernel_error` was written here and read nowhere, so the write goes; card 028 takes out the attribute.

## done criteria

Neither file holds a lifecycle dict, and the failure-frame fixtures still match.

## notes

The form says `FailureTerminal`'s error is the `error` of the `RunFinalised` it carried. Its one use was `rt._kernel_error = terminal.error`, and `git grep -n "_kernel_error"` over `src`, `tests`, `research`, `scripts` and substrate-ui finds no reader of that attribute, so the assignment is dropped and not kept with a type that admits `UNSET`.

`resume_condition=None` is recorded as `null`: the field's default is `UNSET`, so `omit_defaults` does not drop a `None`. Card 022 adds the test for it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

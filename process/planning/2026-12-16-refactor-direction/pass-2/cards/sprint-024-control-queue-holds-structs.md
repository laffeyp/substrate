---
id: 024
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 024 — Firing and the Routes queue lifecycle Structs

## scope

`runtime/trigger_firing.py` and `Bus.stage_routes` build the lifecycle Struct they queue. `append_control` and `Bus.enqueue_control_event` take one argument, a `LifecycleEvent`, and the control queue holds nothing else.

## prerequisites

- 019 (lets `process_event` take a Struct)
- 023 (gives `ProducerInput`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §2
- `src/substrate/runtime/trigger_firing.py`
- `src/substrate/runtime/producer_input.py`
- `src/substrate/bus/bus.py`
- `src/substrate/event/lifecycle.py`

## signal contract

### Emits

- none — behavior-preserving; the frames are those of today

### Consumes

- the files under `context_files`

### Invariants

- The same events in the same order on the control queue.
- `firing_key: null` is recorded where it is today; `error` is recorded on a quarantine only when the Predicate raised.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/trigger_firing.py`
- `src/substrate/bus/bus.py`

### Edits

**`src/substrate/runtime/trigger_firing.py`**, lines 11–19. Old:

```python
from ulid import ULID

from ..event import Event
from ..event.kinds import INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, TRIGGER_FIRED
from ..trigger import Logical
```

New:

```python
from msgspec import UNSET, UnsetType
from ulid import ULID

from ..event import Event
from ..event.lifecycle import (
    InputBuildFailed,
    LifecycleEvent,
    PredicateQuarantined,
    TriggerFired,
)
from ..trigger import Logical
```

**`src/substrate/runtime/trigger_firing.py`**, line 46 before the edit above. Old:

```python
        append_control: Callable[[str, dict[str, Any]], None],
```

New:

```python
        append_control: Callable[[LifecycleEvent], None],
```

**`src/substrate/runtime/trigger_firing.py`**, lines 116–155 before the edits above. Old:

```python
            except Exception as exception:  # noqa: BLE001 — user code (View, Route, Predicate, policy, input builder) raising is recorded per §6.3, never a writer crash
                self._append_control(
                    INPUT_BUILD_FAILED,
                    {
                        "trigger_id": trigger.id,
                        "firing_key": None,
                        "error": describe_error(exception),
                    },
                )
                continue
            if not do_fire:
                continue
            try:
                resolved = trigger.input_builder(context)
                input_fields, input_hash, input_copy = producer_input(self._record, resolved)
            except Exception as exception:  # noqa: BLE001 — user code (View, Route, Predicate, policy, input builder) raising is recorded per §6.3, never a writer crash
                self._append_control(
                    INPUT_BUILD_FAILED,
                    {
                        "trigger_id": trigger.id,
                        "firing_key": firing_key,
                        "error": describe_error(exception),
                    },
                )
                continue
            instance = str(ULID())
            parent = event.producer.instance if event.producer else None
            self._append_control(
                TRIGGER_FIRED,
                {
                    "trigger_id": trigger.id,
                    "firing_key": firing_key,
                    "factory": trigger.starts,
                    "instance": instance,
                    **input_fields,
                    "input_sha256": input_hash,
                },
            )
            self._schedule((trigger.starts, input_copy, instance, parent))
            self._trigger_last_fired_match[index] = self._trigger_match_count[index]
```

New:

```python
            except Exception as exception:  # noqa: BLE001 — user code (View, Route, Predicate, policy, input builder) raising is recorded per §6.3, never a writer crash
                self._append_control(
                    InputBuildFailed(
                        trigger_id=trigger.id,
                        firing_key=None,
                        error=describe_error(exception),
                    )
                )
                continue
            if not do_fire:
                continue
            try:
                started_with = producer_input(self._record, trigger.input_builder(context))
            except Exception as exception:  # noqa: BLE001 — user code (View, Route, Predicate, policy, input builder) raising is recorded per §6.3, never a writer crash
                self._append_control(
                    InputBuildFailed(
                        trigger_id=trigger.id,
                        firing_key=firing_key,
                        error=describe_error(exception),
                    )
                )
                continue
            instance = str(ULID())
            parent = event.producer.instance if event.producer else None
            self._append_control(
                TriggerFired(
                    trigger_id=trigger.id,
                    firing_key=firing_key,
                    factory=trigger.starts,
                    instance=instance,
                    input_sha256=started_with.sha256,
                    resolved_input=started_with.resolved_input,
                    input_blob=started_with.input_blob,
                )
            )
            self._schedule((trigger.starts, started_with.copy, instance, parent))
            self._trigger_last_fired_match[index] = self._trigger_match_count[index]
```

**`src/substrate/runtime/trigger_firing.py`**, lines 157–177 before the edits above, the end of the file. Old:

```python
    def _quarantine(
        self,
        index: int,
        trigger_id: str,
        *,
        reason: str,
        measured_us: float = 0.0,
        error: str | None = None,
    ) -> None:
        self._quarantined.add(index)
        self._predicate_violations[index] = 0
        payload: dict[str, Any] = {
            "predicate_id": trigger_id,
            "trigger_id": trigger_id,
            "reason": reason,
            "measured_us": measured_us,
            "k": self._hysteresis_k,
        }
        if error is not None:
            payload["error"] = error
        self._append_control(PREDICATE_QUARANTINED, payload)
```

New:

```python
    def _quarantine(
        self,
        index: int,
        trigger_id: str,
        *,
        reason: str,
        measured_us: float = 0.0,
        error: str | UnsetType = UNSET,
    ) -> None:
        self._quarantined.add(index)
        self._predicate_violations[index] = 0
        self._append_control(
            PredicateQuarantined(
                predicate_id=trigger_id,
                trigger_id=trigger_id,
                reason=reason,
                measured_us=measured_us,
                k=self._hysteresis_k,
                error=error,
            )
        )
```

**`src/substrate/bus/bus.py`**, in the imports as card 019 leaves them. Old:

```python
from ..event.kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from ..event.lifecycle import LifecycleEvent, RunFailureReason, RunFinalised
```

New:

```python
from ..event.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from ..event.lifecycle import (
    InjectionApplied,
    InputBuildFailed,
    LifecycleEvent,
    RunFailureReason,
    RunFinalised,
)
```

**`src/substrate/bus/bus.py`**, in `Bus.__init__`. Old:

```python
        self.control: deque[Any] = deque()
```

New:

```python
        self.control: deque[LifecycleEvent] = deque()
```

**`src/substrate/bus/bus.py`**, `enqueue_control_event`. Old:

```python
    def enqueue_control_event(self, kind: str, payload: dict[str, Any]) -> None:
        self.control.append(Lifecycle(kind, payload))
```

New:

```python
    def enqueue_control_event(self, event: LifecycleEvent) -> None:
        self.control.append(event)
```

**`src/substrate/bus/bus.py`**, the end of `stage_routes`, the end of the file. Old:

```python
            except Exception as exc:  # noqa: BLE001 — design §6.3: route transform raises -> InputBuildFailed
                self.control.append(
                    Lifecycle(
                        INPUT_BUILD_FAILED,
                        {"route_id": r.id, "firing_key": None, "error": describe_error(exc)},
                    )
                )
                continue
            self.staged[r.slot] = message
            self.control.append(
                Lifecycle(
                    INJECTION_APPLIED,
                    {
                        "route_id": r.id,
                        "target_input_slot": r.slot,
                        "message_sha256": content_hash(message),
                    },
                )
            )
```

New:

```python
            except Exception as exc:  # noqa: BLE001 — design §6.3: route transform raises -> InputBuildFailed
                self.enqueue_control_event(
                    InputBuildFailed(route_id=r.id, firing_key=None, error=describe_error(exc))
                )
                continue
            self.staged[r.slot] = message
            self.enqueue_control_event(
                InjectionApplied(
                    route_id=r.id,
                    target_input_slot=r.slot,
                    message_sha256=content_hash(message),
                )
            )
```

### Content assertions

- `sh -c '! grep -n "Lifecycle(\|INPUT_BUILD_FAILED\|TRIGGER_FIRED" src/substrate/bus/bus.py src/substrate/runtime/trigger_firing.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/bus.py src/substrate/runtime/trigger_firing.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/bus/bus.py src/substrate/runtime/trigger_firing.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/bus.py src/substrate/runtime/trigger_firing.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime tests/route tests/topology tests/record/test_replay.py tests/conformance/test_conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the Routes use the Bus's own `enqueue_control_event` and no longer append to its queue by hand.
- 16: each event is its Struct, `TriggerFired(…)`, `PredicateQuarantined(…)`; the queue says what it holds, `deque[LifecycleEvent]`.

## done criteria

No dict literal of a lifecycle payload is left in either file.

## notes

`evaluate` is changed only where it builds an event; the rest of its body stays, since card group `context` and pass 3 rewrite it. `TriggerFired` receives both `resolved_input` and `input_blob`; the one that is `UNSET` is not recorded.

`content_hash(message)` can raise for a message with no canonical form. It is called in the same place, after the message is staged, so such a Route still ends the run as a kernel error.

`Any` stays imported in `trigger_firing.py` for the tuple `schedule` takes, which pass 3 changes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

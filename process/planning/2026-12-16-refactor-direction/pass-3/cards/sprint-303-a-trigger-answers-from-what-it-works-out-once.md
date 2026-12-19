---
id: 303
status: pending
phase: 3
pass_kind: functional
---

# Sprint 303 — a Trigger answers an event from what it works out once

## scope

When a Trigger's Predicate says no within its budget and the run keeps no diagnostics, `Firing.answer` calls the Predicate and no method of its own. `Trigger` works out its `event_types`, `firing_policy`, `effective_cooldown` and `id` once, on first use. What a Trigger answers does not change.

## prerequisites

- 073, 123, 152 (write `trigger/trigger.py`)
- 125, 152 (write `trigger/firing.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/trigger/trigger.py`
- `src/substrate/trigger/firing.py`
- `src/substrate/record/sidecar.py`, `DiagnosticSidecar`
- `tests/trigger/test_firing.py`
- `tests/trigger/test_trigger.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A Predicate over its budget `hysteresis_k` times in a row, or once when `hysteresis_k` is 1 or less, is quarantined.
- A Predicate within its budget sets the count back to none.
- The diagnostics sidecar gets the same entries.
- A Trigger's `id` is the same text as before.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/trigger.py`
- `src/substrate/trigger/firing.py`

### Edits

**`src/substrate/trigger/trigger.py`**, lines 8–10. Old:

```python
from dataclasses import dataclass, replace
from enum import StrEnum
from typing import Any, NewType
```

New:

```python
from dataclasses import dataclass, replace
from enum import StrEnum
from functools import cached_property
from typing import Any, NewType
```

**`src/substrate/trigger/trigger.py`**, lines 83–84. Old:

```python
    @property
    def event_types(self) -> tuple[type[Any], ...]:
```

New:

```python
    @cached_property
    def event_types(self) -> tuple[type[Any], ...]:
```

**`src/substrate/trigger/trigger.py`**, lines 91–92. Old:

```python
    @property
    def firing_policy(self) -> FiringPolicy:
```

New:

```python
    @cached_property
    def firing_policy(self) -> FiringPolicy:
```

**`src/substrate/trigger/trigger.py`**, lines 95–96. Old:

```python
    @property
    def effective_cooldown(self) -> Cooldown:
```

New:

```python
    @cached_property
    def effective_cooldown(self) -> Cooldown:
```

**`src/substrate/trigger/trigger.py`**, lines 101–102. Old:

```python
    @property
    def id(self) -> TriggerId:
```

New:

```python
    @cached_property
    def id(self) -> TriggerId:
```

**`src/substrate/trigger/firing.py`**, lines 68–96. Old:

```python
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
        if self._diagnostics is not None:
            self._diagnostics.predicate_evaluated(
                seq=seq, predicate_id=self._trigger.id, result=False, elapsed_us=elapsed_us
            )
```

New:

```python
        elapsed_us = (time.perf_counter() - started_at) * 1e6
        if elapsed_us > self._budget_us:
            self._count_over_budget(event.seq, elapsed_us)
            if self._over_budget_in_a_row >= self._hysteresis_k:
                return self._quarantine("budget", measured_us=elapsed_us)
        else:
            self._over_budget_in_a_row = 0
        if not holds:
            if self._diagnostics is not None:
                self._note_refusal(self._diagnostics, event.seq, elapsed_us)
            return None
        if self._is_cooling_down():
            return None
        return self._fire(event, context)

    def _count_over_budget(self, seq: int, elapsed_us: float) -> None:
        self._over_budget_in_a_row += 1
        if self._diagnostics is not None:
            self._diagnostics.budget_violation(
                seq=seq,
                predicate_id=self._trigger.id,
                measured_us=elapsed_us,
                count=self._over_budget_in_a_row,
            )

    def _note_refusal(self, diagnostics: DiagnosticSidecar, seq: int, elapsed_us: float) -> None:
        diagnostics.predicate_evaluated(
            seq=seq, predicate_id=self._trigger.id, result=False, elapsed_us=elapsed_us
        )
```

### Content assertions

- `sh -c 'test "$(grep -c "@cached_property" src/substrate/trigger/trigger.py)" -eq 4'`
- `sh -c '! grep -n "_count_against_budget" src/substrate/trigger/firing.py'`
- `grep -q "self._note_refusal(self._diagnostics, event.seq, elapsed_us)" src/substrate/trigger/firing.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/trigger.py src/substrate/trigger/firing.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/trigger.py src/substrate/trigger/firing.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/trigger tests/bus tests/topology tests/runtime tests/record/test_sidecar.py tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- `substrate.PredicateQuarantined` with reason `exception` for a Predicate that raises, and with reason `budget` at the second time in a row over the budget when `hysteresis_k` is 2 (`tests/trigger/test_firing.py`).

## rules

- 12: `functools.cached_property` of the standard library, as in card 302.
- 14: `answer` asks the questions and names the steps: `_count_over_budget`, `_quarantine`, `_note_refusal`, `_fire`. It asks whether there are diagnostics before it calls the step, so the step is called only when it has an entry to make.
- 16: the four values are worked out from the Trigger's fields and, the Trigger being frozen, cannot go stale.

## done criteria

For a Trigger that says no within its budget, in a run without diagnostics, the only calls besides the Predicate are the context's constructor and the clock.

## notes

Pass 2 evaluated all the Triggers of an event in one method and read the event type, id, policy and cooldown from the `TriggerReg`, which was filled once. `Trigger.id` takes 2.2 µs to work out, and was worked out at each firing, each recorded failure and, with diagnostics on, each refusal.

`max(1, …)` goes because the count is now read only after it has been raised, so it is at least 1.

A cached `firing_policy` gives every run of one Topology the same `PerEvent`, which has no state. The keys a policy has seen are the `Firing`'s.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

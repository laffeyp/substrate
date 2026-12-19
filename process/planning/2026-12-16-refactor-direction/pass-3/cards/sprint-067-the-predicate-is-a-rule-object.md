---
id: 067
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 067 — the Predicate is a rule object

## scope

`predicate/predicate.py` is created and holds `Predicate`, a rule over a context that answers yes or no and combines with others by `&` (and), `|` (or) and `~` (not). It also holds `always`, the Predicate that holds for every context, and `completed`, which now returns a Predicate. `tests/predicate/test_predicate.py` covers them. The type alias in `predicate/definition.py` stays until card 074.

## prerequisites

- 061 (creates `producer/producer.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of the Predicate
- `docs/specs/kernel_spec/v17.md`, "5. Predicate"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/predicate/definition.py`
- `src/substrate/trigger/definition.py`
- `src/substrate/termination/policy.py`
- `src/substrate/event/lifecycle.py`, `ProducerCompleted`

## signal contract

### Emits

- none — no run uses the new class until card 073

### Consumes

- the files under `context_files`

### Invariants

- A Predicate is callable with one context, so it fits every parameter that takes a `Callable[[Ctx[E]], bool]` or a `Callable[[TermContext], bool]`.

## artifact contract

### Files created

- `src/substrate/predicate/predicate.py`
- `tests/predicate/test_predicate.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/predicate/predicate.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Predicate, a rule over a context that answers yes or no and combines with other rules."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, TYPE_CHECKING

import msgspec

from ..event.kinds import PRODUCER_COMPLETED
from ..event.lifecycle import ProducerCompleted

if TYPE_CHECKING:
    from ..producer.producer import Producer
    from ..termination.policy import TermContext


@dataclass(frozen=True)
class Predicate[C]:
    rule: Callable[[C], bool]

    @property
    def name(self) -> str | None:
        declared: str = getattr(self.rule, "__name__", "<lambda>")
        return None if declared == "<lambda>" else declared

    def __call__(self, context: C) -> bool:
        return self.rule(context)

    def __and__(self, other: Callable[[C], bool]) -> Predicate[C]:
        return Predicate(lambda context: self(context) and other(context))

    def __or__(self, other: Callable[[C], bool]) -> Predicate[C]:
        return Predicate(lambda context: self(context) or other(context))

    def __invert__(self) -> Predicate[C]:
        return Predicate(lambda context: not self(context))


always: Predicate[object] = Predicate(lambda _context: True)


def completed(producer: Producer[Any, Any]) -> Predicate[TermContext]:

    def has_completed(context: TermContext) -> bool:
        event = context.event
        if event is None or event.kind != PRODUCER_COMPLETED:
            return False
        return msgspec.convert(event.payload, ProducerCompleted).producer.kind == producer.kind

    return Predicate(has_completed)
```

**`tests/predicate/test_predicate.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the Predicate: its answer, its name, its combinations, and `completed`."""

import msgspec
import pytest

from substrate.event import Event, ProducerRef
from substrate.event.lifecycle import ProducerCompleted, ProducerFailed
from substrate.predicate.predicate import Predicate, always, completed
from substrate.producer.producer import Producer
from substrate.termination.policy import TermContext


def is_even(number):
    return number % 2 == 0


def is_large(number):
    return number > 10


async def judge(_input):
    yield None


_JUDGE = ProducerRef(kind="judge", instance="01J")
_SCOUT = ProducerRef(kind="scout", instance="01S")


def _context_after(lifecycle_event):
    event = Event(
        seq=0,
        kind=lifecycle_event.wire_kind,
        schema=f"{lifecycle_event.wire_kind}@1",
        producer=None,
        t=0.0,
        payload=msgspec.to_builtins(lifecycle_event),
    )
    return TermContext(
        event=event, quiescent=False, running=0, started=1, completed=1, counts=lambda kind: 0
    )


@pytest.mark.parametrize(("number", "answer"), [(12, True), (4, False), (11, False), (3, False)])
def test_and_holds_only_when_both_rules_hold(number, answer):
    even_and_large = Predicate(is_even) & Predicate(is_large)

    assert even_and_large(number) is answer


@pytest.mark.parametrize(("number", "answer"), [(12, True), (4, True), (11, True), (3, False)])
def test_or_holds_unless_both_rules_fail(number, answer):
    even_or_large = Predicate(is_even) | Predicate(is_large)

    assert even_or_large(number) is answer


@pytest.mark.parametrize(("number", "answer"), [(4, False), (3, True)])
def test_not_holds_when_the_rule_fails(number, answer):
    odd = ~Predicate(is_even)

    assert odd(number) is answer


def test_and_does_not_ask_the_second_rule_when_the_first_says_no():
    asked = []

    answer = (Predicate(is_even) & asked.append)(3)

    assert answer is False
    assert asked == []


def test_a_predicate_is_named_after_its_rule():
    assert Predicate(is_even).name == "is_even"


def test_an_unnamed_rule_and_a_combination_have_no_name():
    assert Predicate(lambda number: True).name is None
    assert (Predicate(is_even) & is_large).name is None


def test_always_holds_for_any_context():
    assert always(None) is True


def test_completed_holds_when_that_producer_completes():
    judge_completed = completed(Producer(judge, ()))

    assert judge_completed(_context_after(ProducerCompleted(producer=_JUDGE)))


@pytest.mark.parametrize(
    "lifecycle_event",
    [ProducerCompleted(producer=_SCOUT), ProducerFailed(producer=_JUDGE, error="boom")],
)
def test_completed_does_not_hold_for_another_producer_or_a_failure(lifecycle_event):
    judge_completed = completed(Producer(judge, ()))

    assert not judge_completed(_context_after(lifecycle_event))
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree. Old:

```
  predicate/
    __init__.py
    definition.py
```

New:

```
  predicate/
    __init__.py
    definition.py
    predicate.py
```

### Content assertions

- `test -s src/substrate/predicate/predicate.py`
- `test -s tests/predicate/test_predicate.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/predicate/predicate.py tests/predicate/test_predicate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/predicate/predicate.py tests/predicate/test_predicate.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/predicate tests/test_structure.py` returns 0

## observation contract

None beyond the tests; no run uses the class yet.

## rules

- 12: the class holds one function and adds only the three combinations and the name.
- 13: a rule that combines with others is the Specification pattern; in Python it is a small callable class.
- 16: `completed` reads the payload as the `ProducerCompleted` it is, not through nested `get` calls.
- 21: each test asks a Predicate and reads its answer.

## done criteria

`Predicate` answers, combines by and, or and not, and `completed` returns one.

## notes

**The operators.** Python gives a class no way to define `and`, `or` and `not`; the data model gives `__and__`, `__or__` and `__invert__`, written `&`, `|` and `~`. The kernel spec's composite form is a "boolean combination" of Predicates.

**The type parameter is the context.** A Trigger asks its Predicate about a `Ctx`, a TerminationPolicy about a `TermContext`, and `completed` is asked by a policy. One class serves both, as `Predicate[Ctx[E]]` and `Predicate[TermContext]`.

**The name** goes into a Trigger's id (card 073). A combination has none, like a `lambda` today, so a Trigger whose id would be shared is pinned by its own `name`.

`completed` renames its parameter from `p` to `producer`, which `docs/api.md` already says; every caller passes it by position. Its body leaves out the test that the payload is a dict: an event of that kind is written from `ProducerCompleted`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.

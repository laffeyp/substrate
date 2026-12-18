---
id: 092
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 092 — Join.group and Join.ready take a Ctx

## scope

`Join.group` and `Join.ready` in `topology/join.py` take a `Ctx` and hold the logic. `group_in` and `ready_in` call them until card 095 removes them. `tests/topology/test_joins.py` tests `group` and `ready` with a `Ctx` over real Views.

## prerequisites

- 091 (gives `Ctx` its constructor)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §4
- `src/substrate/topology/join.py`
- `src/substrate/trigger/context.py`
- `src/substrate/view/standard.py`
- `tests/topology/test_joins.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A group holds the View's items whose key equals the event's key, in the View's order, as the View decodes them.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/join.py`
- `tests/topology/test_joins.py`

### Edits

**`src/substrate/topology/join.py`**, lines 7–13. Old:

```python
from collections.abc import Callable, Hashable, Iterable, Mapping
from dataclasses import dataclass
from typing import Any

import msgspec

from ..trigger.context import Ctx, TriggerContext
```

New:

```python
from collections.abc import Callable, Hashable, Mapping
from dataclasses import dataclass
from typing import Any

import msgspec

from ..trigger.context import Ctx
```

**`src/substrate/topology/join.py`**, lines 34–51, the end of the file. Old:

```python
    def _select(self, items: Iterable[Mapping[str, Any]], group: Hashable) -> list[Any]:
        return [
            v
            for v in items
            if self.key(v if isinstance(v, Mapping) else msgspec.to_builtins(v)) == group
        ]

    def group(self, ctx: TriggerContext) -> list[Any]:
        return self._select(ctx.views[self.view.wire_name].value(), self.key(ctx.event.payload))

    def ready(self, ctx: TriggerContext) -> bool:
        return len(self.group(ctx)) >= self.count

    def group_in(self, c: Ctx[Any]) -> list[Any]:
        return self._select(c[self.view], self.key(msgspec.to_builtins(c.event)))

    def ready_in(self, c: Ctx[Any]) -> bool:
        return len(self.group_in(c)) >= self.count
```

New:

```python
    def group(self, context: Ctx[Any]) -> list[Any]:
        key = self._key_of(context.event)
        return [item for item in context[self.view] if self._key_of(item) == key]

    def ready(self, context: Ctx[Any]) -> bool:
        return len(self.group(context)) >= self.count

    def _key_of(self, payload: object) -> Hashable:
        return self.key(payload if isinstance(payload, Mapping) else msgspec.to_builtins(payload))

    def group_in(self, context: Ctx[Any]) -> list[Any]:
        return self.group(context)

    def ready_in(self, context: Ctx[Any]) -> bool:
        return self.ready(context)
```

**`tests/topology/test_joins.py`**, the whole file as card 091 leaves it, is replaced by:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `Join` groups the events of a View by key and is ready at its count."""

from collections.abc import Mapping
from typing import Any

import msgspec
from msgspec import Struct

from substrate.event import Event
from substrate.topology.join import Join
from substrate.trigger import Ctx
from substrate.view.definition import View, ViewName
from substrate.view.standard import KindBuffer, kind_buffer


class Verdict(Struct, frozen=True):
    round: int
    slot: int


VERDICTS = kind_buffer(Verdict)
VERDICT_PAYLOADS: View[tuple[dict[str, Any], ...]] = View(
    ViewName("verdict-payloads"), lambda: KindBuffer("Verdict"), lambda raw: tuple(raw)
)


def _by_round(verdict: Mapping[str, Any]) -> int:
    return int(verdict["round"])


def _context_after(view: View[Any], *verdicts: Verdict) -> Ctx[Verdict]:
    events = [
        Event(
            seq=seq,
            kind="Verdict",
            schema="Verdict@1",
            producer=None,
            t=0.0,
            payload=msgspec.to_builtins(verdict),
        )
        for seq, verdict in enumerate(verdicts)
    ]
    live = view.make()
    for event in events:
        live.update(event)
    return Ctx(events[-1], Verdict, {view.wire_name: live}, {})


def test_a_join_names_the_kind_it_counts() -> None:
    assert Join(on=Verdict, view=VERDICTS, count=1).kind == "Verdict"


def test_a_join_is_ready_when_the_group_reaches_its_count() -> None:
    join = Join(on=Verdict, view=VERDICTS, count=3, key=_by_round)

    two_of_three = _context_after(VERDICTS, Verdict(1, 0), Verdict(1, 1))
    three_of_three = _context_after(VERDICTS, Verdict(1, 0), Verdict(1, 1), Verdict(1, 2))

    assert not join.ready(two_of_three)
    assert join.ready(three_of_three)


def test_events_of_another_group_do_not_make_a_join_ready() -> None:
    join = Join(on=Verdict, view=VERDICTS, count=2, key=_by_round)

    context = _context_after(VERDICTS, Verdict(1, 0), Verdict(2, 0))

    assert join.group(context) == [Verdict(2, 0)]
    assert not join.ready(context)


def test_a_group_keeps_the_order_of_the_view() -> None:
    join = Join(on=Verdict, view=VERDICTS, count=2, key=_by_round)

    context = _context_after(
        VERDICTS, Verdict(1, 0), Verdict(2, 0), Verdict(1, 1), Verdict(2, 1), Verdict(1, 2)
    )

    assert join.group(context) == [Verdict(1, 0), Verdict(1, 1), Verdict(1, 2)]


def test_a_group_holds_what_its_view_decodes_to() -> None:
    join = Join(on=Verdict, view=VERDICT_PAYLOADS, count=1, key=_by_round)

    context = _context_after(VERDICT_PAYLOADS, Verdict(1, 0), Verdict(2, 0))

    assert join.group(context) == [{"round": 2, "slot": 0}]


def test_a_join_without_a_key_takes_the_whole_view() -> None:
    context = _context_after(VERDICTS, Verdict(1, 0), Verdict(2, 0), Verdict(3, 0))

    assert Join(on=Verdict, view=VERDICTS, count=3).group(context) == list(context[VERDICTS])
    assert Join(on=Verdict, view=VERDICTS, count=3).ready(context)
    assert not Join(on=Verdict, view=VERDICTS, count=4).ready(context)
```

### Content assertions

- `sh -c '! grep -n "TriggerContext\|_select" src/substrate/topology/join.py'`
- `sh -c '! grep -n "SimpleNamespace\|group_in\|ready_in" tests/topology/test_joins.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/join.py tests/topology/test_joins.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/topology/join.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/join.py tests/topology/test_joins.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_joins.py tests/topologies/best_of_n/test_best_of_n_join.py tests/topologies/code_review/test_code_review_join.py tests/examples/code_evolution/test_code_evolution_join.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: one pair of methods holds the logic; the other pair only calls it and goes in card 095.
- 12: the group is read through the context's own `context[self.view]`, and the event and the View's items get their key from one function, `_key_of`.
- 21: each test names one behavior and reads as setup, action, result, with the library's own Views: `live = view.make()`.

## done criteria

`Join` names no `TriggerContext`, and every test of it gives `group` and `ready` a `Ctx`.

## notes

The old `group` and `ready` took the raw `TriggerContext`; only `tests/topology/test_joins.py` called them. What its raw tests checked stays tested with a `Ctx`: not ready at one less than the count, ready at the count, grouping by key, the View's order, and the whole View as one group. `test_a_group_holds_what_its_view_decodes_to` keeps the View of plain dicts the old tests used; the others use `kind_buffer`, whose items are Structs, so both branches of `_key_of` run.

`isinstance(payload, Mapping)` lets a payload that is already a mapping through as it is, where `group_in` copied the event's with `msgspec.to_builtins`. The key function reads the same items.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

---
id: 223
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 223 — the best-of-N loop is a Topology

## scope

`topologies/best_of_n/topology.py` gives the loop as a `Topology` without an initial Producer, from `best_of_n_topology`, in place of a `Fragment`. The old name `best_of_n_fragment` stays as an alias. Its View of Verdicts is a `kind_buffer`, and the judge's Trigger takes a `Predicate`. The test of the loop's shape follows.

## prerequisites

- 064, 071 (the View and `kind_buffer`)
- 067, 073 (the Predicate and the Trigger that takes it)
- 131, 153 (create `topology/topology.py` and allow a Topology without an initial Producer)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row "Topologies composing with Topologies"
- `src/substrate/topologies/best_of_n/topology.py`
- `src/substrate/topologies/best_of_n/contracts.py`
- `src/substrate/topology/topology.py`
- `src/substrate/topology/join.py`
- `src/substrate/view/standard.py`
- `tests/topologies/best_of_n/test_best_of_n_fragment.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The four Producer kinds, the three Trigger ids and the View's name do not change, and neither do the recorded inputs.
- A caller that reads `.producers`, `.views` and `.triggers` of the result keeps working.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/best_of_n/topology.py`
- `tests/topologies/best_of_n/test_best_of_n_fragment.py`

### Edits

**`src/substrate/topologies/best_of_n/topology.py`**, lines 3–46. Old:

```python
"""The best-of-N loop as a Fragment: N drafts, a caller's validator, and a judge per round."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from typing import Any

from substrate.trigger import PerEvent
from substrate.view.standard import KindBuffer
from ...models.model_call import ModelUsage
from ...trigger.context import Ctx
from ...trigger import Trigger
from ...topology.definition import Fragment
from ...producer.definition import Producer
from ...view.definition import View, ViewName
from ...topology.join import Join
from .contracts import Candidate, Draft, Exhausted, Solved, Verdict

_Body = Callable[[Any], AsyncIterator[Any]]


class _Kind(StrEnum):
    SEEDER = "seeder"
    DRAFTER = "drafter"
    VALIDATOR = "validator"
    JUDGE = "judge"


class _Trig(StrEnum):
    DRAFT = "draft"
    VALIDATE = "validate"
    JUDGE = "judge"


VERDICTS: View[tuple[dict[str, Any], ...]] = View(
    ViewName("verdicts"),
    lambda: KindBuffer("Verdict"),
    lambda raw: tuple(raw),
)


def _round_done(n: int) -> Join:
    return Join(on=Verdict, view=VERDICTS, key=lambda v: int(v["round"]), count=n)
```

New:

```python
"""The best-of-N loop as a Topology to include: N drafts, a validator, and a judge per round."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from typing import Any

from ...models.model_call import ModelUsage
from ...predicate.predicate import Predicate
from ...producer.producer import Producer
from ...topology.join import Join
from ...topology.topology import Topology
from ...trigger import Ctx, PerEvent, Trigger
from ...view.standard import kind_buffer
from .contracts import Candidate, Draft, Exhausted, Solved, Verdict

_Body = Callable[[Any], AsyncIterator[Any]]


class _Kind(StrEnum):
    SEEDER = "seeder"
    DRAFTER = "drafter"
    VALIDATOR = "validator"
    JUDGE = "judge"


class _Trig(StrEnum):
    DRAFT = "draft"
    VALIDATE = "validate"
    JUDGE = "judge"


class _ViewName(StrEnum):
    VERDICTS = "verdicts"


VERDICTS = kind_buffer(Verdict, _ViewName.VERDICTS)


def _round_done(n: int) -> Join:
    return Join(on=Verdict, view=VERDICTS, key=lambda v: int(v["round"]), count=n)
```

**`src/substrate/topologies/best_of_n/topology.py`**, line 79 before the edit above. Old:

```python
def best_of_n_fragment(
```

New:

```python
def best_of_n_topology(
```

**`src/substrate/topologies/best_of_n/topology.py`**, lines 89–90 before the edits above. Old:

```python
    draft_input_extra: Callable[[Ctx[Draft]], dict[str, Any]] | None = None,
) -> Fragment:
```

New:

```python
    draft_input_extra: Callable[[Ctx[Draft]], dict[str, Any]] | None = None,
) -> Topology:
```

**`src/substrate/topologies/best_of_n/topology.py`**, line 139 before the edits above. Old:

```python
        when=round_done.ready,
```

New:

```python
        when=Predicate(round_done.ready),
```

**`src/substrate/topologies/best_of_n/topology.py`**, lines 147–151 before the edits above, the end of the file. Old:

```python
    return Fragment(
        producers=(seeder, drafter, validator, judge),
        views=(VERDICTS,),
        triggers=(draft, validate, judge_trigger),
    )
```

New:

```python
    return Topology(
        producers=(seeder, drafter, validator, judge),
        views=(VERDICTS,),
        triggers=(draft, validate, judge_trigger),
    )


best_of_n_fragment = best_of_n_topology
```

**`tests/topologies/best_of_n/test_best_of_n_fragment.py`**, lines 3–29, the rest of the file. Old:

```python
"""Tests that best_of_n_fragment returns a Fragment of the four best-of-N producers."""

from __future__ import annotations

from substrate.topology.definition import Fragment


def test_best_of_n_fragment_returns_a_fragment_of_bodies() -> None:
    from substrate.topologies.best_of_n import best_of_n_fragment

    async def _draft(_inp: object) -> object:
        yield None

    async def _validate(_inp: object) -> object:
        yield None

    frag = best_of_n_fragment(
        n=2,
        max_rounds=1,
        draft_body=_draft,  # type: ignore[arg-type]
        validate_body=_validate,  # type: ignore[arg-type]
        deterministic=True,
    )
    assert isinstance(frag, Fragment)
    assert [p.kind for p in frag.producers] == ["seeder", "drafter", "validator", "judge"]
    assert [t.id for t in frag.triggers] == ["draft", "validate", "judge"]
    assert [v.wire_name for v in frag.views] == ["verdicts"]
```

New:

```python
"""Tests that the best-of-N loop is a Topology of four Producers for another to include."""

from __future__ import annotations

from substrate.topologies.best_of_n.topology import best_of_n_fragment, best_of_n_topology


def test_best_of_n_is_a_part_with_four_producers_and_no_initial_one() -> None:
    async def _draft(_inp: object) -> object:
        yield None

    async def _validate(_inp: object) -> object:
        yield None

    rounds = best_of_n_topology(
        n=2,
        max_rounds=1,
        draft_body=_draft,  # type: ignore[arg-type]
        validate_body=_validate,  # type: ignore[arg-type]
        deterministic=True,
    )
    assert rounds.initial == ()
    assert [p.kind for p in rounds.producers] == ["seeder", "drafter", "validator", "judge"]
    assert [t.id for t in rounds.triggers] == ["draft", "validate", "judge"]
    assert [v.wire_name for v in rounds.views] == ["verdicts"]


def test_the_old_name_gives_the_same_loop() -> None:
    assert best_of_n_fragment is best_of_n_topology
```

### Content assertions

- `sh -c '! grep -nE "Fragment|KindBuffer|\.definition" src/substrate/topologies/best_of_n/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/best_of_n/topology.py tests/topologies/best_of_n/test_best_of_n_fragment.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/best_of_n/topology.py tests/topologies/best_of_n/test_best_of_n_fragment.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/best_of_n tests/topologies/coding_flow tests/examples research/tests/swebench/solver tests/test_structure.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None beyond the tests and the records; four topologies with committed records are composed of this loop.

## rules

- 11: a Topology is composed of Topologies, and the second kind of arrangement is not needed.
- 12: `kind_buffer` is the View the module made by hand.
- 16: a Verdict is read as a `Verdict`, not as a dict of its fields.
- 17: the function says what it returns, like `code_review_topology` and `tool_loop_topology`.

## done criteria

The loop is a Topology, and no record changes.

## notes

The plan's row: "Topologies composing with Topologies" replaces `Fragment`. The old name is kept for `examples/best_of_n_verified.py`, which pass 4 moves, and goes in pass 6.

**The recorded input of the judge is the same.** `round_done.group(c)` gave the payload dicts and now gives `Verdict`s; an input is recorded in its canonical form, where both are the same object, the default field `source` included. The judge's body still receives the copy decoded from the record, a list of dicts.

`Join` gives its `key` a mapping for either kind of item, so the key does not change. The Trigger's name is pinned, so its id does not take the Predicate's name.

The test is renamed for what it now says; its three lists stay. The check that the result is a `Fragment` goes with the Fragment (C12).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

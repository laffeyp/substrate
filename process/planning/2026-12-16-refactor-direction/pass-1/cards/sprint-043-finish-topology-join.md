# Sprint 043 — finish `topology/join.py`

---
id: 043
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/topology/join.py` imports `TriggerContext` from `trigger/context.py` and opens with one plain sentence. The checkable property: the module imports nothing from `_support` and passes the form checks.

## prerequisites

- 029

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/topology/join.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/join.py`

### Edits

Lines 3–17, old:

```python
"""joins — `Join`, the named fan-in (refactor stage 9, composition).

A fan-in counts a group of events of one kind until the group reaches a size: "a round is done when
its N verdicts are in". It was spelled as inline arithmetic at each call site,
`len([v for v in <view> if key(v) == <current key>]) >= n`. `Join` names it.

`Join` is a View plus a predicate, built on the public interfaces only: it reads a declaration
`View` (the View over the joined kind) and answers the predicate "the current event's group has
reached `count`". No kernel primitive backs it; the specification keeps progress gating a pattern.

It serves both trigger APIs. The raw API (`b.trigger(predicate=..., input_builder=...)`) hands a
`TriggerContext`: `ready(ctx)` / `group(ctx)`. The declaration API (`Trigger(when=..., input=...)`)
hands a typed `Ctx[E]`: `ready_in(c)` / `group_in(c)`. `key` reads one event as a payload mapping on
both sides (the View's items are payload dicts; the typed current event is converted to one).
"""
```

New:

```python
"""Join: a named fan-in that is ready when a keyed group of events reaches a count."""
```

Lines 27–28 of the file before this card, old:

```python
from substrate._support.contracts import TriggerContext
from ..trigger.context import Ctx
```

New:

```python
from ..trigger.context import Ctx, TriggerContext
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/topology/join.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/join.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/join.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topology/join.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/join.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topology/join.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/library/test_joins.py tests/examples/code_evolution/test_code_evolution_join.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`topology/join.py` meets the form, and the checks return 0.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

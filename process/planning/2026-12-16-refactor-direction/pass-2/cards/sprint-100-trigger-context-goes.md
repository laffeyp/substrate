---
id: 100
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 100 — TriggerContext goes

## scope

The class `TriggerContext` is deleted from `trigger/context.py`, and `Ctx` is constructed only as `Ctx(event, on, views, staged)`. This ends the parallel change card 091 began.

## prerequisites

- 099 (takes the last import away)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §4 and gate 1
- `src/substrate/trigger/context.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- What a caller reads from a `Ctx` does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/context.py`

### Edits

**`src/substrate/trigger/context.py`**, the imports as card 091 leaves them. Old:

```python
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, overload
```

New:

```python
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, overload
```

**`src/substrate/trigger/context.py`**, from the first class to the end of the constructor, as card 091 leaves it. Old:

```python
@dataclass(frozen=True)
class TriggerContext:
    event: Event
    views: Mapping[str, ViewShape]
    staged: Mapping[str, Any]


class Ctx[E]:
    def __init__(
        self,
        event: Event | TriggerContext,
        on: type[E],
        views: Mapping[str, ViewShape] = MappingProxyType({}),
        staged: Mapping[str, Any] = MappingProxyType({}),
    ) -> None:
        if isinstance(event, TriggerContext):
            views, staged, event = event.views, event.staged, event.event
        self._event = event
```

New:

```python
class Ctx[E]:
    def __init__(
        self,
        event: Event,
        on: type[E],
        views: Mapping[str, ViewShape],
        staged: Mapping[str, Any],
    ) -> None:
        self._event = event
```

### Content assertions

- `sh -c '! git grep -n "TriggerContext" -- src/substrate tests'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/context.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/trigger` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/context.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/route tests/runtime tests/conformance/test_conformance.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the second context has no user, so it is deleted.
- 15: a `Ctx` is given everything it needs and is ready once built.

## done criteria

Gate 1 of the form holds for `TriggerContext`, and `trigger/context.py` is finished.

## notes

`docs/specs/technical_spec/draft6.md:887` writes `Callable[[TriggerContext[E]], bool]` in the specification's own sketch of a Trigger. The gate searches `src/substrate` only, and the form does not change the specification; the deck reports the line.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

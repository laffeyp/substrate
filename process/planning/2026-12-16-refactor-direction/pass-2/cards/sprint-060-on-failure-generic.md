# Sprint 060 — `on_failure` keeps the types of the body it wraps

---
id: 060
status: pending
phase: 2
pass_kind: architecture
---

## scope

`on_failure` in `producer/failure.py` becomes generic in the input and the event of the body it wraps. The checkable property: the file does not name `Any`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, section 7
- `src/substrate/producer/failure.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- events yielded before the raise pass through, the `emit` event follows, and cancellation is not caught

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/failure.py`

### Edits

Lines 7–9, old:

```python
import functools
from collections.abc import AsyncIterator, Callable
from typing import Any
```

New:

```python
import functools
from collections.abc import AsyncIterator, Callable
```

Lines 16–23, old:

```python
def on_failure(
    body: Callable[[Any], AsyncIterator[Any]],
    *,
    emit: Callable[[Any, Exception], Any],
) -> Callable[[Any], AsyncIterator[Any]]:

    @functools.wraps(body)
    async def wrapped(inp: Any) -> AsyncIterator[Any]:
```

New:

```python
def on_failure[In, Out](
    body: Callable[[In], AsyncIterator[Out]],
    *,
    emit: Callable[[In, Exception], Out],
) -> Callable[[In], AsyncIterator[Out]]:

    @functools.wraps(body)
    async def wrapped(inp: In) -> AsyncIterator[Out]:
```

### Content assertions

- `grep -Fq "def on_failure[In, Out](" src/substrate/producer/failure.py` returns 0
- `sh -c '! grep -qw "Any" src/substrate/producer/failure.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/producer/failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer/test_on_failure.py` returns 0

## rules

- 16: `emit: Callable[[In, Exception], Out]` says the failure event is one of the events the body may yield, which is what a Producer must declare.
- 19: `except Exception as exc` stays, with its reason: this is the boundary that records an author's failure as an event.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The wrapper carries the body's types through, and the checks return 0.

## notes

Form section 7, case 3: a wrapper that a caller's own typed function must fit. The parameters are named `In` and `Out` as in `Body[In, Out]`. The callers are `examples/best_of_n_verified.py:54,103`, `examples/research_sweep.py:113,135,158` and `topologies/coding_flow/topology.py:51`. In each, the body's event type is `Any` or a union that holds the type `emit` returns, and the input is `Any`. The NOTE in the file stays; no section of the form removes it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

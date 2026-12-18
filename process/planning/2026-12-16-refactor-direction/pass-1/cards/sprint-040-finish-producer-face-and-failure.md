# Sprint 040 — finish `producer/__init__.py` and `producer/failure.py`

---
id: 040
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/producer/__init__.py` exports the six names of `producer/definition.py` the form lists and the package's two errors, and it and `src/substrate/producer/failure.py` open with one sentence. The checkable property: the face states the eight names, and both files pass the form checks.

## prerequisites

- 025, 036

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces" and "Docstrings"
- `src/substrate/producer/__init__.py`
- `src/substrate/producer/failure.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `producer/__init__.py` imports only from `producer/definition.py` and `producer/exceptions.py`. It does not import `embedded`, which would load `record/` and `runtime/` for every module that needs only `producer.definition`
- `producer/exceptions.py` imports only the top `exceptions.py`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/__init__.py`
- `src/substrate/producer/failure.py`

### Edits

`src/substrate/producer/__init__.py`, lines 2–6, old:

```python
# Copyright (C) 2026 Peter Laffey

from .definition import Body, ContextBody, Producer

__all__ = ["Producer", "Body", "ContextBody"]
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""The Producer part: the declaration, its body types, and the shapes the runtime drives."""

from .definition import (
    Body,
    ContextBody,
    EmbeddedShape,
    Producer,
    ProducerKind,
    ProducerShape,
)
from .exceptions import EmbeddedRunFailed, InnerRootRequired

__all__ = [
    "Producer",
    "Body",
    "ContextBody",
    "EmbeddedShape",
    "ProducerKind",
    "ProducerShape",
    "EmbeddedRunFailed",
    "InnerRootRequired",
]
```

`src/substrate/producer/failure.py`, lines 3–15, old:

```python
"""failure — `on_failure`, the Decorator that declares what a failed Producer body means (stage 9).

A Producer body is an async generator function: it takes the trigger's input and yields events.
Most bodies let an exception propagate, and the kernel turns it into `ProducerFailed`. A body that
must keep its round going (a drafter whose missing Candidate would leave the round one verdict short
of N) used to catch the exception inline and yield a failure-marked normal event. That choice was
buried inside the body. `on_failure(body, emit=...)` names it: the body is written to raise, and the
Decorator holds the failure path.

Built on the public body interface only (`Callable[[input], AsyncIterator[event]]`); it imports
nothing from the kernel. It catches `Exception`, never `BaseException`, so cancellation and
`GeneratorExit` pass through.
"""
```

New:

```python
"""`on_failure`, which wraps a Producer body so that an exception becomes one declared event."""
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import substrate.producer as p; assert set(p.__all__) == {'Producer', 'Body', 'ContextBody', 'EmbeddedShape', 'ProducerKind', 'ProducerShape', 'EmbeddedRunFailed', 'InnerRootRequired'}"` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/__init__.py src/substrate/producer/failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/__init__.py src/substrate/producer/failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/producer/__init__.py src/substrate/producer/failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/__init__.py src/substrate/producer/failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "producer/__init__.py or producer/failure.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_on_failure.py tests/kernel/test_producer_runs_from_declaration.py tests/test_public_api.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files meet the form, and the checks return 0.

## notes

The `# NOTE:` comment in `failure.py` stays. `ProducerFactory` is left at `producer/definition.py`: only a test imports it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

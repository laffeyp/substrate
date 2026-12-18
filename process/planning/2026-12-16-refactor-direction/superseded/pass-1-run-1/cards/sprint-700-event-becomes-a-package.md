# Sprint 700 — `event.py` becomes the package `event/`

```yaml
---
id: 700
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `61e620a5`.

## scope

Move `src/substrate/event.py` with `git mv` to `src/substrate/event/_event.py`, unchanged, and add `src/substrate/event/__init__.py`, which imports the 27 public names the module defines from `._event` and lists them in `__all__`. The module path `substrate.event` and every name imported from it keep working. The property to check: `substrate.event` is a package, its `__all__` is the 27 names, and each name in it is the object `substrate.event._event` defines.

## prerequisites

- none (substrate `61e620a5`, every earlier card built)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/event.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/event.py`

### Invariants

- `process/signals/current.json` is not modified.
- The moved file's text is not changed: `event.py` imports nothing relative, so no import line moves a dot.
- No file other than the two named changes. `pyproject.toml` is not changed: its contracts name `substrate.event`, which import-linter reads as the package and every module under it.

## artifact contract

### Files created

- `src/substrate/event/__init__.py`

### Files modified

- `src/substrate/event.py` (moved to `src/substrate/event/_event.py`, text unchanged)

### Steps

1. `mkdir src/substrate/event`
2. `git mv src/substrate/event.py src/substrate/event/_event.py`
3. Create `src/substrate/event/__init__.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Event part: its public names, from the private modules beside this file."""

from ._event import (
    FAILURE_KINDS,
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    LIFECYCLE_KINDS,
    LIFECYCLE_SCHEMA_VERSION,
    PREDICATE_QUARANTINED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RESERVED_PREFIX,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    VOCAB_VERSION,
    BlobRef,
    Event,
    InvalidReason,
    ProducerRef,
    RunFailureReason,
    RunPhase,
    RunStatus,
    Subscription,
    build_envelope,
    is_reserved,
)

__all__ = [
    "ProducerRef",
    "BlobRef",
    "Event",
    "Subscription",
    "build_envelope",
    "VOCAB_VERSION",
    "InvalidReason",
    "RESERVED_PREFIX",
    "RUN_STARTED",
    "TRIGGER_FIRED",
    "INPUT_BUILD_FAILED",
    "PRODUCER_STARTED",
    "PRODUCER_EMITTED_INVALID",
    "PRODUCER_COMPLETED",
    "PRODUCER_FAILED",
    "PRODUCER_CANCELLED",
    "INJECTION_APPLIED",
    "PREDICATE_QUARANTINED",
    "TERMINATION_MATCHED",
    "RUN_FINALISED",
    "LIFECYCLE_SCHEMA_VERSION",
    "LIFECYCLE_KINDS",
    "is_reserved",
    "RunStatus",
    "RunFailureReason",
    "FAILURE_KINDS",
    "RunPhase",
]
```

### Content assertions

- `test ! -e src/substrate/event.py` returns 0.
- `test -f src/substrate/event/_event.py` returns 0.
- `sh -c "git add -A src/substrate/event && git diff --cached -M --name-status | grep -q '^R100[[:space:]]src/substrate/event.py[[:space:]]src/substrate/event/_event.py$'"` returns 0 (git records the move as a rename of an unchanged file).
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.event as e, substrate.event._event as b; assert hasattr(e, '__path__'); assert len(e.__all__) == 27 == len(set(e.__all__)); assert all(getattr(e, n) is getattr(b, n) for n in e.__all__); assert {n for n in vars(b) if not n.startswith('_') and n not in ('annotations', 'StrEnum', 'Any', 'Struct')} == set(e.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/__init__.py src/substrate/event/_event.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/__init__.py src/substrate/event/_event.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/event/__init__.py src/substrate/event/_event.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

The `--collect-only` command imports every test module, so an importer the move breaks fails it.

## observation contract

- No record changes by design. Conformance, the run records, the full suite and the project-wide gates run once at the pass close (checklist G), not here (direction 25).

## done criteria

`substrate.event` is a package whose `__init__.py` states its 27 public names, the code sits in `event/_event.py` with its history, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Event. The package's `__all__` lists the names `event.py` defines; it had no `__all__` before, so every public name it defined was its export (Settled 2).
- Cards 701 and 702 copy Subscription and the kind vocabulary to their own private modules; card 703 removes the copies from `_event.py`.
- No path collides: no `src/substrate/event/` exists at `61e620a5`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

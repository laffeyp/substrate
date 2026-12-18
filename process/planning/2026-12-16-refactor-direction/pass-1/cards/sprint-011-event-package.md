# Sprint 011 — `event.py` becomes the package `event/`

---
id: 011
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `src/substrate/event.py` to `src/substrate/event/event.py` and create `src/substrate/event/__init__.py`, which exports the five names the old module exported. This finishes `event/event.py`; card 045 adds the kind strings to the face. The checkable property: `substrate.event` is a package that states its names, and every importer of `substrate.event` keeps working.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree" and "Package faces"
- `src/substrate/event.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the field order of `Event`, `ProducerRef`, `BlobRef` and the key order of `build_envelope` are unchanged, so every recorded byte is unchanged
- `event/event.py` imports only `msgspec`, so no import cycle passes through `event/`

## artifact contract

### Files created

- `src/substrate/event/__init__.py`
- `src/substrate/event/event.py`, moved from `src/substrate/event.py`

### Files modified

- none

### Edits

Run `mkdir -p src/substrate/event` and `git mv src/substrate/event.py src/substrate/event/event.py`.

`src/substrate/event/event.py`, lines 3–10, old:

```python
"""The on-disk envelope and its sub-structures — the canonical home for the
core data types (WORKING_AGREEMENT canonical home registry).

Frozen msgspec Structs. The envelope field set is technical spec §3.4; the public
signatures mirror technical spec §16. Frozen is load-bearing: it is how the runtime
enforces input immutability "by construction" (F-PROD-3) — mutating a frozen Struct
raises AttributeError (verified against msgspec 0.21.1).
"""
```

New:

```python
"""The Event, the references it carries, its envelope, and the Subscription that matches it."""
```

Create `src/substrate/event/__init__.py`:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Event part: the Event, its references, its envelope, and the Subscription."""

from .event import BlobRef, Event, ProducerRef, Subscription, build_envelope

__all__ = ["BlobRef", "Event", "ProducerRef", "Subscription", "build_envelope"]
```

### Content assertions

- `test ! -e src/substrate/event.py` returns 0
- `grep -q "^class Event(Struct, frozen=True):" src/substrate/event/event.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/event.py src/substrate/event/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/event.py src/substrate/event/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/event/event.py src/substrate/event/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/event/event.py src/substrate/event/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "event/event.py or event/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_event_types.py tests/kernel/test_subscription_index.py tests/kernel/test_typed_topology.py tests/record/test_encoding.py tests/record/test_record_read_model.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`event/` replaces `event.py`, `substrate.event` gives the same five names, and the checks return 0.

## notes

The two `# NOTE:` comments in the module move with it. `pyproject.toml` needs no change: its contracts name `substrate.event`, which is now the package and covers its modules.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

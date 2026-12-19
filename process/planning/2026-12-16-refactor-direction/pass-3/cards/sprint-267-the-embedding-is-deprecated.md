---
id: 267
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 267 — the embedding is marked deprecated where it is defined

## scope

The docstring of `producer/embedded.py` says that the form is deprecated, and the comment under it, comment 13, goes. No code changes.

## prerequisites

- 010, 063, 135 (change other lines of the file)
- 150 (gives the form that replaces it)
- 158 (marks `Embedded`, `EmbeddedInput` and `embedded_substrate` deprecated in `docs/api.md`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the table of public forms and the gate
- `src/substrate/producer/embedded.py`
- `src/substrate/producer/topology_producer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Embedded`, `EmbeddedSubstrate`, `EmbeddedInput` and `embedded_substrate` keep working.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/embedded.py`

### Edits

**`src/substrate/producer/embedded.py`**, lines 3–9 at `09bec2f0`, which no earlier card changes. Old:

```python
"""A Producer that runs an inner Runtime at its own record root and yields the exported events."""

# NOTE: This seems like an idea that's also over complicated. The comment above has a lot of detail
# for something that's like very simple... That tells me that this inner and outer distinction is
# probably not necessary. It probably just follows from the core substrate ideas... or could be made
# much simpler.
from __future__ import annotations
```

New:

```python
"""The deprecated form of `topology_producer`: a Producer that runs an inner Runtime."""

from __future__ import annotations
```

### Content assertions

- `sh -c '! grep -n "NOTE" src/substrate/producer/embedded.py'`
- `grep -q "The deprecated form of" src/substrate/producer/embedded.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: the docstring says what the module holds, in one sentence.

## done criteria

A reader of `producer/embedded.py` learns that the form is deprecated and what replaces it.

## notes

This is comment 13, which the plan gives to passes 3 and 6. Card 150 does what it asks: a Topology runs inside a Producer, as a Producer. Pass 6 removes the module.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

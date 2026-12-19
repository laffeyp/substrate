---
id: 264
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 264 — `Subscription` is marked deprecated where it is defined

## scope

The docstrings of `event/event.py` and `event/__init__.py` say that `Subscription` is deprecated, and the comment over the class, comment 7, goes. The class does not change.

## prerequisites

- 011, 081 (change `event/__init__.py`)
- 121, 122, 137 (the Bus finds its parts by their own `kinds`)
- 144 (removes the old subscription index)
- 158 (marks `Subscription` deprecated in `docs/api.md`)
- 244 (removes the last use of it in `topology/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `Subscription`
- `src/substrate/event/event.py`
- `src/substrate/event/__init__.py`
- `src/substrate/view/view.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `from substrate.event import Subscription` keeps working, and the class keeps its fields and methods.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/event/event.py`
- `src/substrate/event/__init__.py`

### Edits

**`src/substrate/event/event.py`**, line 3. Old:

```python
"""The Event, the references it carries, and the Subscription that matches it."""
```

New:

```python
"""The Event and the references it carries, and the deprecated Subscription of old Views."""
```

**`src/substrate/event/event.py`**, lines 32–34. Old:

```python
# NOTE: It is not yet clear what this abstraction is for... there is not concept of "subscription"
# in the Topology design... this may be a stray concept we need to clean up eventually.
class Subscription(Struct, frozen=True):
```

New:

```python
class Subscription(Struct, frozen=True):
```

**`src/substrate/event/__init__.py`**, line 3. Old:

```python
"""The Event part: the Event, the lifecycle events, the Subscription and the kind strings."""
```

New:

```python
"""The Event part: the Event, the lifecycle events, the kinds and the deprecated Subscription."""
```

### Content assertions

- `sh -c '! grep -n "NOTE" src/substrate/event/event.py'`
- `grep -q "deprecated Subscription" src/substrate/event/event.py`
- `grep -q "deprecated Subscription" src/substrate/event/__init__.py`
- `sh -c '! git grep -nw Subscription -- src/substrate/bus src/substrate/topology src/substrate/trigger src/substrate/route src/substrate/runtime'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/event.py src/substrate/event/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/event.py src/substrate/event/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/event tests/test_public_api.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: each docstring says what the module holds.

## done criteria

A reader of `event/event.py` learns that `Subscription` is deprecated, and no part of a run names it.

## notes

This is comment 7. Its answer is that the concept goes: what a View, a Trigger or a Route listens to is its own `on`.

The class itself cannot go in this pass. The old form of a View, `View(name, make, decode)`, reads a `Subscription` from the object `make` returns; the plan keeps that form until pass 6. In the library it is named after this pass only in `view/view.py`, `view/standard.py`, the two faces and one example, `spec_references/pipeline.py`. substrate-ui imports it in `substrate_boundary.py:16`, `topologies/session/views/projections.py`, `gen_demo_records.py` and one test until pass 5.

The plan's list of what pass 6 removes does not name `Subscription`; `DECK-closing.md` reports it.

The docstring is where the mark goes, as in the old module paths: no comment stands below the top of a file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

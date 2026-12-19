---
id: 266
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 266 — `Fragment` is marked deprecated where it is defined

## scope

The docstring of `topology/topology.py` says that `Fragment` is deprecated, and the comment over the class, comment 4, goes. The class does not change.

## prerequisites

- 153, 154 (give the form that replaces a `Fragment`)
- 158 (marks `Fragment` deprecated in `docs/api.md`)
- 244 (writes the docstring quoted below)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the table of public forms and the gate
- `src/substrate/topology/topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Fragment` and `Topology.as_fragment` keep working.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/topology.py`

### Edits

**`src/substrate/topology/topology.py`**, line 3, as card 244 leaves it. Old:

```python
"""Topology, Initial and Fragment: a run's declaration, its checks, its description and its run."""
```

New:

```python
"""Topology and Initial: a run's declaration, its checks and its run. Fragment is deprecated."""
```

**`src/substrate/topology/topology.py`**, the comment over `Fragment`. Old:

```python
# NOTE: The idea of a Fragment is completely uneccessary. Eventually this will be removed, and we
# can just pass arount the Topology itself instead of this indirection.
@_dc(frozen=True)
class Fragment:
```

New:

```python
@_dc(frozen=True)
class Fragment:
```

### Content assertions

- `sh -c '! grep -n "NOTE" src/substrate/topology/topology.py'`
- `grep -q "Fragment is deprecated" src/substrate/topology/topology.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: the docstring says what the module holds.

## done criteria

A reader of `topology/topology.py` learns that `Fragment` is deprecated.

## notes

This is comment 4. Cards 153 and 154 do what it asks, "we can just pass arount the Topology itself instead of this indirection"; pass 6 removes the class. No earlier card removes the comment or marks the class in its module, as the cards for the other old forms do.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

---
id: 131
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 131 — the Topology is in `topology/topology.py`

## scope

`topology/topology.py` is created from the whole text of `topology/definition.py`, which holds `Topology`, `Initial` and `Fragment`. The old module gives the three from there, so every import of `topology.definition` gets the same classes.

## prerequisites

- 010, 068 (change `topology/definition.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/topology/definition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.topology.definition.Topology` is `substrate.topology.topology.Topology`.
- The run records do not change.

## artifact contract

### Files created

- `src/substrate/topology/topology.py`

### Files modified

- `src/substrate/topology/definition.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/topology/topology.py`**, the whole new file: every line of `src/substrate/topology/definition.py` as card 068 leaves it, from the first licence line to the last line, `    return call`, with no change. `cp src/substrate/topology/definition.py src/substrate/topology/topology.py`, run before the next edit, gives it.

**`src/substrate/topology/definition.py`**, from line 3 to the end of the file, as card 068 leaves it. Old: every line from

```python
"""Topology, Initial and Fragment: a run's declaration, its Registration and its description."""
```

to the last line,

```python
    return call
```

New:

```python
"""The old path of `topology/topology.py`, deprecated and kept for the modules that import it."""

from .topology import Fragment, Initial, Topology

__all__ = ["Fragment", "Initial", "Topology"]
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree. Old:

```
    join.py
    registration.py
  record/
```

New:

```
    join.py
    registration.py
    topology.py
  record/
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate.topology import definition as old, topology as new; raise SystemExit(any(getattr(old, name) is not getattr(new, name) for name in old.__all__))"`
- `grep -q "^class Topology:$" src/substrate/topology/topology.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/topology.py src/substrate/topology/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/topology.py src/substrate/topology/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/producer tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the text moves and is not written again.
- 17: the module takes the name of what it holds, as `bus/bus.py` does.

## done criteria

`Topology`, `Initial` and `Fragment` are defined in `topology/topology.py`, and the old path gives the same classes.

## notes

The card does not print the 290 lines it moves, as card 073 does not print what it removes. The later cards quote the lines they change. `grep -rnE "topology\.definition import|topology import definition"` over both repositories finds no importer of any other name.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.

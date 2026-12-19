---
id: 224
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 224 — the faces of `topologies/` name `best_of_n_topology`

## scope

`topologies/best_of_n/__init__.py` and `topologies/__init__.py` export `best_of_n_topology` beside the old name `best_of_n_fragment`.

## prerequisites

- 223 (adds the function)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/__init__.py`
- `src/substrate/topologies/best_of_n/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Neither face loses a name.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/best_of_n/__init__.py`
- `src/substrate/topologies/__init__.py`

### Edits

**`src/substrate/topologies/best_of_n/__init__.py`**, lines 3–8, the rest of the file. Old:

```python
"""The best-of-N loop: the Fragment that runs it and the events it records."""

from .contracts import Candidate, Draft, Exhausted, Solved, Verdict
from .topology import best_of_n_fragment

__all__ = ["Candidate", "Draft", "Exhausted", "Solved", "Verdict", "best_of_n_fragment"]
```

New:

```python
"""The best-of-N loop: the Topology to include, its deprecated old name, and its events."""

from .contracts import Candidate, Draft, Exhausted, Solved, Verdict
from .topology import best_of_n_fragment, best_of_n_topology

__all__ = [
    "Candidate",
    "Draft",
    "Exhausted",
    "Solved",
    "Verdict",
    "best_of_n_fragment",
    "best_of_n_topology",
]
```

**`src/substrate/topologies/__init__.py`**, line 5. Old:

```python
from .best_of_n import best_of_n_fragment
```

New:

```python
from .best_of_n import best_of_n_fragment, best_of_n_topology
```

**`src/substrate/topologies/__init__.py`**, line 11, in `__all__`. Old:

```python
    "best_of_n_fragment",
```

New:

```python
    "best_of_n_fragment",
    "best_of_n_topology",
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate import topologies; raise SystemExit(topologies.best_of_n_topology is not topologies.best_of_n_fragment)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/__init__.py src/substrate/topologies/best_of_n/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/__init__.py src/substrate/topologies/best_of_n/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/best_of_n tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: each package states its public names.

## done criteria

Both faces give the new name and the old.

## notes

`best_of_n_fragment` goes in pass 6, with `Fragment`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

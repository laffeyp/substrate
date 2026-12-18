# Sprint 349 — finish `test_recursive_decomposition.py` and `test_recursive_decomposition_declared.py`

---
id: 349
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/test_recursive_decomposition.py` and `tests/examples/test_recursive_decomposition_declared.py` each open with one sentence saying what it tests, with no sprint number.

## prerequisites

- none

## context_files

- `tests/examples/test_recursive_decomposition.py`
- `tests/examples/test_recursive_decomposition_declared.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the two files above

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_recursive_decomposition.py`
- `tests/examples/test_recursive_decomposition_declared.py`

### Edits

`tests/examples/test_recursive_decomposition.py`, lines 3–8, old:

```python
"""Recursive decomposition topology — CI MODE structural tests (Sprint 132).

Deterministic planner + solvers, asserting: ONE Trigger spawns solvers at every depth (the
recursive-Trigger property), depth is carried correctly down the tree, and the depth budget
contains a runaway solver on the log (DepthBudgetExceeded), bounding the recursion.
"""
```

New:

```python
"""Tests that one Trigger spawns solvers at every depth and the depth budget stops a runaway."""
```

`tests/examples/test_recursive_decomposition_declared.py`, lines 3–8, old:

```python
"""Sprint 378 — recursive_decomposition is a frozen ``Topology`` declaration with pinned names.

Producer kinds and Trigger ids are pinned to a closed `_Vocab` enum because the committed record and
`test_recursive_decomposition_topology` read them as a contract. The record-level guard (recursive
spawns included) is the golden master (`test_golden_master_18_360`).
"""
```

New:

```python
"""Tests that recursive decomposition is a Topology with pinned Producer kinds and Trigger ids."""
```

### Content assertions

- `grep -qxF '"""Tests that one Trigger spawns solvers at every depth and the depth budget stops a runaway."""' tests/examples/test_recursive_decomposition.py` returns 0
- `grep -qxF '"""Tests that recursive decomposition is a Topology with pinned Producer kinds and Trigger ids."""' tests/examples/test_recursive_decomposition_declared.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files open with their sentence and their tests pass.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

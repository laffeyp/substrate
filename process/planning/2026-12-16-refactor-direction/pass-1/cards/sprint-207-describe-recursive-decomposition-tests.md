# Sprint 207 — `tests/examples/test_recursive_decomposition.py` and `tests/examples/test_recursive_decomposition_declared.py` open with one plain sentence

```yaml
---
id: 207
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. No card of 054–108 changes either file.

## scope

Replace the module docstring of `tests/examples/test_recursive_decomposition.py` (lines 3–8) and of `tests/examples/test_recursive_decomposition_declared.py` (lines 3–8) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 is unchanged, and both files still collect and pass the same tests.

## prerequisites

- none. Deck order: this card runs after 206.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/test_recursive_decomposition.py` (98 lines)
- `tests/examples/test_recursive_decomposition_declared.py` (28 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_recursive_decomposition.py` keeps its four test functions and `test_recursive_decomposition_declared.py` its one.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_recursive_decomposition.py`
- `tests/examples/test_recursive_decomposition_declared.py`

### Steps

1. In `tests/examples/test_recursive_decomposition.py`, replace lines 3–8 with one line.

   Old lines 3–8:

```python
"""Recursive decomposition topology — CI MODE structural tests (Sprint 132).

Deterministic planner + solvers, asserting: ONE Trigger spawns solvers at every depth (the
recursive-Trigger property), depth is carried correctly down the tree, and the depth budget
contains a runaway solver on the log (DepthBudgetExceeded), bounding the recursion.
"""
```

   New line 3:

```python
"""Tests that one Trigger spawns solvers at every depth and the depth budget stops a runaway."""
```

2. In `tests/examples/test_recursive_decomposition_declared.py`, replace lines 3–8 with one line.

   Old lines 3–8:

```python
"""Sprint 378 — recursive_decomposition is a frozen ``Topology`` declaration with pinned names.

Producer kinds and Trigger ids are pinned to a closed `_Vocab` enum because the committed record and
`test_recursive_decomposition_topology` read them as a contract. The record-level guard (recursive
spawns included) is the golden master (`test_golden_master_18_360`).
"""
```

   New line 3:

```python
"""Tests that recursive decomposition is a Topology with pinned Producer kinds and Trigger ids."""
```

After the steps, `test_recursive_decomposition.py` has 93 lines and `test_recursive_decomposition_declared.py` 23.

### Content assertions

- `grep -cxF '"""Tests that one Trigger spawns solvers at every depth and the depth budget stops a runaway."""' tests/examples/test_recursive_decomposition.py` prints `1`.
- `grep -cxF '"""Tests that recursive decomposition is a Topology with pinned Producer kinds and Trigger ids."""' tests/examples/test_recursive_decomposition_declared.py` prints `1`.
- `sed -n 5p tests/examples/test_recursive_decomposition.py` prints `import pytest`.
- `sed -n 5p tests/examples/test_recursive_decomposition_declared.py` prints `from __future__ import annotations`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py` prints `1` for each file.
- `sh -c "! grep -nE 'Sprint|golden_master_18' tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/examples/test_recursive_decomposition.py` prints `4`.
- `grep -cE '^(async )?def test_' tests/examples/test_recursive_decomposition_declared.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command above reports `5 passed` (run at `76feb96b`).
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their five tests, and every command above returns 0.

## notes

- Gap-B entries 107 and 108: `test_recursive_decomposition.py` cites "sprint 1" (from "Sprint 132"), `test_recursive_decomposition_declared.py` "sprint 3" (from "Sprint 378").
- The old docstrings named `test_golden_master_18_360` and `test_recursive_decomposition_topology`, neither of which is a test name in the tree; they leave with the docstrings.
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 277 — the recursive-decomposition example opens with one plain sentence

```yaml
---
id: 277
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/examples/recursive_decomposition.py`.

## scope

Replace the module docstring of `src/substrate/examples/recursive_decomposition.py` (lines 3–21, which cite "Sprint 132" and "kernel Decision #17") with one plain sentence saying what the file does. The property to check: the module docstring is one line, equal to the sentence below, and the four test modules that build the topology pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/recursive_decomposition.py` (172 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed. The file has no NOTE comment.
- No line after the docstring changes. No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/recursive_decomposition.py`

### Steps

1. Replace lines 3–21 (19 lines) with one line.

   Old (first and last lines of the block; every line from 3 to 21 goes):

```python
"""Recursive decomposition topology — planner spawning solvers spawning solvers (Sprint 132).
...
tries to recurse past the budget is stopped at the boundary.
"""
```

   New:

```python
"""A planner's subtasks fire solvers that may spawn further subtasks, bounded by a depth budget."""
```

   The file becomes 154 lines; line 5 is `from __future__ import annotations`.

### Content assertions

- `sed -n 3p src/substrate/examples/recursive_decomposition.py` prints `"""A planner's subtasks fire solvers that may spawn further subtasks, bounded by a depth budget."""`.
- `sed -n 5p src/substrate/examples/recursive_decomposition.py` prints `from __future__ import annotations`.
- `test "$(wc -l < src/substrate/examples/recursive_decomposition.py | tr -d ' ')" = 154` returns 0.
- `sh -c "! grep -niE 'sprint|decision #' src/substrate/examples/recursive_decomposition.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/recursive_decomposition.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/recursive_decomposition.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/recursive_decomposition.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py tests/examples/test_topology_pressure.py tests/examples/test_topology_replay.py -q`

## observation contract

- No record changes by design. The record comparison runs at chunk close (checklist G).

## done criteria

The file opens, after the license header, with one plain sentence saying what it does, and every command above returns 0.

## notes

- 99 columns, under `max-doc-length = 100`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

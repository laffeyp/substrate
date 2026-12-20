---
id: 162
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 162 — the coding flow stands with the example topologies

## scope

`src/substrate/topologies/coding_flow/` becomes `example_topologies/coding_flow/`, with its modules unchanged, and its tests follow. Every import and every setting that names the folder follow in the same commit. Nothing stays at the old path, because substrate-ui imports nothing from it.

## prerequisites

- 161 (makes `example_topologies/`)
- 112, 113 (change the imports of its tests)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree", "The example topologies" and "The examples"
- `pyproject.toml`, as card 161 leaves it
- `src/substrate/topologies/__init__.py`
- `src/substrate/topologies/coding_flow/topology.py`
- `tests/topologies/coding_flow/test_coding_flow.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No function of the folder changes. `coding_flow_topology` keeps `task`, `responders`, `n`, `max_rounds`, `timeout`, `environment` and `deterministic`.
- The committed records do not change.

## artifact contract

### Files created

- `example_topologies/coding_flow/`, by `git mv`
- `tests/example_topologies/coding_flow/`, by `git mv`

### Files modified

- `src/substrate/topologies/__init__.py`, `example_topologies/__init__.py`
- `pyproject.toml`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, two trees (checklist F4)
- `tests/example_topologies/coding_flow/test_coding_flow.py`, one test
- every file that imports the folder, by the command of step 2

### Edits

Run from the root of the repository, in this order.

1. The move:

```
git mv src/substrate/topologies/coding_flow example_topologies/coding_flow
git mv tests/topologies/coding_flow tests/example_topologies/coding_flow
```

2. The imports, the relative imports of what moved, and one path in a document:

```
git grep -lz 'substrate\.topologies\.coding_flow' -- ':(exclude)process' |
  xargs -0 perl -pi -e 's/\bsubstrate\.topologies\.coding_flow\b/example_topologies.coding_flow/g'
perl -pi -e 's/^from \.\.\.(?=[a-z])/from substrate./; s/^from \.\.best_of_n/from substrate.topologies.best_of_n/' example_topologies/coding_flow/topology.py
perl -pi -e 's#src/substrate/topologies/coding_flow/#example_topologies/coding_flow/#g' docs/adding-a-topology.md
```

3. **`src/substrate/topologies/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The reusable topologies: best-of-N, code review and the tool loop."""

from .best_of_n import best_of_n_fragment, best_of_n_topology
from .code_review import code_review_topology
from .tool_loop import tool_loop_topology

__all__ = [
    "best_of_n_fragment",
    "best_of_n_topology",
    "code_review_topology",
    "tool_loop_topology",
]
```

4. **`example_topologies/__init__.py`**. Old:

```python
    "code_synthesis",
    "command_line",
```

New:

```python
    "code_synthesis",
    "coding_flow",
    "command_line",
```

5. **`test_coding_flow.py`**, the last test. Old:

```python
def test_no_coding_flow_record_site_writes_a_repr() -> None:
    assert not sites_writing_a_repr(["topologies/coding_flow/topology.py"])
```

New:

```python
def test_no_coding_flow_record_site_writes_a_repr(repository_root) -> None:
    folder = repository_root / "example_topologies"

    assert not sites_writing_a_repr(["coding_flow/topology.py"], folder)
```

6. **`FORM-substrate.md`**. In "The target tree" the line goes:

```
    coding_flow/topology.py
```

In the tree of "The examples". Old:

```
  conversation/
    __init__.py
    events.py
```

New:

```
  coding_flow/
    __init__.py
    gate.py
    task.py
    topology.py
  conversation/
    __init__.py
    events.py
```

7. **`pyproject.toml`**. The ignores. Old:

```toml
"src/substrate/topologies/**" = ["ANN401"]
```

New:

```toml
"src/substrate/topologies/**" = ["ANN401"]
"example_topologies/coding_flow/**" = ["ANN401"]
```

The contract "an example topology imports no other but the engine it configures". Old:

```toml
  "example_topologies.** -> example_topologies.conversation.**",
]
```

New:

```toml
  "example_topologies.** -> example_topologies.conversation.**",
  "example_topologies.code_evolution.** -> example_topologies.coding_flow.**",
]
```

8. The format:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

### Content assertions

- `sh -c '! git grep -nE "substrate[./]topologies[./]coding_flow" -- ":(exclude)process"'`
- `sh -c 'test ! -e src/substrate/topologies/coding_flow && test ! -e tests/topologies/coding_flow'`
- `sh -c '! grep -nE "^from \.\." example_topologies/coding_flow/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/coding_flow tests/example_topologies/code_evolution tests/example_topologies/test_committed_records.py tests/test_structure.py research/tests/assay/test_assay_coding.py research/tests/assay/test_coding_problems.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 9: the example topologies stand above the core. `coding_flow` still reads the best-of-N engine at its old path, which card 163 moves.
- 10: the tests follow the folder.

## done criteria

The coding flow is defined once, in `example_topologies/`.

## notes

The ignore is this folder's old one at its new path, and card 166 takes it out. `code_evolution/` uses the gate and the task, as the form says, so the contract names it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One folder moves whole, one concept.

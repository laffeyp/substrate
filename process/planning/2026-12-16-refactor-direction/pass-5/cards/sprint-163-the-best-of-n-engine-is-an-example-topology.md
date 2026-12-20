---
id: 163
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 163 — the best-of-N engine stands with the example topologies

## scope

`src/substrate/topologies/best_of_n/` becomes `example_topologies/best_of_n/`, its `contracts.py` becomes `events.py`, and its tests follow. Every import and every setting that names the folder follow in the same commit. Nothing stays at the old path, because substrate-ui imports nothing from it.

## prerequisites

- 162 (moves `coding_flow/`, which uses the engine)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree", "The example topologies" and "The examples"
- `pyproject.toml`, as card 162 leaves it
- `src/substrate/topologies/__init__.py`, as card 162 leaves it
- `src/substrate/topologies/best_of_n/`, its three modules

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No function and no event of the folder changes. `Draft`, `Candidate`, `Verdict`, `Solved` and `Exhausted` keep their fields, and records read as before.
- The committed records do not change.

## artifact contract

### Files created

- `example_topologies/best_of_n/`, by `git mv`
- `tests/example_topologies/best_of_n/`, by `git mv`

### Files modified

- `src/substrate/topologies/__init__.py`, `example_topologies/__init__.py`
- `pyproject.toml`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, two trees (checklist F4)
- every file that imports the folder, by the command of step 2

### Edits

Run from the root of the repository, in this order.

1. The move:

```
git mv src/substrate/topologies/best_of_n example_topologies/best_of_n
git mv example_topologies/best_of_n/contracts.py example_topologies/best_of_n/events.py
git mv tests/topologies/best_of_n tests/example_topologies/best_of_n
```

2. The imports, and the relative imports of what moved:

```
git grep -lz 'substrate\.topologies\.best_of_n' -- ':(exclude)process' |
  xargs -0 perl -pi -e 's/\bsubstrate\.topologies\.best_of_n\.contracts\b/example_topologies.best_of_n.events/g; s/\bsubstrate\.topologies\.best_of_n\b/example_topologies.best_of_n/g'
perl -pi -e 's/^from \.\.\.(?=[a-z])/from substrate./; s/^from \.contracts /from .events /' example_topologies/best_of_n/__init__.py example_topologies/best_of_n/topology.py
```

3. **`src/substrate/topologies/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The reusable topologies: code review and the tool loop."""

from .code_review import code_review_topology
from .tool_loop import tool_loop_topology

__all__ = ["code_review_topology", "tool_loop_topology"]
```

4. **`example_topologies/__init__.py`**. Old:

```python
    "adversarial_pair",
    "best_of_n_verified",
```

New:

```python
    "adversarial_pair",
    "best_of_n",
    "best_of_n_verified",
```

5. **`FORM-substrate.md`**. In "The target tree" the line goes:

```
    best_of_n/topology.py
```

In the tree of "The examples". Old:

```
  best_of_n_verified/
    __init__.py
```

New:

```
  best_of_n/
    __init__.py
    events.py
    topology.py
  best_of_n_verified/
    __init__.py
```

6. **`pyproject.toml`**. The ignores. Old:

```toml
"example_topologies/coding_flow/**" = ["ANN401"]
```

New:

```toml
"example_topologies/best_of_n/**" = ["ANN401"]
"example_topologies/coding_flow/**" = ["ANN401"]
```

The contract "an example topology imports no other but the engine it configures". Old:

```toml
  "example_topologies.code_evolution.** -> example_topologies.coding_flow.**",
]
```

New:

```toml
  "example_topologies.best_of_n_verified.** -> example_topologies.best_of_n",
  "example_topologies.code_evolution.** -> example_topologies.coding_flow.**",
  "example_topologies.coding_flow.** -> example_topologies.best_of_n",
  "example_topologies.coding_flow.** -> example_topologies.best_of_n.**",
]
```

7. The format:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

### Content assertions

- `sh -c '! git grep -nE "substrate\.topologies\.best_of_n|best_of_n\.contracts" -- "*.py"'`
- `sh -c 'test ! -e src/substrate/topologies/best_of_n && test ! -e tests/topologies/best_of_n && test ! -e example_topologies/best_of_n/contracts.py'`
- `uv run --locked --extra dev --python 3.12 python -c 'from example_topologies.best_of_n.events import Candidate, Draft, Exhausted, Solved, Verdict; assert Verdict.__struct_fields__ == ("round", "slot", "passed", "returncode", "summary", "source")'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" tests/example_topologies/best_of_n tests/example_topologies/best_of_n_verified tests/example_topologies/coding_flow tests/example_topologies/test_committed_records.py tests/test_structure.py research/tests/assay research/tests/swebench/solver` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 9: the contract names the two that configure the engine.
- 17: the module is named for what it holds, the events.

## done criteria

The engine is defined once, in `example_topologies/`.

## notes

`git grep` finds no import of the engine in substrate-ui at `c8944615`. The engine has no command, CI configuration or record, as the form says. The two papers under `docs/cradle-x-substrate/` that name the old path are dated, and `closing` reads them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One folder moves whole, one concept.

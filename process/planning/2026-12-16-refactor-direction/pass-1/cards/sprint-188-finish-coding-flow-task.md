---
id: 188
status: pending
phase: 1
pass_kind: docs
---

# Sprint 188 — finish the coding flow's task

## scope

Finish `src/substrate/topologies/coding_flow/task.py`: it opens with one plain sentence that says what the module holds. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/coding_flow/task.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No code line changes; the spec, test and candidate texts stay byte for byte.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/coding_flow/task.py`

### Edits

**`src/substrate/topologies/coding_flow/task.py`**, lines 3–11. Old:

```
"""The coding task the flow builds + validates. A task is shape-agnostic: a spec for the drafters, a
free-form GATE command, a set of fixed `fixtures` always written into the sandbox (here the test
file the candidate is validated against), and — for CI — canned good/buggy candidate responses so
the deterministic mode exercises a REAL gate run without a model.

The demo task: a small multi-file Python module — an in-memory key-value store (`store.py`) plus a
command router (`router.py`) — validated by `ruff check . && mypy . && pytest`. Multi-file, a real
multi-check gate, in-ecosystem (no extra toolchain).
"""
```

New:

```
"""The coding flow's task: a spec, a gate command, fixed files, and the demo key-value store."""
```

### Content assertions

- `grep -qxF "\"\"\"The coding flow's task: a spec, a gate command, fixed files, and the demo key-value store.\"\"\"" src/substrate/topologies/coding_flow/task.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/coding_flow/task.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/coding_flow/task.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topologies/coding_flow/task.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/coding_flow/task.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topologies/coding_flow/task.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_declared.py -m "not realmodel"` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The module opens with its one sentence, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

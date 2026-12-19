---
id: 196
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 196 — the task the old tests of code evolution shared goes

## scope

`tests/examples/code_evolution_task.py` is removed. Nothing imports it once cards 194 and 195 have removed its two users.

## prerequisites

- 194, 195 (remove the files that import it)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/examples/code_evolution_task.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/code_evolution_task.py`, removed

### Edits

**`tests/examples/code_evolution_task.py`**: `git rm tests/examples/code_evolution_task.py`.

### Content assertions

- `sh -c 'test ! -e tests/examples/code_evolution_task.py'`
- `sh -c '! git grep -n "code_evolution_task" -- "*.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/examples/code_evolution --collect-only -q` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.

## done criteria

The file is gone and the tests of code evolution are collected.

## notes

`test_topology.py` and `test_real_model.py` each hold the task they run. The two differ: a live model must be told what `f` returns and how to write the file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

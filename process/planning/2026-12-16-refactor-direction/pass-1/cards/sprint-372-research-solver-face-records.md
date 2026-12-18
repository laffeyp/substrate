# Sprint 372 — one-sentence docstrings for `swebench/solver/__init__.py` and `swebench/solver/records.py`

```yaml
---
id: 372
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/swebench/solver/__init__.py` and `research/swebench/solver/records.py` with one plain sentence each. `__init__.py` keeps its imports and `__all__`, so it is not empty. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/swebench/solver/__init__.py`
- `research/swebench/solver/records.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/__init__.py`
- `research/swebench/solver/records.py`

### Change 1: `research/swebench/solver/__init__.py`, lines 3–13

Old:

```python
"""swebench_solver — a vanilla non-agentic SWE-bench solver as a Substrate topology.

Design: `docs/swebench/swebench-solver-design.md`. Two plain phases, no tool use: LOCALIZE (issue +
repo -> suspect files -> edit locations) -> REPAIR (best-of-N SEARCH/REPLACE, apply to a clone,
git diff -> candidate patch, with the best-of-N and correction loop of `agents/patterns`). Graded by
the oracle in `research/swebench/oracles.py`.

Built sprint-by-sprint under SDD (process/sprints/+). The record vocabulary is locked in
`process/signals/swebench-solver-vocabulary.md`; the SEARCH/REPLACE applier (the
measurement-critical component) is `applier.py`.
"""
```

New:

```python
"""The SWE-bench solver's record types, re-exported from `records.py`."""
```

### Change 2: `research/swebench/solver/records.py`, lines 3–13

Old:

```python
"""swebench_solver records — the locked vocabulary, as frozen Structs.

Vocabulary doc: `process/signals/swebench-solver-vocabulary.md`. Registered in WORKING_AGREEMENT.

The shared best-of-N + correction records (`Draft`, `Candidate`, `Verdict`, `Solved`, `Exhausted`)
are REUSED from coding_flow as the canonical 3-consumer contract (review #57 / #58 — verified
byte-for-byte; NOT re-rolled). This module re-exports them and adds the swebench-specific LOCALIZE /
REPAIR-bridge / SELECT records that wrap the shared loop. Collections are `tuple[...]` (a frozen
record's fields are immutable — the locked vocab's `list[str]` is realized as `tuple[str, ...]` for
hash/encode stability).
"""
```

New:

```python
"""The SWE-bench solver's record types, with the shared best-of-N records re-exported."""
```

### Content assertions

- `grep -Fxq "\"\"\"The SWE-bench solver's record types, re-exported from \`records.py\`.\"\"\"" research/swebench/solver/__init__.py`
- `grep -Fxq "\"\"\"The SWE-bench solver's record types, with the shared best-of-N records re-exported.\"\"\"" research/swebench/solver/records.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/__init__.py research/swebench/solver/records.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/__init__.py research/swebench/solver/records.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/solver/__init__.py research/swebench/solver/records.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver/test_swebench_repair.py research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/test_grade_producer.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old texts cite sprints, reviews and `agents/patterns`, a path that does not exist.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.

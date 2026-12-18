# Sprint 394 — `swebench/batch_grade.py` imports its errors from their homes

```yaml
---
id: 394
status: pending
phase: 1
pass_kind: architecture
kind: finish
---
```

## scope

Make `research/swebench/batch_grade.py` import `RecordGapError` from `substrate.exceptions` and `RecordIncompleteError` from `substrate.record.exceptions`, the homes the form gives them, instead of from `substrate`. Nothing else in the file changes; its docstring is already one plain sentence.

## prerequisites

- 004 (defines `RecordGapError` in `src/substrate/exceptions.py`)
- 005 (defines `RecordIncompleteError` in `src/substrate/record/exceptions.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors (rule 6)"
- `research/swebench/batch_grade.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the one import statement changes. It stays inside `batch_grade_from_records`: `ruff-form.toml` does not apply `PLC0415` to `research/`.
- The two classes are the ones `substrate` exports, so the `except` clause at line 56 catches what it catches today.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/batch_grade.py`

### Change 1: `research/swebench/batch_grade.py`, lines 33–33

Old:

```python
    from substrate import RecordGapError, RecordIncompleteError, read_record
```

New:

```python
    from substrate import read_record
    from substrate.exceptions import RecordGapError
    from substrate.record.exceptions import RecordIncompleteError
```

### Content assertions

- `grep -Fxq '    from substrate import read_record' research/swebench/batch_grade.py`
- `grep -Fxq '    from substrate.exceptions import RecordGapError' research/swebench/batch_grade.py`
- `grep -Fxq '    from substrate.record.exceptions import RecordIncompleteError' research/swebench/batch_grade.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/batch_grade.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/batch_grade.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/batch_grade.py`
- `uv run --locked --extra dev --python 3.12 python -c "import research.swebench.batch_grade, substrate; from substrate.exceptions import RecordGapError; from substrate.record.exceptions import RecordIncompleteError; assert RecordGapError is substrate.RecordGapError and RecordIncompleteError is substrate.RecordIncompleteError"`

## observation contract

Not required: no behavior changes.

## done criteria

The file takes each error from its home, and every command returns 0.

## notes

No test covers `batch_grade.py`. The import runs only when the function is called, so the last command checks both new paths itself.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.

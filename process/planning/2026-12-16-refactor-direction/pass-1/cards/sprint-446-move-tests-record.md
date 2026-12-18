# Sprint 446 — four run-record tests move to `tests/record/`

---
id: 446
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `test_attach.py`, `test_input_check.py`, `test_locking.py` and `test_record_runs.py` from `tests/kernel/` to `tests/record/`. The checkable property: pytest collects 27 tests from the four files before and after, and they pass.

## prerequisites

- cards 001–435

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Tests (rule 10)"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no test is removed, skipped or weakened
- no line of any file changes

## artifact contract

### Files created

- none

### Files modified

- four files move to `tests/record/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/kernel/test_attach.py tests/kernel/test_input_check.py tests/kernel/test_locking.py tests/kernel/test_record_runs.py | grep -c "::")" = 27'
```

**2.** Move:

```sh
git mv tests/kernel/test_attach.py tests/kernel/test_input_check.py tests/kernel/test_locking.py tests/kernel/test_record_runs.py tests/record/
```

### Content assertions

Each returns 0.

- `test -f tests/record/test_attach.py`
- `test -f tests/record/test_input_check.py`
- `test -f tests/record/test_locking.py`
- `test -f tests/record/test_record_runs.py`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/record/test_attach.py tests/record/test_input_check.py tests/record/test_locking.py tests/record/test_record_runs.py | grep -c "::")" = 27'`
- `RUN ruff check tests/record`
- `RUN ruff format --check tests/record`
- `RUN ruff check --config ruff-form.toml tests/record`
- `RUN pytest tests/record/test_attach.py tests/record/test_input_check.py tests/record/test_locking.py tests/record/test_record_runs.py`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The four files sit in `tests/record/`, 27 tests are collected, and all pass.

## notes

No file imports any of the four, none finds a path by its own depth, and no name collides with a file already in `tests/record/`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.

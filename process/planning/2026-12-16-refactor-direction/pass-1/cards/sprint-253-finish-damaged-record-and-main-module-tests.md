# Sprint 253 — finish the damaged-record and `python -m` command tests

---
id: 253
status: pending
phase: 1
pass_kind: architecture
---

## scope

Give `tests/command_line/test_damaged_record.py` and `tests/command_line/test_main_module.py` each a docstring whose first line is one whole sentence. Today each sentence runs over two lines. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Docstrings (rule 8)"
- `tests/command_line/test_damaged_record.py`
- `tests/command_line/test_main_module.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No test is added, removed, skipped or weakened.

## artifact contract

### Files created

none

### Files modified

- `tests/command_line/test_damaged_record.py`
- `tests/command_line/test_main_module.py`

### Edits

1. `tests/command_line/test_damaged_record.py`, lines 3–4. Old:

```python
"""A command that reads a record damaged inside its open segment ends with one line of error and a
nonzero exit, not a traceback, and the file keeps its bytes."""
```

New:

```python
"""Tests that a command that reads a damaged record prints one error line and keeps its bytes."""
```

2. `tests/command_line/test_main_module.py`, lines 3–4. Old:

```python
"""`python -m substrate` runs the CLI (src/substrate/__main__.py), the route that works when the
install's script folder is not on PATH."""
```

New:

```python
"""Tests `python -m substrate` and the `substrate install` command that puts `substrate` on PATH."""
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""Tests that a command that reads a damaged record prints one error line and keeps its bytes."""' tests/command_line/test_damaged_record.py
grep -Fxq '"""Tests `python -m substrate` and the `substrate install` command that puts `substrate` on PATH."""' tests/command_line/test_main_module.py
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/command_line/test_damaged_record.py tests/command_line/test_main_module.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/command_line/test_damaged_record.py tests/command_line/test_main_module.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/command_line/test_damaged_record.py tests/command_line/test_main_module.py
uv run --locked --extra dev --python 3.12 pytest tests/command_line/test_damaged_record.py tests/command_line/test_main_module.py
```

## done criteria

Each file opens with its one-line sentence, and both pass.

## notes

The form counts a sentence wrapped over two lines as a first line that is not a whole sentence: it lists `src/substrate/__main__.py` under "first line" for that reason.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.

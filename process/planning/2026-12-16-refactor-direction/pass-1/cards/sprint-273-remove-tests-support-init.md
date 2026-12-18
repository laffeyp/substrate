# Sprint 273 — remove `tests/support/__init__.py`

---
id: 273
status: pending
phase: 1
pass_kind: architecture
---

## scope

Remove `tests/support/__init__.py`. It holds a license header and a docstring and nothing else, and the form removes such a file outside `src/substrate`. Every `from tests.support.<module> import …` keeps working.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Docstrings (rule 8)", last paragraphs
- `tests/support/__init__.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No other file under `tests/support/` changes.
- No test is removed, skipped or weakened.

## artifact contract

### Files created

none

### Files modified

- `tests/support/__init__.py` (removed)

### Edits

Remove the file with `git rm tests/support/__init__.py`. Its whole content, lines 1–3:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Shared test helpers, imported as `from tests.support.<module> import ...`."""
```

### Content assertions

Each line exits 0.

```sh
test ! -e tests/support/__init__.py
test -f tests/support/tool_loop.py
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/support
uv run --locked --extra dev --python 3.12 ruff format --check tests/support
uv run --locked --extra dev --python 3.12 python -c "import tests.support.tool_loop"
sh -c 'uv run --locked --extra dev --python 3.12 pytest $(git grep -l "tests\.support" -- "tests/*/test_*.py" "research/tests/*/test_*.py")'
```

## done criteria

The file is gone, and the 36 test files that name `tests.support` pass.

## notes

`tests/` and `tests/record/` hold no `__init__.py`, and `from tests.record.support import …` works today: Python imports a folder without `__init__.py` as a namespace package. `tests/support/` then works the same way. The last command finds the importers with `git grep`; on 2026-12-17 it found 36 files and they gave 376 passes before the change.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.

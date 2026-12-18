---
id: 412
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 412 — remove the empty SWE-bench test package files

## scope

Remove `research/tests/swebench/__init__.py` and `research/tests/swebench/solver/__init__.py`, which hold only the licence header, so that no empty file is left in those folders and pytest still collects every test there.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/__init__.py`
- `research/tests/swebench/solver/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed, skipped or changed.
- `research/tests/__init__.py` stays; card 435 removes it.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/__init__.py` (removed with `git rm`)
- `research/tests/swebench/solver/__init__.py` (removed with `git rm`)

### Edits

**`research/tests/swebench/__init__.py`**, lines 1–2, the whole file. Old:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

New: the file does not exist.

**`research/tests/swebench/solver/__init__.py`**, lines 1–2, the whole file. Old:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

New: the file does not exist.

### Content assertions

- `test ! -e research/tests/swebench/__init__.py`
- `test ! -e research/tests/swebench/solver/__init__.py`
- `test -e research/tests/__init__.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest --collect-only -q research/tests` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench -m "not swebench_harness"` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Both files are gone, every research test is collected, and the checks above exit 0.

## notes

`ruff` has no changed file to read here. Where the `swebench` package is not installed, `test_constants_verify_against_installed_swebench` must still be skipped, not passed; the `-ra` summary names it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

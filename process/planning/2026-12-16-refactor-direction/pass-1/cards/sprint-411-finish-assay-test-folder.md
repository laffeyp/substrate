---
id: 411
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 411 — remove the empty assay test package file

## scope

Remove `research/tests/assay/__init__.py`, which holds only the licence header, so that no empty file is left in `research/tests/assay/` and pytest still collects every test there.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/__init__.py`
- `research/tests/assay/case_results.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed, skipped or changed.
- `research/tests/__init__.py` stays; card 435 removes it.
- `research.tests.assay.case_results` still imports: `research/tests/` is a package, and `assay/` becomes a namespace folder inside it.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/__init__.py` (removed with `git rm`)

### Edits

**`research/tests/assay/__init__.py`**, lines 1–2, the whole file. Old:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

New: the file does not exist.

### Content assertions

- `test ! -e research/tests/assay/__init__.py`
- `test -e research/tests/__init__.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest --collect-only -q research/tests` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_reproduction.py research/tests/assay/test_assay_report_unpublishable.py research/tests/assay/test_assay_oracle.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The file is gone, every research test is collected, and the checks above exit 0.

## notes

The three report tests import `case_results` by its full path. `test_assay_oracle.py` imports `tests.support.tool_loop`, so it shows that `tests` still means the repository's own folder. `ruff` has no changed file to read here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

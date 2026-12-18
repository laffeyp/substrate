# Sprint 393 — remove the header-only `research/__init__.py`

```yaml
---
id: 393
status: pending
phase: 1
pass_kind: architecture
kind: finish
---
```

## scope

Delete `research/__init__.py`, which holds the two licence lines and nothing else. `research` stays importable from the repository root as a namespace package (PEP 420), so every `research.…` import keeps working.

## prerequisites

- 411, which removes `research/tests/assay/__init__.py`
- 412, which removes `research/tests/swebench/__init__.py` and `research/tests/swebench/solver/__init__.py`
- 435, which removes `research/tests/__init__.py`

This card runs after them, though its number is lower.

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)", last paragraphs
- `research/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No other file changes. `research/assay/__init__.py`, `research/assay/coding_problems/__init__.py` and `research/swebench/solver/__init__.py` hold imports and stay.

## artifact contract

### Files created

- none

### Files modified

- `research/__init__.py` — removed with `git rm research/__init__.py`

### Change 1: `research/__init__.py`, lines 1–2, the whole file

Old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

New: the file does not exist.

### Content assertions

- `test ! -e research/__init__.py`
- `test ! -e research/tests/__init__.py` (the prerequisite has run)

### Command exit codes

Each returns 0, run from the repository root:

- `uv run --locked --extra dev --python 3.12 python -c "import research.assay, research.assay.coding_problems, research.swebench.suite, research.swebench.solver"`
- `uv run --locked --extra dev --python 3.12 pytest research/tests -m "not realmodel and not swebench_harness"`

## observation contract

Not required: no behavior changes.

## done criteria

The file is gone, every `research` package imports, and the research tests pass.

## notes

`pyproject.toml` sets pytest's `--import-mode=importlib` and `pythonpath = ["."]`. pytest therefore puts the repository root on `sys.path`, from which `research` imports as a namespace package, and adds no test folder. `import swebench` still means the optional official harness, whichever `__init__.py` files exist. The prerequisites empty `research/tests/` of header-only `__init__.py` files first, from the inner folders out, and this card removes the outermost one.

No ruff, `mypy` or structure-test command applies: the file is deleted and lies outside `src/substrate`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.

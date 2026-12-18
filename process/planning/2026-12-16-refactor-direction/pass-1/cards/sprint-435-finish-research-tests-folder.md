---
id: 435
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 435 — remove the empty research test package file

## scope

Remove `research/tests/__init__.py`, which holds only the licence header, so that `research/tests/` holds no `__init__.py` and every test there is still collected, with the SWE-bench constants test still skipped where the harness is not installed.

## prerequisites

- 411 and 412, which run before this card: each asserts that `research/tests/__init__.py` still exists, and this card removes it
- `pyproject.toml` sets `--import-mode=importlib` in `addopts` and `pythonpath = ["."]`

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/__init__.py`
- `pyproject.toml` (`[tool.pytest.ini_options]`)

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or changed.
- Without the official harness installed, `test_constants_verify_against_installed_swebench` is skipped, not passed.
- `research/tests/swebench/test_assay_swebench_harness_binding.py` is not edited.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/__init__.py` (removed with `git rm`)

### Edits

**`research/tests/__init__.py`**, lines 1–2, the whole file. Old:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

New: the file does not exist.

### Content assertions

- `test ! -e research/tests/__init__.py`
- `sh -c 'test -z "$(git ls-files "research/tests/*__init__.py")"'`
- `grep -qF -- '--import-mode=importlib' pyproject.toml`
- `grep -qxF 'pythonpath = ["."]' pyproject.toml`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest --collect-only -q research/tests` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_reproduction.py research/tests/assay/test_assay_report_unpublishable.py -m "not swebench_harness"` returns 0
- `sh -c 'uv run --locked --extra dev --python 3.12 pytest research/tests/swebench -m "not swebench_harness" | grep -qF "swebench not importable — the constants check needs the package installed"'` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The file is gone, every research test is collected, the constants test is still skipped, and the checks above exit 0.

## notes

The last command reads the skip reason from pytest's `-ra` summary. It holds where the `swebench` package is not installed, which is so in the `dev` environment the command uses. `test_assay_oracle.py` imports `tests.support.tool_loop`, and the three report tests import `research.tests.assay.case_results`; both come from the repository root, which `pythonpath` supplies. `ruff` has no changed file to read here. Card 393 removes `research/__init__.py` after this card.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

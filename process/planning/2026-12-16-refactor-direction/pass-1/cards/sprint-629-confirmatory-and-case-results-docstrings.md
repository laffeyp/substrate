# Sprint 629 — `research/swebench/confirmatory.py` and `research/tests/assay/case_results.py` open with one plain sentence

```yaml
---
id: 629
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `4c110175` as card 531 leaves `confirmatory.py`: it splits line 31 into two lines, so that file is 398 lines, and it does not change lines 1–4. No unbuilt card before this one changes `case_results.py`. Cards 621 and 493 are withdrawn, so `confirmatory.py` line 15 and `case_results.py` line 6 keep their `substrate.evaluation.assay_format` imports.

## scope

Give `research/swebench/confirmatory.py` and `research/tests/assay/case_results.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and the tests that import them pass.

## prerequisites

- 531 (changes import lines of `confirmatory.py`; this card quotes no line it changes, and the line count below is as it leaves the file)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/confirmatory.py` (397 lines at `4c110175`, 398 after card 531)
- `research/tests/assay/case_results.py` (68 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No code changes; only the lines named below are inserted.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/confirmatory.py`
- `research/tests/assay/case_results.py`

### Steps

1. In `research/swebench/confirmatory.py`, line 3 is blank and line 4 is `from __future__ import annotations`. After line 2 (`# Copyright (C) 2026 Peter Laffey`), insert this one line; the blank line 3 then follows it.

```python
"""Helpers of the confirmatory SWE-bench run: error reasons, cell rows, arm sets, model checks."""
```

   The file is then 399 lines.

2. In `research/tests/assay/case_results.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from __future__ import annotations`), insert these two lines (the sentence, then a blank line):

```python
"""Builds `CaseResult` rows and a bare Suite for the assay report tests."""

```

   The file is then 70 lines.

### Content assertions

- `test "$(sed -n 3p research/swebench/confirmatory.py)" = '"""Helpers of the confirmatory SWE-bench run: error reasons, cell rows, arm sets, model checks."""'` returns 0.
- `test -z "$(sed -n 4p research/swebench/confirmatory.py)"` returns 0.
- This command returns 0:

```sh
test "$(sed -n 3p research/tests/assay/case_results.py)" = '"""Builds `CaseResult` rows and a bare Suite for the assay report tests."""'
```

- `test "$(wc -l < research/swebench/confirmatory.py | tr -d ' ')" = 399 && test "$(wc -l < research/tests/assay/case_results.py | tr -d ' ')" = 70` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; assert all(ast.get_docstring(ast.parse(open(p).read())) for p in ('research/swebench/confirmatory.py', 'research/tests/assay/case_results.py'))"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/confirmatory.py research/tests/assay/case_results.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/confirmatory.py research/tests/assay/case_results.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_confirmatory_runner_exception_scope.py research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_reproduction.py research/tests/assay/test_assay_report_unpublishable.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `4c110175`. The first two files import `research.swebench.confirmatory`; the other three import `research.tests.assay.case_results`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-1 and G4-2. `case_results.py` was listed under "Seen outside the chunk" in `DECK-chunk-2-conformance-installation-evaluation.md`.
- Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

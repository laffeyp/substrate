# Sprint 630 — `test_assay_report_arm_fields.py` and `test_assay_report_unpublishable.py` open with one plain sentence

```yaml
---
id: 630
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `4c110175`. No unbuilt card before this one changes either file; cards 495 and 496 are withdrawn, so `test_assay_report_arm_fields.py` line 9 and `test_assay_report_unpublishable.py` line 6 keep their `substrate.evaluation.assay_format` imports.

## scope

Give `research/tests/assay/test_assay_report_arm_fields.py` and `research/tests/assay/test_assay_report_unpublishable.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and both pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/test_assay_report_arm_fields.py` (246 lines)
- `research/tests/assay/test_assay_report_unpublishable.py` (105 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No code changes; no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_report_arm_fields.py`
- `research/tests/assay/test_assay_report_unpublishable.py`

### Steps

1. In `research/tests/assay/test_assay_report_arm_fields.py`, line 3 is blank and line 4 is `from __future__ import annotations`. After line 2 (`# Copyright (C) 2026 Peter Laffey`), insert this one line; the blank line 3 then follows it.

```python
"""Tests the report's per-arm fields: reproduction agreement, resolves per call and recall."""
```

   The file is then 247 lines.

2. In `research/tests/assay/test_assay_report_unpublishable.py`, line 3 is blank and line 4 is `import pytest`. After line 2, insert this one line; the blank line 3 then follows it.

```python
"""Tests that the report names each arm whose graded rate falls below the pre-registered floor."""
```

   The file is then 106 lines.

### Content assertions

- `test "$(sed -n 3p research/tests/assay/test_assay_report_arm_fields.py)" = "\"\"\"Tests the report's per-arm fields: reproduction agreement, resolves per call and recall.\"\"\""` returns 0.
- `test "$(sed -n 3p research/tests/assay/test_assay_report_unpublishable.py)" = '"""Tests that the report names each arm whose graded rate falls below the pre-registered floor."""'` returns 0.
- `test -z "$(sed -n 4p research/tests/assay/test_assay_report_arm_fields.py)" && test -z "$(sed -n 4p research/tests/assay/test_assay_report_unpublishable.py)"` returns 0.
- `test "$(wc -l < research/tests/assay/test_assay_report_arm_fields.py | tr -d ' ')" = 247 && test "$(wc -l < research/tests/assay/test_assay_report_unpublishable.py | tr -d ' ')" = 106` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_unpublishable.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_unpublishable.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_unpublishable.py -q`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `4c110175` (six and six tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-3 and G4-4; both listed under "Seen outside the chunk" in `DECK-chunk-2-conformance-installation-evaluation.md`.
- Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

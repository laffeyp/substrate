---
id: 413
status: pending
phase: 1
pass_kind: docs
---

# Sprint 413 — finish the case-result helpers and the unpublishable-arm tests

## scope

Finish `research/tests/assay/case_results.py` and `research/tests/assay/test_assay_report_unpublishable.py`: each gains a one-sentence docstring that says what the module does. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/case_results.py`
- `research/tests/assay/test_assay_report_unpublishable.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/case_results.py`
- `research/tests/assay/test_assay_report_unpublishable.py`

### Edits

**`research/tests/assay/case_results.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Builds case results and a bare suite for the assay report tests."""

from __future__ import annotations
```

**`research/tests/assay/test_assay_report_unpublishable.py`**, lines 2–4. Old:

```
# Copyright (C) 2026 Peter Laffey

import pytest
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests that the report names each arm whose graded rate falls below the pre-registered floor."""

import pytest
```

### Content assertions

- `grep -qxF '"""Builds case results and a bare suite for the assay report tests."""' research/tests/assay/case_results.py`
- `grep -qxF '"""Tests that the report names each arm whose graded rate falls below the pre-registered floor."""' research/tests/assay/test_assay_report_unpublishable.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/assay/case_results.py research/tests/assay/test_assay_report_unpublishable.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/case_results.py research/tests/assay/test_assay_report_unpublishable.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/case_results.py research/tests/assay/test_assay_report_unpublishable.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/assay/case_results.py research/tests/assay/test_assay_report_unpublishable.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_report_unpublishable.py research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_reproduction.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

The three report tests are the only importers of `case_results.py`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

---
id: 418
status: pending
phase: 1
pass_kind: docs
---

# Sprint 418 — finish the real-model and arm-field tests

## scope

Finish `research/tests/assay/test_assay_realmodel.py` and `research/tests/assay/test_assay_report_arm_fields.py`: each opens with one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_realmodel.py`
- `research/tests/assay/test_assay_report_arm_fields.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- The `realmodel` mark stays on every test of `test_assay_realmodel.py`.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_realmodel.py`
- `research/tests/assay/test_assay_report_arm_fields.py`

### Edits

**`research/tests/assay/test_assay_realmodel.py`**, lines 3–14. Old:

```
"""Real-model coverage for the assay layer's model-bearing path (Ollama present).

The rest of the assay suite is deterministic CI (a stand-in responder), which proves the WIRING. The
one thing a stand-in cannot show is whether the metered seam captures a REAL provider's
token/latency accounting and lands it on the record as provider-truth (estimated=False) — the
Sprint-1 review flagged exactly this as "the metered glue CI can't see". These run the live local
model and assert it from the record, never from the model's words.

GATING (the repo convention): a required model ABSENT -> SKIP (names the model); model PRESENT but
the claim FAILS -> HARD FAIL (the seam did not work). Run as part of `uv run pytest`; deselect with
`pytest -m "not realmodel"`.
"""
```

New:

```
"""Tests that a live Ollama model's token and latency counts reach its reply and the report."""
```

**`research/tests/assay/test_assay_report_arm_fields.py`**, lines 2–4. Old:

```
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests the report's per-arm fields: reproduction agreement, resolves per call and recall."""

from __future__ import annotations
```

### Content assertions

- `grep -qxF '"""Tests that a live Ollama model'"'"'s token and latency counts reach its reply and the report."""' research/tests/assay/test_assay_realmodel.py`
- `grep -qxF '"""Tests the report'"'"'s per-arm fields: reproduction agreement, resolves per call and recall."""' research/tests/assay/test_assay_report_arm_fields.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/assay/test_assay_realmodel.py research/tests/assay/test_assay_report_arm_fields.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_realmodel.py research/tests/assay/test_assay_report_arm_fields.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_realmodel.py research/tests/assay/test_assay_report_arm_fields.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/assay/test_assay_realmodel.py research/tests/assay/test_assay_report_arm_fields.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest --collect-only -q -m realmodel research/tests/assay/test_assay_realmodel.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_report_arm_fields.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

The real-model file is collected, not run: its tests call a live Ollama model, and only its docstring changes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

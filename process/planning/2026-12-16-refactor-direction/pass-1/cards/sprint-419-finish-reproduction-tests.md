---
id: 419
status: pending
phase: 1
pass_kind: docs
---

# Sprint 419 — finish the reproduction-agreement tests

## scope

Finish `research/tests/assay/test_assay_report_reproduction.py`: its docstring becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_report_reproduction.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- The file stays in its folder.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_report_reproduction.py`

### Edits

**`research/tests/assay/test_assay_report_reproduction.py`**, lines 3–14. Old:

```
"""Repro-vs-oracle 2x2 + Cohen's kappa aggregation on ArmReport (sprint 158).

Pins the four cell counts, the raw agreement rate, and the chance-corrected kappa across the
edge cases that matter: the trusted repro (high kappa), the trivially-passing repro (high
raw agreement, kappa near zero — the exact false-positive that motivated the metric per
docs/swebench/swebench-solver-design.md §5), the "no signal" fallbacks, and the degenerate marginal
that makes kappa undefined.

Constructs `CaseResult`s directly so the test scope is the aggregation logic, not the
downstream reporting pipeline (which `test_assay_control_plane.py` and `test_assay_cells.py`
already cover end-to-end).
"""
```

New:

```
"""Tests the reproduction-against-oracle 2x2 table, agreement rate and Cohen's kappa per arm."""
```

### Content assertions

- `grep -qxF '"""Tests the reproduction-against-oracle 2x2 table, agreement rate and Cohen'"'"'s kappa per arm."""' research/tests/assay/test_assay_report_reproduction.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/assay/test_assay_report_reproduction.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_report_reproduction.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_report_reproduction.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/assay/test_assay_report_reproduction.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_report_reproduction.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The module opens with its one sentence, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

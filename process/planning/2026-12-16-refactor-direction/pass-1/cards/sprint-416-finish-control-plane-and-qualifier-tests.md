---
id: 416
status: pending
phase: 1
pass_kind: docs
---

# Sprint 416 — finish the control-plane and report-qualifier tests

## scope

Finish `research/tests/assay/test_assay_control_plane.py` and `research/tests/assay/test_assay_grader_error_and_qualifiers.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_control_plane.py`
- `research/tests/assay/test_assay_grader_error_and_qualifiers.py`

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

- `research/tests/assay/test_assay_control_plane.py`
- `research/tests/assay/test_assay_grader_error_and_qualifiers.py`

### Edits

**`research/tests/assay/test_assay_control_plane.py`**, lines 3–11. Old:

```
"""The assay control plane + control-ran guard + paired Report — Sprints 3 & 4.

End-to-end and deterministic, no network: two Arms (a baseline that always answers "20" and a full
Arm that answers each Case's ground truth) run over two Cases through `run_suite`, and
`build_report` produces the paired comparison. The arms emit a ModelUsage (via the metered seam,
with a deterministic stand-in) so the per-dimension usage aggregation is exercised too. The
conformance guard's three states and the delta-gating (no control -> no delta number) are tested
directly.
"""
```

New:

```
"""Tests run_suite, the control-ran check and the paired report on two deterministic arms."""
```

**`research/tests/assay/test_assay_grader_error_and_qualifiers.py`**, lines 3–8. Old:

```
"""Sprints 153 + 154 — Result.grader_error_band + ArmReport.model_ensemble_id/split_id.

Both are additive with safe defaults: existing callers unchanged. These tests lock (a) that the
fields round-trip through msgspec / dataclass construction; (b) that `build_report` stamps the
qualifiers on every ArmReport when passed; (c) that omitting them keeps existing behaviour.
"""
```

New:

```
"""Tests Result.grader_error_band and the ensemble and split qualifiers on each ArmReport."""
```

### Content assertions

- `grep -qxF '"""Tests run_suite, the control-ran check and the paired report on two deterministic arms."""' research/tests/assay/test_assay_control_plane.py`
- `grep -qxF '"""Tests Result.grader_error_band and the ensemble and split qualifiers on each ArmReport."""' research/tests/assay/test_assay_grader_error_and_qualifiers.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

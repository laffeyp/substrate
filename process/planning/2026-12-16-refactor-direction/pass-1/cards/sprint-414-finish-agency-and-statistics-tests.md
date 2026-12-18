---
id: 414
status: pending
phase: 1
pass_kind: docs
---

# Sprint 414 — finish the agency and statistics tests

## scope

Finish `research/tests/assay/test_agency.py` and `research/tests/assay/test_assay_stats.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_agency.py`
- `research/tests/assay/test_assay_stats.py`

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

- `research/tests/assay/test_agency.py`
- `research/tests/assay/test_assay_stats.py`

### Edits

**`research/tests/assay/test_agency.py`**, lines 3–10. Old:

```
"""Agency assay scorer — score the trajectory, not the artifact (RESEARCH R-13/R-16).

Reproduce-then-kill for `score_agency`: each trajectory SHAPE must land the right label + score, and
the scorer must read a bash exit code whether the output is a plain `dict` (read_record) or a
`mappingproxy` (the live sealed-record view). Verified against synthetic event streams — no live
model, no luck — because the score is the measurement, and a measurement you can't trust is worse
than none.
"""
```

New:

```
"""Tests the agency scorer's label and score for each shape of tool-loop trajectory."""
```

**`research/tests/assay/test_assay_stats.py`**, lines 3–8. Old:

```
"""Corrected statistics — pass^k, paired bootstrap Δ-CI, TOST equivalence, BH-FDR.

Deterministic (the bootstrap is seeded, so the Report is repeatable). These pin the properties the
external review demanded: pass^k is the subset estimator; non-significance is NOT equivalence (a
TOST verdict against a margin); the bootstrap carries trial variance; FDR controls the arm matrix.
"""
```

New:

```
"""Tests the assay statistics: pass^k, the bootstrap interval, equivalence verdicts and BH-FDR."""
```

### Content assertions

- `grep -qxF '"""Tests the agency scorer'"'"'s label and score for each shape of tool-loop trajectory."""' research/tests/assay/test_agency.py`
- `grep -qxF '"""Tests the assay statistics: pass^k, the bootstrap interval, equivalence verdicts and BH-FDR."""' research/tests/assay/test_assay_stats.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/assay/test_agency.py research/tests/assay/test_assay_stats.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_agency.py research/tests/assay/test_assay_stats.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_agency.py research/tests/assay/test_assay_stats.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/assay/test_agency.py research/tests/assay/test_assay_stats.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_agency.py research/tests/assay/test_assay_stats.py` returns 0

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

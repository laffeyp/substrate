---
id: 415
status: pending
phase: 1
pass_kind: docs
---

# Sprint 415 — finish the cells-file and coding-benchmark tests

## scope

Finish `research/tests/assay/test_assay_cells.py` and `research/tests/assay/test_assay_coding.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_cells.py`
- `research/tests/assay/test_assay_coding.py`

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

- `research/tests/assay/test_assay_cells.py`
- `research/tests/assay/test_assay_coding.py`

### Edits

**`research/tests/assay/test_assay_cells.py`**, lines 3–11. Old:

```
"""Cells-file reconstruction — sprint 152 `assay_kind` dispatch.

Pins the two branches of `suite_from_meta`: the pre-152 `"coding"` shape reads exactly as it did
(so any pre-152 cells file — none carried `assay_kind` — still reads coding-style), and the new
`"swebench"` shape reconstructs a Suite from the `.cases.json` sidecar that
`research/scripts/assay_swebench_confirmatory.py` writes (sprint 144a gap #7). An unknown
`assay_kind` raises rather than silently coding-parsing SWE-bench data — the signal-not-guess
posture the vocab-as-contract discipline requires.
"""
```

New:

```
"""Tests that a cells file rebuilds its suite and report for the coding and SWE-bench kinds."""
```

**`research/tests/assay/test_assay_coding.py`**, lines 3–9. Old:

```
"""The firewalled coding benchmark — Sprint (review cracks 1, 2, 6). Deterministic: no models.

The oracle is tested directly against a constructed record. The firewall's whole point is that a
candidate which passes the DEV tests it iterated on can still FAIL the held-out tests it is graded
on — so an overfit / leaked "win" is caught. The grading subprocess (ruff/pytest) runs for real; no
model does.
"""
```

New:

```
"""Tests the firewalled coding benchmark's oracle, gate and suite, with no model."""
```

### Content assertions

- `grep -qxF '"""Tests that a cells file rebuilds its suite and report for the coding and SWE-bench kinds."""' research/tests/assay/test_assay_cells.py`
- `grep -qxF '"""Tests the firewalled coding benchmark'"'"'s oracle, gate and suite, with no model."""' research/tests/assay/test_assay_coding.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_coding.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_coding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_coding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_coding.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_coding.py` returns 0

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

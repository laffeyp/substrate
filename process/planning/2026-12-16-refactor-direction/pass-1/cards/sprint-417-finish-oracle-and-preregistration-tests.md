---
id: 417
status: pending
phase: 1
pass_kind: docs
---

# Sprint 417 — finish the oracle and pre-registration tests

## scope

Finish `research/tests/assay/test_assay_oracle.py` and `research/tests/assay/test_assay_preregistration.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_oracle.py`
- `research/tests/assay/test_assay_preregistration.py`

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

- `research/tests/assay/test_assay_oracle.py`
- `research/tests/assay/test_assay_preregistration.py`

### Edits

**`research/tests/assay/test_assay_oracle.py`**, lines 3–11. Old:

```
"""Oracle taxonomy — Sprint 2 of the objective-validation layer.

Two Oracle classes, the split the round-1 design (docs/benchmarking/benchmarking-design-round1.md
§3) makes for honesty: a log-projection Oracle grades by reading a typed terminal value off the
inner RECORD (deterministic, replayable); an external-grader Oracle grades by running an EXTERNAL
system (run-and-observe, NOT replayable). Both tested here without a network or a container — the
log-projection path against a real deterministic topology record, the external path against a stub
grader standing in for the Docker/test-harness run.
"""
```

New:

```
"""Tests the log-projection and external-grader oracles and the Result they return."""
```

**`research/tests/assay/test_assay_preregistration.py`**, lines 3–9. Old:

```
"""Pre-registration gate for confirmatory assay runs — sprint 151.

Pins the three checks the gate enforces (presence, arms match, comparator) and the
`arms_fingerprint` canonical form. A pre-reg that trips any check must raise
`PreregistrationViolation` with a routable `reason` — the runner never sees a partial or silent
failure that would let a confirmatory run start against a stale or missing pre-reg.
"""
```

New:

```
"""Tests the pre-registration gate's file, arms-fingerprint, comparator and graded-rate checks."""
```

### Content assertions

- `grep -qxF '"""Tests the log-projection and external-grader oracles and the Result they return."""' research/tests/assay/test_assay_oracle.py`
- `grep -qxF '"""Tests the pre-registration gate'"'"'s file, arms-fingerprint, comparator and graded-rate checks."""' research/tests/assay/test_assay_preregistration.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_preregistration.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_preregistration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_preregistration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_preregistration.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_preregistration.py` returns 0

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

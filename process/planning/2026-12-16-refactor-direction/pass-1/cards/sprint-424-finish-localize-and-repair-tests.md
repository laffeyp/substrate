---
id: 424
status: pending
phase: 1
pass_kind: docs
---

# Sprint 424 — finish the localizer and repair-loop tests

## scope

Finish `research/tests/swebench/solver/test_swebench_localize.py` and `research/tests/swebench/solver/test_swebench_repair.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/solver/test_swebench_localize.py`
- `research/tests/swebench/solver/test_swebench_repair.py`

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

- `research/tests/swebench/solver/test_swebench_localize.py`
- `research/tests/swebench/solver/test_swebench_repair.py`

### Edits

**`research/tests/swebench/solver/test_swebench_localize.py`**, lines 3–5. Old:

```
"""Observation contract for LOCALIZE (sprint 138). The parser + recall@k are pure units; the
producer is run in a minimal topology and the SuspectFiles / EditLocations records are the
observable (#24)."""
```

New:

```
"""Tests the localizer's suspect-file parser, its recall at k, and its records in a run."""
```

**`research/tests/swebench/solver/test_swebench_repair.py`**, lines 3–11. Old:

```
"""Observation contract for the REPAIR phase (sprint 137).

Runs the shared best-of-N + correction loop with the swebench drafter (deterministic stand-in
responders)
+ the applier-as-validator (real git clones of a fixture repo). The record is the observable (#24):
  a
candidate's SEARCH/REPLACE edit is applied to a pristine clone and an AppliedPatch with the git-diff
lands.
"""
```

New:

```
"""Tests the repair loop: a drafted edit is applied to a clone, and a failed edit is corrected."""
```

### Content assertions

- `grep -qxF '"""Tests the localizer'"'"'s suspect-file parser, its recall at k, and its records in a run."""' research/tests/swebench/solver/test_swebench_localize.py`
- `grep -qxF '"""Tests the repair loop: a drafted edit is applied to a clone, and a failed edit is corrected."""' research/tests/swebench/solver/test_swebench_repair.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_repair.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_repair.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_repair.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_repair.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_repair.py` returns 0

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

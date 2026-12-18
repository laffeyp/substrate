---
id: 426
status: pending
phase: 1
pass_kind: docs
---

# Sprint 426 — finish the regression-picker and workspace tests

## scope

Finish `research/tests/swebench/solver/test_swebench_select_regression.py` and `research/tests/swebench/test_assay_swebench_workspace.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/solver/test_swebench_select_regression.py`
- `research/tests/swebench/test_assay_swebench_workspace.py`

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

- `research/tests/swebench/solver/test_swebench_select_regression.py`
- `research/tests/swebench/test_assay_swebench_workspace.py`

### Edits

**`research/tests/swebench/solver/test_swebench_select_regression.py`**, lines 3–6. Old:

```
"""The deterministic proximity test-picker (finding 17b / review #65). Pure checkout-vs-patch logic
— the observable is the chosen regression file set. Includes the real flask-4045 shape: the fix
touches src/flask/blueprints.py, so test_blueprints.py is change-related and must be EXCLUDED (stem
match), while an unrelated test like test_json.py stays IN the regression set."""
```

New:

```
"""Tests the regression test picker: touched files, related tests, exclusions and the command."""
```

**`research/tests/swebench/test_assay_swebench_workspace.py`**, lines 3–5. Old:

```
"""The SWE-bench workspace diff seam: turn a changed checkout into a model_patch, dropping test-file
edits (which collide with the held-out test_patch and cause false not-resolves). git is real; no
Docker."""
```

New:

```
"""Tests that a changed checkout becomes a patch with its test-file edits dropped."""
```

### Content assertions

- `grep -qxF '"""Tests the regression test picker: touched files, related tests, exclusions and the command."""' research/tests/swebench/solver/test_swebench_select_regression.py`
- `grep -qxF '"""Tests that a changed checkout becomes a patch with its test-file edits dropped."""' research/tests/swebench/test_assay_swebench_workspace.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/solver/test_swebench_select_regression.py research/tests/swebench/test_assay_swebench_workspace.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_select_regression.py research/tests/swebench/test_assay_swebench_workspace.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_select_regression.py research/tests/swebench/test_assay_swebench_workspace.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/solver/test_swebench_select_regression.py research/tests/swebench/test_assay_swebench_workspace.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver/test_swebench_select_regression.py research/tests/swebench/test_assay_swebench_workspace.py` returns 0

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

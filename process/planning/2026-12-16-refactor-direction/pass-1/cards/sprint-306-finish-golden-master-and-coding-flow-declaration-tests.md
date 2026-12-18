---
id: 306
status: pending
phase: 1
pass_kind: docs
---

# Sprint 306 — finish the code-review golden-master and coding-flow declaration tests

## scope

Finish `tests/agents/patterns/test_code_review_golden_master.py` and `tests/agents/patterns/test_coding_flow_declared.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/patterns/test_code_review_golden_master.py`
- `tests/agents/patterns/test_coding_flow_declared.py`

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

- `tests/agents/patterns/test_code_review_golden_master.py`
- `tests/agents/patterns/test_coding_flow_declared.py`

### Edits

**`tests/agents/patterns/test_code_review_golden_master.py`**, line 3. Old:

```
"""Sprint 360 — a fresh CI-mode run of the code_review pattern matches its committed record."""
```

New:

```
"""Tests that a fresh CI-mode run of the code_review pattern matches its committed record."""
```

**`tests/agents/patterns/test_coding_flow_declared.py`**, lines 3–8. Old:

```
"""Sprint 382 — coding_flow is a frozen ``Topology`` composing ``best_of_n_fragment``.

coding_flow has no committed `ci_mode` record; its multi-candidate OUTCOME behaviour is covered by
`tests/agents/patterns/test_coding_flow.py`. The four Producer kinds, three Trigger ids and the
`verdicts` View are pinned to the committed names.
"""
```

New:

```
"""Tests that coding_flow is a Topology with its committed producer kinds, triggers and view."""
```

### Content assertions

- `grep -qxF '"""Tests that a fresh CI-mode run of the code_review pattern matches its committed record."""' tests/agents/patterns/test_code_review_golden_master.py`
- `grep -qxF '"""Tests that coding_flow is a Topology with its committed producer kinds, triggers and view."""' tests/agents/patterns/test_coding_flow_declared.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_coding_flow_declared.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_coding_flow_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_coding_flow_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_coding_flow_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_coding_flow_declared.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

---
id: 304
status: pending
phase: 1
pass_kind: docs
---

# Sprint 304 — finish the two judge-join tests

## scope

Finish `tests/agents/patterns/test_best_of_n_join.py` and `tests/agents/patterns/test_code_review_join.py`: each gains a docstring of one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/patterns/test_best_of_n_join.py`
- `tests/agents/patterns/test_code_review_join.py`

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

- `tests/agents/patterns/test_best_of_n_join.py`
- `tests/agents/patterns/test_code_review_join.py`

### Edits

**`tests/agents/patterns/test_best_of_n_join.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from substrate.record.record_reader import read_record
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests that the best-of-N judge fires once a round, after the last verdict of that round."""

from substrate.record.record_reader import read_record
```

**`tests/agents/patterns/test_code_review_join.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests that the code-review judge fires once, at the quorum critique."""

from __future__ import annotations
```

### Content assertions

- `grep -qxF '"""Tests that the best-of-N judge fires once a round, after the last verdict of that round."""' tests/agents/patterns/test_best_of_n_join.py`
- `grep -qxF '"""Tests that the code-review judge fires once, at the quorum critique."""' tests/agents/patterns/test_code_review_join.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/patterns/test_best_of_n_join.py tests/agents/patterns/test_code_review_join.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_best_of_n_join.py tests/agents/patterns/test_code_review_join.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_best_of_n_join.py tests/agents/patterns/test_code_review_join.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/patterns/test_best_of_n_join.py tests/agents/patterns/test_code_review_join.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_best_of_n_join.py tests/agents/patterns/test_code_review_join.py` returns 0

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

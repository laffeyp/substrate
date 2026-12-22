---
id: 043
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 043 — robustness failure tests import View from view.py

## scope

`tests/runtime/test_robustness_failures.py` imports `View` and `ViewName` from `substrate.view.view`, not `substrate.view.definition`.

## prerequisites

- 041

## context_files

- `src/substrate/view/view.py`
- `tests/runtime/test_robustness_failures.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Test bodies unchanged.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_robustness_failures.py`

Replace:

```python
from substrate.view.definition import View, ViewName
```

with:

```python
from substrate.view.view import View, ViewName
```

### Content assertions

- `sh -c '! grep -n view.definition tests/runtime/test_robustness_failures.py'` exits 0.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_robustness_failures.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_robustness_failures.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_robustness_failures.py` returns 0

## observation contract

None.

## rules

- 12: `view/view.py` is the View home in the form.

## done criteria

The robustness failures module names only `substrate.view.view`.

## self-review checklist

- [x] One file, one import retarget.
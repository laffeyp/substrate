---
id: 341
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 341 — the View's faces give no `ViewShape`

## scope

`view/__init__.py` and the old path `view/definition.py` stop giving `ViewShape`.

## prerequisites

- 332, 334 (the two modules that imported it)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/view/__init__.py`
- `src/substrate/view/definition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every other name of the two modules stays.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/__init__.py`
- `src/substrate/view/definition.py`

### Edits

**`src/substrate/view/__init__.py`**, lines 18–24. Old:

```python
from .view import View, ViewName, ViewShape

__all__ = [
    "View",
    "ViewName",
    "ViewShape",
    "BufferView",
```

New:

```python
from .view import View, ViewName

__all__ = [
    "View",
    "ViewName",
    "BufferView",
```

**`src/substrate/view/definition.py`**, lines 5–7. Old:

```python
from .view import View, ViewName, ViewShape

__all__ = ["View", "ViewName", "ViewShape"]
```

New:

```python
from .view import View, ViewName

__all__ = ["View", "ViewName"]
```

### Content assertions

- `sh -c '! git grep -lw ViewShape -- "*.py" | grep -v "^src/substrate/view/view.py$"'`
- `sh -c '! git -C ../substrate-ui grep -nw ViewShape -- "*.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/view tests/topology tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: each face states the names its package gives, and no other.

## done criteria

Of the Python files, `view/view.py` alone names `ViewShape`, and nothing uses it there. `docs/api.md` names it until card 343 and `process/WORKING_AGREEMENT.md` until card 346.

## notes

`ViewShape` was never in `substrate.__all__`, and no file of substrate-ui names it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

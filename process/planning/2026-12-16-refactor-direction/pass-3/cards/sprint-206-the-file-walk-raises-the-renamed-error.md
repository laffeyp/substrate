---
id: 206
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 206 — the file walk raises `ToolCancelledError`

## scope

`tools/file_tools.py` raises `ToolCancelledError` when a walk is cancelled, and `tests/tools/test_walking_tools_bounded.py` catches it.

## prerequisites

- 205 (adds the name)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/tools/exceptions.py`
- `src/substrate/tools/file_tools.py`
- `tests/tools/test_walking_tools_bounded.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A cancelled walk raises the same class with the same message.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/tools/file_tools.py`
- `tests/tools/test_walking_tools_bounded.py`

### Edits

**`src/substrate/tools/file_tools.py`**, line 16. Old:

```python
from substrate.tools.exceptions import ToolCancelled
```

New:

```python
from substrate.tools.exceptions import ToolCancelledError
```

**`src/substrate/tools/file_tools.py`**, line 99. Old:

```python
            raise ToolCancelled("cancelled")
```

New:

```python
            raise ToolCancelledError("cancelled")
```

**`tests/tools/test_walking_tools_bounded.py`**, line 12. Old:

```python
from substrate.tools.exceptions import ToolCancelled
```

New:

```python
from substrate.tools.exceptions import ToolCancelledError
```

**`tests/tools/test_walking_tools_bounded.py`**, line 47. Old:

```python
    with pytest.raises(ToolCancelled):
```

New:

```python
    with pytest.raises(ToolCancelledError):
```

### Content assertions

- `sh -c '! grep -nw "ToolCancelled" src/substrate/tools/file_tools.py tests/tools/test_walking_tools_bounded.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/tools/file_tools.py tests/tools/test_walking_tools_bounded.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/tools/file_tools.py tests/tools/test_walking_tools_bounded.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/tools/test_walking_tools_bounded.py tests/tools/test_file_tools.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 17: the library raises the error under one name.

## done criteria

The walk raises `ToolCancelledError`, and its test catches that name.

## notes

`../substrate-ui/harness/fixtures/code/tools.py:249` defines a `ToolCancelled` of its own. It is an old copy of this file that the harness shows to a model as sample text, and it imports nothing of substrate, so no card changes it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

---
id: 207
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 207 — the faces of `models/` and `tools/` give the renamed errors

## scope

`models/__init__.py` exports `ContextLengthUnknownError`, `IntrospectionUnavailableError` and `ProviderRateLimitedError`, and `tools/__init__.py` exports `ToolCancelledError`, each beside its old name.

## prerequisites

- 201, 205 (add the four names)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/__init__.py`
- `src/substrate/tools/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Neither face loses a name.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/__init__.py`
- `src/substrate/tools/__init__.py`

### Edits

**`src/substrate/models/__init__.py`**, lines 12–17. Old:

```python
from .exceptions import (
    ContextLengthUnknown,
    IntrospectionUnavailable,
    ProviderRateLimited,
    ProviderStatusError,
)
```

New:

```python
from .exceptions import (
    ContextLengthUnknown,
    ContextLengthUnknownError,
    IntrospectionUnavailable,
    IntrospectionUnavailableError,
    ProviderRateLimited,
    ProviderRateLimitedError,
    ProviderStatusError,
)
```

**`src/substrate/models/__init__.py`**, lines 32–35 before the edit above. Old:

```python
    "ContextLengthUnknown",
    "DeterministicResponder",
    "IntrospectionUnavailable",
    "ModelIntrospection",
```

New:

```python
    "ContextLengthUnknown",
    "ContextLengthUnknownError",
    "DeterministicResponder",
    "IntrospectionUnavailable",
    "IntrospectionUnavailableError",
    "ModelIntrospection",
```

**`src/substrate/models/__init__.py`**, lines 41–42 before the edits above. Old:

```python
    "ProviderRateLimited",
    "ProviderStatusError",
```

New:

```python
    "ProviderRateLimited",
    "ProviderRateLimitedError",
    "ProviderStatusError",
```

**`src/substrate/tools/__init__.py`**, line 6. Old:

```python
from substrate.tools.exceptions import ToolCancelled
```

New:

```python
from substrate.tools.exceptions import ToolCancelled, ToolCancelledError
```

**`src/substrate/tools/__init__.py`**, line 46, in `__all__`. Old:

```python
    "ToolCancelled",
```

New:

```python
    "ToolCancelled",
    "ToolCancelledError",
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate import models, tools; raise SystemExit(not ({'ContextLengthUnknownError', 'IntrospectionUnavailableError', 'ProviderRateLimitedError'} <= set(models.__all__) and 'ToolCancelledError' in tools.__all__))"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/__init__.py src/substrate/tools/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/__init__.py src/substrate/tools/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/models/test_exceptions.py tests/tools/test_exceptions.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: each package states its public names.

## done criteria

Each renamed error can be imported from the face of its package.

## notes

The `NOTE` in `models/__init__.py` is comment 20. Its answer is the package's new name, which the plan gives in pass 5, so it stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

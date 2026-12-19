---
id: 202
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 202 — the Ollama adapter raises the renamed errors

## scope

`models/ollama/connection.py` raises `IntrospectionUnavailableError` and `models/ollama/introspection.py` raises `ContextLengthUnknownError`. Neither file names an old error name.

## prerequisites

- 201 (adds the two names)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/exceptions.py`
- `src/substrate/models/ollama/connection.py`
- `src/substrate/models/ollama/introspection.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same condition raises the same class with the same message.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/ollama/connection.py`
- `src/substrate/models/ollama/introspection.py`

### Edits

**`src/substrate/models/ollama/connection.py`**, line 12. Old:

```python
from ..exceptions import IntrospectionUnavailable, ProviderStatusError
```

New:

```python
from ..exceptions import IntrospectionUnavailableError, ProviderStatusError
```

**`src/substrate/models/ollama/connection.py`**, line 128. Old:

```python
        raise IntrospectionUnavailable(f"/api/show failed for {model!r}: {exc}") from exc
```

New:

```python
        raise IntrospectionUnavailableError(f"/api/show failed for {model!r}: {exc}") from exc
```

**`src/substrate/models/ollama/introspection.py`**, line 7. Old:

```python
from ..exceptions import ContextLengthUnknown
```

New:

```python
from ..exceptions import ContextLengthUnknownError
```

**`src/substrate/models/ollama/introspection.py`**, lines 14–16. Old:

```python
        raise ContextLengthUnknown(
            f"OllamaResponder.context_tokens: {model!r} response has no model_info dict"
        )
```

New:

```python
        raise ContextLengthUnknownError(
            f"OllamaResponder.context_tokens: {model!r} response has no model_info dict"
        )
```

**`src/substrate/models/ollama/introspection.py`**, lines 20–22. Old:

```python
    raise ContextLengthUnknown(
        f"OllamaResponder.context_tokens: {model!r} model_info has no *.context_length key"
    )
```

New:

```python
    raise ContextLengthUnknownError(
        f"OllamaResponder.context_tokens: {model!r} model_info has no *.context_length key"
    )
```

**`src/substrate/models/ollama/introspection.py`**, lines 28–30. Old:

```python
        raise ContextLengthUnknown(
            f"OllamaResponder.vision_capable: {model!r} response has no capabilities field"
        )
```

New:

```python
        raise ContextLengthUnknownError(
            f"OllamaResponder.vision_capable: {model!r} response has no capabilities field"
        )
```

### Content assertions

- `sh -c '! grep -nwE "IntrospectionUnavailable|ContextLengthUnknown" src/substrate/models/ollama/connection.py src/substrate/models/ollama/introspection.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/ollama/connection.py src/substrate/models/ollama/introspection.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/ollama/connection.py src/substrate/models/ollama/introspection.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/models/ollama tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 17: one concept keeps one word; the library raises each error under one name.

## done criteria

The two modules raise the errors under the names that end in `Error`.

## notes

The tests still catch the old names, which are the same classes; card 204 moves them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

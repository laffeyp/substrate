---
id: 204
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 204 — the Ollama tests catch the renamed errors

## scope

`tests/models/ollama/test_ollama_connection.py` catches `IntrospectionUnavailableError` and `tests/models/ollama/test_ollama_context_tokens.py` catches `ContextLengthUnknownError`.

## prerequisites

- 201 (adds the two names)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/models/ollama/test_ollama_connection.py`
- `tests/models/ollama/test_ollama_context_tokens.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or renamed.

## artifact contract

### Files created

- none

### Files modified

- `tests/models/ollama/test_ollama_connection.py`
- `tests/models/ollama/test_ollama_context_tokens.py`

### Edits

**`tests/models/ollama/test_ollama_connection.py`**, line 13. Old:

```python
from substrate.models.exceptions import IntrospectionUnavailable, ProviderStatusError
```

New:

```python
from substrate.models.exceptions import IntrospectionUnavailableError, ProviderStatusError
```

**`tests/models/ollama/test_ollama_connection.py`**, line 251. Old:

```python
    with pytest.raises(IntrospectionUnavailable, match="/api/show failed for 'm'"):
```

New:

```python
    with pytest.raises(IntrospectionUnavailableError, match="/api/show failed for 'm'"):
```

**`tests/models/ollama/test_ollama_context_tokens.py`**, line 11. Old:

```python
from substrate.models.exceptions import ContextLengthUnknown
```

New:

```python
from substrate.models.exceptions import ContextLengthUnknownError
```

**`tests/models/ollama/test_ollama_context_tokens.py`**, lines 81–85. Old:

```python
    payload = {"model_info": {"general.parameter_count": 1_000_000}}
    monkeypatch.setitem(__import__("sys").modules, "httpx", _fake_httpx(payload, calls))
    r = OllamaResponder("mystery:1b")
    with pytest.raises(ContextLengthUnknown):
        r.context_tokens()
```

New:

```python
    payload = {"model_info": {"general.parameter_count": 1_000_000}}
    monkeypatch.setitem(__import__("sys").modules, "httpx", _fake_httpx(payload, calls))
    r = OllamaResponder("mystery:1b")
    with pytest.raises(ContextLengthUnknownError):
        r.context_tokens()
```

**`tests/models/ollama/test_ollama_context_tokens.py`**, lines 90–93, the end of the file. Old:

```python
    monkeypatch.setitem(__import__("sys").modules, "httpx", _fake_httpx({}, calls))
    r = OllamaResponder("mystery:1b")
    with pytest.raises(ContextLengthUnknown):
        r.context_tokens()
```

New:

```python
    monkeypatch.setitem(__import__("sys").modules, "httpx", _fake_httpx({}, calls))
    r = OllamaResponder("mystery:1b")
    with pytest.raises(ContextLengthUnknownError):
        r.context_tokens()
```

### Content assertions

- `sh -c '! grep -nwE "IntrospectionUnavailable|ContextLengthUnknown" tests/models/ollama/test_ollama_connection.py tests/models/ollama/test_ollama_context_tokens.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/models/ollama/test_ollama_connection.py tests/models/ollama/test_ollama_context_tokens.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/models/ollama/test_ollama_connection.py tests/models/ollama/test_ollama_context_tokens.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/models/ollama/test_ollama_connection.py tests/models/ollama/test_ollama_context_tokens.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 17: the tests use the name the library uses.

## done criteria

Neither file names an old error name, and every test passes.

## notes

`tests/models/test_exceptions.py`, from card 201, holds the old names.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

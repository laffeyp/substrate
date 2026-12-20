---
id: 018
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 018 — a retry of an Ollama call names what it is told

## scope

`_back_off`, in `src/substrate_language_models/ollama/connection.py`, takes `wait_when_busy` by its name, so no bare `True` stands in a call.

## prerequisites

- 014 (moves the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_language_models/ollama/connection.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each status is retried as it is today, after the same waits.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_language_models/ollama/connection.py`

### Edits

Line numbers are those of the file at `de6c351f`, where it is `src/substrate/models/ollama/connection.py`; card 014 does not change its text.

Lines 39–41. Old:

```python
async def _back_off(
    model: str, attempt: int, max_retries: int, exc: Exception, wait_when_busy: bool
) -> None:
```

New:

```python
async def _back_off(
    model: str, attempt: int, max_retries: int, exc: Exception, *, wait_when_busy: bool
) -> None:
```

Line 77, in `post_chat`, and line 115, in `stream_chat`. Old, once in each:

```python
            await _back_off(model, attempt, max_retries, exc, wait_when_busy)
```

New, in each:

```python
            await _back_off(model, attempt, max_retries, exc, wait_when_busy=wait_when_busy)
```

### Content assertions

- `sh -c 'test "$(grep -c "exc, wait_when_busy=wait_when_busy)" src/substrate_language_models/ollama/connection.py)" -eq 2'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_language_models/ollama/connection.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate_language_models/ollama/connection.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_language_models/ollama/connection.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_language_models/ollama/connection.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/ollama/test_ollama_connection.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 14: a boolean is passed by its name. It says whether a busy provider is waited for, and is one condition of the one job, to wait or to give up.

## done criteria

`FBT001` finds nothing in the module.

## notes

`import httpx` stays inside the three functions that use it, because `httpx` is the optional extra `openai-compat`. The form keeps that one ignore for good.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

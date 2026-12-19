---
id: 203
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 203 — the rate limiter raises `ProviderRateLimitedError`

## scope

`models/rate_limit.py` raises `ProviderRateLimitedError` and gives it beside the old name, which other code may import from there. `tests/models/test_rate_limit.py` catches the new name.

## prerequisites

- 201 (adds the name)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/exceptions.py`
- `src/substrate/models/rate_limit.py`
- `tests/models/test_rate_limit.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `from substrate.models.rate_limit import ProviderRateLimited` keeps working.
- No test is removed or renamed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/rate_limit.py`
- `tests/models/test_rate_limit.py`

### Edits

**`src/substrate/models/rate_limit.py`**, line 11. Old:

```python
from .exceptions import ProviderRateLimited, ProviderStatusError
```

New:

```python
from .exceptions import ProviderRateLimited, ProviderRateLimitedError, ProviderStatusError
```

**`src/substrate/models/rate_limit.py`**, line 84. Old:

```python
        raise ProviderRateLimited(self._key, self._quota.max_retries, last_detail)
```

New:

```python
        raise ProviderRateLimitedError(self._key, self._quota.max_retries, last_detail)
```

**`src/substrate/models/rate_limit.py`**, line 90, in `__all__`. Old:

```python
    "ProviderRateLimited",
```

New:

```python
    "ProviderRateLimited",
    "ProviderRateLimitedError",
```

**`tests/models/test_rate_limit.py`**, line 12. Old:

```python
from substrate.models.exceptions import ProviderRateLimited, ProviderStatusError
```

New:

```python
from substrate.models.exceptions import ProviderRateLimitedError, ProviderStatusError
```

**`tests/models/test_rate_limit.py`**, line 121. Old:

```python
            with pytest.raises(ProviderRateLimited):
```

New:

```python
            with pytest.raises(ProviderRateLimitedError):
```

**`tests/models/test_rate_limit.py`**, line 137. Old:

```python
        with pytest.raises(ProviderRateLimited) as excinfo:
```

New:

```python
        with pytest.raises(ProviderRateLimitedError) as excinfo:
```

**`tests/models/test_rate_limit.py`**, line 183. Old:

```python
            except ProviderRateLimited:
```

New:

```python
            except ProviderRateLimitedError:
```

**`tests/models/test_rate_limit.py`**, line 192. Old:

```python
    assert failing_exited_at, "failing worker should have raised ProviderRateLimited"
```

New:

```python
    assert failing_exited_at, "failing worker should have raised ProviderRateLimitedError"
```

**`tests/models/test_rate_limit.py`**, line 312. Old:

```python
    with pytest.raises(ProviderRateLimited, match="HTTP 503 attempt 3"):
```

New:

```python
    with pytest.raises(ProviderRateLimitedError, match="HTTP 503 attempt 3"):
```

### Content assertions

- `sh -c '! grep -nw "ProviderRateLimited" tests/models/test_rate_limit.py'`
- `grep -q "raise ProviderRateLimitedError(" src/substrate/models/rate_limit.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/rate_limit.py tests/models/test_rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/rate_limit.py tests/models/test_rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/models/test_rate_limit.py tests/models/ollama/test_ollama_connection.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 17: the library raises the error under one name.

## done criteria

The limiter raises `ProviderRateLimitedError`, and its tests catch that name.

## notes

The old name leaves `__all__` in pass 6 with its alias.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

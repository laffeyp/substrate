---
id: 173
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 173 — ProviderRateLimited moves to the models errors module; rate_limit finished

## scope

Move `ProviderRateLimited` from `src/substrate/models/rate_limit.py` into `src/substrate/models/exceptions.py`. `rate_limit.py` imports both its errors from there, still offers `ProviderRateLimited` through its `__all__`, and opens with one plain sentence.

## prerequisites

- 171 (creates `src/substrate/models/exceptions.py` with `ProviderStatusError`)
- 172 (changes `src/substrate/models/exceptions.py` before this card)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/exceptions.py`
- `src/substrate/models/rate_limit.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The class keeps its name, base, constructor and message, and is defined once.
- `rate_limit.py` keeps `import asyncio` at its top: `tests/agents/models/test_rate_limit.py` patches `substrate.models.rate_limit.asyncio.sleep`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/exceptions.py`
- `src/substrate/models/rate_limit.py`

### Edits

**`src/substrate/models/exceptions.py`**, lines 16–21 as card 172 leaves it, the last lines of the file. Old:

```
class ProviderStatusError(RuntimeError):
    def __init__(self, status: int, retry_after: float | None, body: str) -> None:
        super().__init__(f"provider returned HTTP {status}: body={body!r}")
        self.status = status
        self.retry_after = retry_after
        self.body = body
```

New:

```
class ProviderStatusError(RuntimeError):
    def __init__(self, status: int, retry_after: float | None, body: str) -> None:
        super().__init__(f"provider returned HTTP {status}: body={body!r}")
        self.status = status
        self.retry_after = retry_after
        self.body = body


class ProviderRateLimited(RuntimeError):
    def __init__(self, key: str, attempts: int, detail: str = "") -> None:
        super().__init__(f"provider rate-limited after {attempts} attempts on {key}: {detail}")
        self.key = key
        self.attempts = attempts
        self.detail = detail
```

**`src/substrate/models/rate_limit.py`**, lines 3–25. Old:

```
"""Provider-agnostic rate-limit wrapper for Responders (design DESIGN-2026-08-11).

Every LLM provider has capacity limits — Ollama Cloud caps concurrent MODELS per
tier (Free 1, Pro 3, Max 10), OpenAI + Anthropic cap requests-per-minute and
tokens-per-minute per tier, xAI + Gemini have their own shapes. The naive posture
(fire N concurrent requests, let 429 sort it out) fails under sustained pressure:
the 2026-08-10 Ollama Pro run at CONCURRENCY=8 got 82% of 4088 calls throttled
because 8 in-flight requests to one model exceeded the tier's 3-concurrent-model
allowance.

`RateLimitedResponder` wraps ANY Responder and:

  1. Caps concurrent in-flight calls per (provider, model) key via a shared
     asyncio.Semaphore. Two Responders talking to the same model share one gate,
     no matter which arm or topology constructed them.
  2. Honours the `Retry-After` header on 429/503 responses. On rate-limit, sleeps
     the header's number of seconds (or exponential backoff capped at 60s if no
     header), retries up to `max_retries` before raising `ProviderRateLimited`.

Provider-agnostic on purpose: one `ProviderQuota` per tier per provider, one
`RateLimitedResponder` wraps any Responder. The next provider needs no new
interfaces, just a new quota helper.
"""
```

New:

```
"""Wraps a Responder to cap its concurrent calls per key and retry when the provider is busy."""
```

**`src/substrate/models/rate_limit.py`**, line 33 before the edit above. Old:

```
from .model_call import ProviderStatusError
```

New:

```
from .exceptions import ProviderRateLimited, ProviderStatusError
```

**`src/substrate/models/rate_limit.py`**, lines 62–73 before the edits above. Old:

```
        return ProviderQuota(max_concurrent_per_model=16)


class ProviderRateLimited(RuntimeError):
    def __init__(self, key: str, attempts: int, detail: str = "") -> None:
        super().__init__(f"provider rate-limited after {attempts} attempts on {key}: {detail}")
        self.key = key
        self.attempts = attempts
        self.detail = detail


class SemaphorePool:
```

New:

```
        return ProviderQuota(max_concurrent_per_model=16)


class SemaphorePool:
```

`__all__` at the end of `rate_limit.py` keeps `"ProviderRateLimited"`.

### Content assertions

- `test "$(grep -rc '^class ProviderRateLimited' src/substrate/models --include='*.py' | awk -F: '{n+=$2} END {print n}')" -eq 1`
- `grep -qx 'import asyncio' src/substrate/models/rate_limit.py`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.exceptions as e, substrate.models.rate_limit as r; assert r.ProviderRateLimited is e.ProviderRateLimited"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/exceptions.py src/substrate/models/rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/exceptions.py src/substrate/models/rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/models/exceptions.py src/substrate/models/rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/exceptions.py src/substrate/models/rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "models/exceptions.py or models/rate_limit.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_rate_limit.py tests/agents/models/test_respond_seam.py tests/agents/models/test_ollama_connection.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

`ProviderRateLimited` is defined once, in `models/exceptions.py`, the old path returns it, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

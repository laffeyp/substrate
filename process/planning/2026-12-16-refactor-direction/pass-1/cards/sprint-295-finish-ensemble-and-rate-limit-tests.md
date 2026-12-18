---
id: 295
status: pending
phase: 1
pass_kind: docs
---

# Sprint 295 — finish the ensemble and rate-limit tests

## scope

Finish `tests/agents/models/test_ensemble.py` and `tests/agents/models/test_rate_limit.py`: the docstring of each becomes one plain sentence that says what the module tests, and the second imports its two error classes from `substrate.models.exceptions`, their home in the form. No other line changes.

## prerequisites

- 171 (creates `src/substrate/models/exceptions.py` with `ProviderStatusError`)
- 173 (moves `ProviderRateLimited` there from `rate_limit.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/exceptions.py`
- `tests/agents/models/test_ensemble.py`
- `tests/agents/models/test_rate_limit.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test or assertion changes.
- The `monkeypatch` target `substrate.models.rate_limit.asyncio.sleep` stays.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_ensemble.py`
- `tests/agents/models/test_rate_limit.py`

### Edits

**`tests/agents/models/test_ensemble.py`**, lines 3–14. Old:

```
"""EnsembleResponder — sprint 157b, pinned on the merged seam `respond_to` (stage 6, card 413).

The ensemble's four old seam methods (the sync and async, plain and metered call paths) are
removed by the contract fold; its one surviving model call is the async
`respond_to(request) -> ModelResponse`, which routes each successive call to the next backend
round-robin and forwards that backend's own `ModelResponse` UNCHANGED — "an ensemble adds routing,
not accounting". These tests exercise `respond_to` for: round-robin cycling across N backends (the
per-backend call record holds), provider-truth usage forwarded intact (`estimated=False`, the
backend's own model id), the word-count stand-in a plain backend derives in its own `respond_to`
(`estimated=True`, the backend's own id — NOT the "ensemble-standin" the removed metered path
synthesised), the degenerate single-backend case, and the empty-list rejection.
"""
```

New:

```
"""Tests that the ensemble responder routes calls round-robin and forwards each usage."""
```

**`tests/agents/models/test_rate_limit.py`**, lines 3–18. Old:

```
"""Rate-limit shim spike (design DESIGN-2026-08-11-responder-rate-limit-shim.md),
pinned on the merged seam `respond_to` (stage 6, card 414).

The contract fold removes the `respond`/`arespond` seam these tests used to drive; the
wrapper's surviving model call is the async `respond_to(request) -> ModelResponse`, gated
IDENTICALLY to the old `arespond` — the same per-(provider, model) semaphore caps concurrency
and the same Retry-After / backoff loop honours 429/503, with the slot held only around each
in-flight call and released during the retry sleep (sprint 168 F1). The in-flight call is now
the inner responder's `respond_to`. Every assertion below moved onto `respond_to`: the gate is
per-key not per-wrapper, Retry-After is honoured on 429, exhaustion raises typed
ProviderRateLimited, the slot is released during retry-sleep, and distinct keys isolate.

No test exercised `arespond`'s sync-fallback (every double here defines the async seam), so
nothing was dropped in the migration — unlike card 413's ensemble, which had an explicit
fallback test with no `respond_to` analogue.
"""
```

New:

```
"""Tests the per-key concurrency cap of RateLimitedResponder and its retries on 429 and 503."""
```

**`tests/agents/models/test_rate_limit.py`**, lines 27–34 before the edit above. Old:

```
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage, ProviderStatusError
from substrate.models.rate_limit import (
    OllamaQuota,
    ProviderQuota,
    ProviderRateLimited,
    RateLimitedResponder,
    SemaphorePool,
)
```

New:

```
from substrate.models.exceptions import ProviderRateLimited, ProviderStatusError
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.models.rate_limit import (
    OllamaQuota,
    ProviderQuota,
    RateLimitedResponder,
    SemaphorePool,
)
```

### Content assertions

- `grep -qxF 'from substrate.models.exceptions import ProviderRateLimited, ProviderStatusError' tests/agents/models/test_rate_limit.py`
- `grep -qxF '"""Tests that the ensemble responder routes calls round-robin and forwards each usage."""' tests/agents/models/test_ensemble.py`
- `grep -qxF '"""Tests the per-key concurrency cap of RateLimitedResponder and its retries on 429 and 503."""' tests/agents/models/test_rate_limit.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/models/test_ensemble.py tests/agents/models/test_rate_limit.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_ensemble.py tests/agents/models/test_rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_ensemble.py tests/agents/models/test_rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/models/test_ensemble.py tests/agents/models/test_rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_ensemble.py tests/agents/models/test_rate_limit.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here. Until card 173 runs, `ProviderRateLimited` is defined in `rate_limit.py` and not in `exceptions.py`, so this card waits for 173.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

# Sprint 379 — rate_limit at its new place in language_models

```yaml
---
id: 379
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: the module is put at its new place; the old file stays whole until its importers have moved, then is removed). Written against substrate `fbddbee4` as cards 369, 371 and 375 leave it.

## scope

Copy `src/substrate/models/rate_limit.py` to `src/substrate/language_models/rate_limit.py`, replace the copy's 23-line docstring with one sentence, and make the copy import its exceptions from the sibling `.exceptions`. The old file is not changed. The property to check: `substrate.language_models.rate_limit` imports, has the same `__all__` as the old module, and its `ProviderRateLimited` is `substrate.language_models.exceptions.ProviderRateLimited`.

## prerequisites

- 369, 371, 375 (the copy's `from .model_call import ...`, under `TYPE_CHECKING`, needs `language_models/model_call.py` for mypy)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/rate_limit.py` (115 lines, as card 371 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above, read only

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/models/rate_limit.py` is not changed.
- In the copy, nothing below the imports changes.

## artifact contract

### Files created

- `src/substrate/language_models/rate_limit.py`

### Files modified

- none

### Steps

1. `cp src/substrate/models/rate_limit.py src/substrate/language_models/rate_limit.py`.
2. In `src/substrate/language_models/rate_limit.py`, replace lines 3–25 (the docstring that begins `"""Provider-agnostic rate-limit wrapper for Responders (design DESIGN-2026-08-11).` and ends with a line holding only `"""`) with this one line:

```python
"""Wraps a Responder to cap concurrent calls per provider and model and retry HTTP 429 and 503."""
```

3. In the same file, replace the exceptions import (line 11 after step 2).

   Old:

```python
from ..language_models.exceptions import ProviderRateLimited, ProviderStatusError
```

   New:

```python
from .exceptions import ProviderRateLimited, ProviderStatusError
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/rate_limit.py`.

### Content assertions

- `sh -c "! grep -qE 'DESIGN-|2026-08' src/substrate/language_models/rate_limit.py"` returns 0.
- `grep -c '^from \.exceptions import ProviderRateLimited, ProviderStatusError$' src/substrate/language_models/rate_limit.py` prints `1`.
- `git diff --quiet -- src/substrate/models/rate_limit.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.language_models.rate_limit as n, substrate.models.rate_limit as o, substrate.language_models.exceptions as x; assert n.__all__ == o.__all__ and n.ProviderRateLimited is x.ProviderRateLimited"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/rate_limit.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/rate_limit.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/rate_limit.py`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`substrate.language_models.rate_limit` exists with a one-sentence description and every command above returns 0.

## notes

- Inventory instances D1 (the docstring cites `DESIGN-2026-08-11` and a dated run) and M1, for this module; deck Settled M3 (why a copy here, not a re-export).
- `tests/agents/models/test_rate_limit.py` sets `rl_module.asyncio.sleep` on the module it imports (lines 116–119, 173–176) and patches `"substrate.models.rate_limit.asyncio.sleep"` (lines 278, 303). A re-export module has no `asyncio` attribute, so the old file stays whole until that test is retargeted; then the old file is removed (deck rows), since substrate-ui does not import this path.
- Until then `ProviderQuota`, `SemaphorePool`, `RateLimitedResponder` and `OllamaQuota` exist at both paths as distinct classes; every importer uses one path for all of them, and both raise the one `ProviderRateLimited`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

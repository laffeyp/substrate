# Sprint 371 — rate_limit takes its exceptions from the exceptions module

```yaml
---
id: 371
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (second half, for `ProviderRateLimited`). Written against substrate `fbddbee4` as card 369 leaves it.

## scope

Delete the class `ProviderRateLimited` from `src/substrate/models/rate_limit.py` and import both `ProviderRateLimited` and `ProviderStatusError` from `substrate.language_models.exceptions`. The property to check: `substrate.models.rate_limit.ProviderRateLimited is substrate.language_models.exceptions.ProviderRateLimited`, and the module's `__all__` is unchanged.

## prerequisites

- 369

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/rate_limit.py` (123 lines)
- `src/substrate/language_models/exceptions.py` (from 369)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- The module's docstring (lines 3–25) and its `__all__` (lines 117–123) are not touched by this card.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/rate_limit.py`

### Steps

1. In `src/substrate/models/rate_limit.py`, delete lines 65–72: `class ProviderRateLimited(RuntimeError):`, its five body lines (66–70), and the two blank lines after it, so that `class SemaphorePool:` follows `class OllamaQuota`'s last method after two blank lines.
2. In the same file, replace line 33.

   Old:

```python
from .model_call import ProviderStatusError
```

   New:

```python
from ..language_models.exceptions import ProviderRateLimited, ProviderStatusError
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/models/rate_limit.py`.

### Content assertions

- `sh -c "! grep -q '^class ProviderRateLimited' src/substrate/models/rate_limit.py"` returns 0.
- `grep -c '^from \.\.language_models\.exceptions import ProviderRateLimited, ProviderStatusError$' src/substrate/models/rate_limit.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.rate_limit as r, substrate.language_models.exceptions as x; assert r.ProviderRateLimited is x.ProviderRateLimited and r.ProviderStatusError is x.ProviderStatusError; assert r.__all__ == ['OllamaQuota', 'ProviderQuota', 'ProviderRateLimited', 'RateLimitedResponder', 'SemaphorePool']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/rate_limit.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/rate_limit.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/rate_limit.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_rate_limit.py tests/agents/models/test_respond_seam.py tests/agents/models/test_ollama_connection.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`rate_limit.py` defines no exception class, takes both of its exceptions from `substrate.language_models.exceptions`, and every command above returns 0.

## notes

- Inventory instance X4.
- `ProviderRateLimited` stays exported because the module's `__all__` names it; no `as` alias is needed.
- `research/swebench/confirmatory.py:31` imports `ProviderRateLimited` from this module; it keeps working through the re-export and is retargeted later (deck, rows after 391).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

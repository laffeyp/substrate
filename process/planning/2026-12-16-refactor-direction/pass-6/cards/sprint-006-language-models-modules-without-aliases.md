---
id: 006
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 006 — adapter modules import only `*Error` exception names

## scope

`model_capabilities.py` drops unused imports of bare alias names. `rate_limit.py` imports and re-exports only `ProviderRateLimitedError`.

## prerequisites

- none

The aliases still exist in `exceptions.py` until card 004. This card only stops importing them.

## context_files

- `src/substrate_language_models/model_capabilities.py`
- `src/substrate_language_models/rate_limit.py`

## signal contract

### Emits

- none — behavior-preserving

## artifact contract

### Files modified

- `src/substrate_language_models/model_capabilities.py`
- `src/substrate_language_models/rate_limit.py`

### Edits

**`model_capabilities.py`:** delete the two lines importing `ContextLengthUnknown` and `IntrospectionUnavailable` from `.exceptions` (they are unused in this module).

**`rate_limit.py`:** change the import to `ProviderRateLimitedError, ProviderStatusError` only; in module `__all__`, replace `"ProviderRateLimited"` with nothing (keep `"ProviderRateLimitedError"`).

### Content assertions

- `sh -c '! git grep -n ContextLengthUnknown -- src/substrate_language_models/model_capabilities.py'`
- `sh -c '! git grep -n ProviderRateLimited[^E] -- src/substrate_language_models/rate_limit.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_language_models/model_capabilities.py src/substrate_language_models/rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_language_models/model_capabilities.py src/substrate_language_models/rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/test_metering.py` returns 0

## self-review checklist

- [x] Two files, one concept (N818 cleanup).
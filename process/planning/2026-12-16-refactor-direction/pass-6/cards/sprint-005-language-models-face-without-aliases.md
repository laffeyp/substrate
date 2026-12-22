---
id: 005
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 005 — `substrate_language_models` package face drops bare error names

## scope

`substrate_language_models/__init__.py` exports only the `*Error` exception classes, not the deprecated aliases.

## prerequisites

- 004

## context_files

- `src/substrate_language_models/__init__.py` as card 004 leaves `exceptions.py`

## signal contract

### Emits

- none — behavior-preserving

## artifact contract

### Files modified

- `src/substrate_language_models/__init__.py`

### Edits

Remove imports and `__all__` entries for `ContextLengthUnknown`, `IntrospectionUnavailable`, and `ProviderRateLimited`. Keep `ContextLengthUnknownError`, `IntrospectionUnavailableError`, `ProviderRateLimitedError`, `ProviderStatusError`.

### Content assertions

- `sh -c '! git grep -nP "\\b(ContextLengthUnknown|IntrospectionUnavailable|ProviderRateLimited)\\b" -- src/substrate_language_models/__init__.py | grep -v Error'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_language_models/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_language_models/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/test_exceptions.py tests/substrate_language_models/test_metering.py` returns 0

## self-review checklist

- [x] Prerequisites named.
- [x] One file.
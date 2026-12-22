---
id: 004
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 004 — language-model adapter exceptions drop bare aliases

## scope

`substrate_language_models/exceptions.py` keeps only `IntrospectionUnavailableError`, `ContextLengthUnknownError`, and `ProviderRateLimitedError`; parallel-change aliases go.

## prerequisites

- 005 (`substrate_language_models/__init__.py` no longer imports the aliases)
- 006 (`model_capabilities.py` and `rate_limit.py` no longer import the aliases)

## context_files

- `src/substrate_language_models/exceptions.py`

## signal contract

### Emits

- none — behavior-preserving

## artifact contract

### Files modified

- `src/substrate_language_models/exceptions.py`

### Edits

Delete the three lines assigning `IntrospectionUnavailable`, `ContextLengthUnknown`, and `ProviderRateLimited` to their `*Error` classes.

### Content assertions

- `sh -c '! git grep -nP "IntrospectionUnavailable =|ContextLengthUnknown =|ProviderRateLimited =" -- src/substrate_language_models/exceptions.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_language_models/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_language_models/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
Do not pytest `tests/substrate_language_models/test_exceptions.py` on this card: it still imports the aliases until card 254.

## done criteria

No bare alias assignments remain in `exceptions.py`.

## self-review checklist

- [x] One file, one concept.
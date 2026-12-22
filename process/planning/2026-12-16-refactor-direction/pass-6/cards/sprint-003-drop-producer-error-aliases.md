---
id: 003
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 003 — Producer errors use only `*Error` names in the package face

## scope

`producer/exceptions.py` drops the `EmbeddedRunFailed` and `InnerRootRequired` aliases. `producer/__init__.py` imports and exports only the `*Error` classes.

## prerequisites

- 011 (`src/substrate/__init__.py` no longer imports `EmbeddedRunFailed` or `InnerRootRequired`)

## context_files

- `src/substrate/producer/exceptions.py`
- `src/substrate/producer/__init__.py`
- `src/substrate/producer/topology_producer.py` (uses `EmbeddedRunFailedError`)

## signal contract

### Emits

- none — behavior-preserving

### Invariants

- `topology_producer.py` still raises `EmbeddedRunFailedError`.

## artifact contract

### Files modified

- `src/substrate/producer/exceptions.py`
- `src/substrate/producer/__init__.py`

### Edits

**`producer/exceptions.py`:** delete `EmbeddedRunFailed = EmbeddedRunFailedError` and `InnerRootRequired = InnerRootRequiredError`.

**`producer/__init__.py`:** remove imports and `__all__` entries for `EmbeddedRunFailed` and `InnerRootRequired`; keep `EmbeddedRunFailedError`, `InnerRootRequiredError`.

### Content assertions

- `sh -c '! git grep -nP "\\bEmbeddedRunFailed\\b" -- src/substrate/producer/exceptions.py src/substrate/producer/__init__.py | grep -v EmbeddedRunFailedError'`
- `sh -c '! git grep -nP "\\bInnerRootRequired\\b" -- src/substrate/producer/exceptions.py src/substrate/producer/__init__.py | grep -v InnerRootRequiredError'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/exceptions.py src/substrate/producer/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/exceptions.py src/substrate/producer/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
Do not pytest `tests/producer/test_exceptions.py` on this card: it still imports the aliases until card 252.

## rules

- 6, 12: `topology_producer` already uses `EmbeddedRunFailedError`.

## done criteria

Producer package `__init__.py` names only `EmbeddedRunFailedError` and `InnerRootRequiredError`.

## self-review checklist

- [x] Two files, one concept.
- [x] Checks listed.
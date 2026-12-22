---
id: 018
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 018 — `producer/definition.py` and `producer/failure.py` go

## scope

Remove the deprecated re-exports; use `producer/producer.py` and `producer/error_to_event.py`.

## prerequisites

- 011
- 266 (`pyproject.toml` no longer names `substrate.producer.definition`; the commit hook runs `lint-imports`)

## artifact contract

### Files removed

- `src/substrate/producer/definition.py`
- `src/substrate/producer/failure.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` (remove both lines under `producer/` in target tree and from "Modules that leave")

### Edits

`git rm src/substrate/producer/definition.py src/substrate/producer/failure.py`

### Content assertions

- `sh -c '! test -f src/substrate/producer/definition.py && ! test -f src/substrate/producer/failure.py'`
- `sh -c '! git grep -n producer.definition -- src/substrate'`
- `sh -c '! git grep -n producer.failure -- src/substrate'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

Do not pytest `tests/producer/test_producer_runs_from_declaration.py` on this card: it still imports `ProducerFactory` from the deleted module until card 084.

## signal contract

### Emits

- none — behavior-preserving

## self-review checklist

- [x] Two files, one concept (old producer paths).
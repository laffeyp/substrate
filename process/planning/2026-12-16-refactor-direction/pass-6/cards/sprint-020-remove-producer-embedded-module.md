---
id: 020
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 020 — `producer/embedded.py` goes

## scope

Remove the deprecated embedded inner-run machinery; `producer/topology_producer.py` is the replacement.

## prerequisites

- 011
- 266 (`pyproject.toml` no longer names `substrate.producer.embedded`; the commit hook runs `lint-imports`)
- 261 (`tests/topology/test_describe.py` no longer imports `Embedded`)

## context_files

- `src/substrate/producer/topology_producer.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`

## artifact contract

### Files removed

- `src/substrate/producer/embedded.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` (target tree and "Modules that leave")

### Edits

`git rm src/substrate/producer/embedded.py`

### Content assertions

- `sh -c '! test -f src/substrate/producer/embedded.py'`
- `sh -c '! git grep -n producer.embedded -- src/substrate'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/topology_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

Do not pytest `tests/producer/test_composition.py` on this card: it still imports `producer.embedded` until cards 091–092.

## signal contract

### Emits

- none — behavior-preserving

## rules

- 11: delete unused code; 12: `topology_producer` remains.

## self-review checklist

- [x] Runs before removing `runtime/execution.py` (card 021).
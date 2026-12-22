---
id: 007
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 007 — tools package exports only `ToolCancelledError`

## scope

`substrate_tools/exceptions.py` and `substrate_tools/__init__.py` drop the `ToolCancelled` alias; `ToolCancelledError` stays.

## prerequisites

- none

## context_files

- `src/substrate_tools/exceptions.py`
- `src/substrate_tools/__init__.py`
- `src/substrate_tools/file_tools.py` (raises `ToolCancelledError`)

## signal contract

### Emits

- none — behavior-preserving

## artifact contract

### Files modified

- `src/substrate_tools/exceptions.py`
- `src/substrate_tools/__init__.py`

### Edits

Delete `ToolCancelled = ToolCancelledError` and remove `ToolCancelled` from `__init__.py` import and `__all__`.

### Content assertions

- `sh -c '! git grep -nP "\\bToolCancelled\\b" -- src/substrate_tools/exceptions.py src/substrate_tools/__init__.py | grep -v ToolCancelledError'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/exceptions.py src/substrate_tools/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/exceptions.py src/substrate_tools/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
Do not pytest `tests/substrate_tools/test_exceptions.py` on this card: it still imports `ToolCancelled` until card 255.

## self-review checklist

- [x] Two files, one concept.
---
id: 255
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 255 — tools exception alias tests go

## scope

`tests/substrate_tools/test_exceptions.py` is deleted; it exists only to assert that `ToolCancelled` catches `ToolCancelledError`, which pass 6 removes from `substrate_tools/exceptions.py` and the package face.

## prerequisites

- Pass 6 card 007 (tools package exports only `ToolCancelledError`, deck `DECK-src.md`).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/cards/sprint-007-tools-face-without-tool-cancelled-alias.md`
- `tests/substrate_tools/test_exceptions.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No other file imports this test module.

## artifact contract

### Files created

- none

### Files modified

- none

### Files removed

- `tests/substrate_tools/test_exceptions.py`

### Content assertions

- `sh -c 'test ! -f tests/substrate_tools/test_exceptions.py'`
- `sh -c '! git grep -n tests/substrate_tools/test_exceptions.py tests/'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools -q` returns 0

## observation contract

None.

## rules

- 6: `ToolCancelledError` is the public name.
- C12: the module tests only the removed alias.

## done criteria

No test module remains for the `ToolCancelled` alias.

## notes

S5 overflow (deck `DECK-tests-other.md`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Artifact contract is gradable.
- [x] One concept; one file removed.
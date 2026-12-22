---
id: 252
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 252 — producer exception alias tests go

## scope

`tests/producer/test_exceptions.py` is deleted; it exists only to assert that the parallel-change aliases `EmbeddedRunFailed` and `InnerRootRequired` catch the renamed errors, which pass 6 removes from `producer/exceptions.py` and the package face.

## prerequisites

- Pass 6 card 003 (producer package drops embedding error aliases, deck `DECK-src.md`).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/cards/sprint-003-drop-producer-error-aliases.md`
- `tests/producer/test_exceptions.py`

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

- `tests/producer/test_exceptions.py`

### Content assertions

- `sh -c 'test ! -f tests/producer/test_exceptions.py'`
- `sh -c '! git grep -n tests/producer/test_exceptions.py tests/'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/producer` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/producer` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer -q` returns 0

## observation contract

None.

## rules

- 6: public errors end in `Error`; alias tests are not kept after contract (card 003).
- C12: the module names only the removed alias classes.

## done criteria

The repository has no test module for producer error aliases.

## notes

S5 overflow. Inventory G0 treated import path only; full read shows every test targets removed names.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Artifact contract is gradable.
- [x] One concept; one file removed.
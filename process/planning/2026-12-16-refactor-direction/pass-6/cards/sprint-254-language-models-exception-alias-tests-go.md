---
id: 254
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 254 — language models exception alias tests go

## scope

`tests/substrate_language_models/test_exceptions.py` is deleted; it exists only to assert that bare alias names `IntrospectionUnavailable`, `ContextLengthUnknown`, and `ProviderRateLimited` catch the renamed errors, which pass 6 removes from `substrate_language_models/exceptions.py` and the package face.

## prerequisites

- Pass 6 cards 004 and 005 (language-model error aliases removed, deck `DECK-src.md`).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/cards/sprint-004-drop-language-model-error-aliases.md`
- `tests/substrate_language_models/test_exceptions.py`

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

- `tests/substrate_language_models/test_exceptions.py`

### Content assertions

- `sh -c 'test ! -f tests/substrate_language_models/test_exceptions.py'`
- `sh -c '! git grep -n tests/substrate_language_models/test_exceptions.py tests/'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_language_models` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_language_models` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models -q` returns 0

## observation contract

None.

## rules

- 6: names end in `Error` after pass 6.
- C12: the module tests only removed alias classes.

## done criteria

No test module remains for language-model error aliases.

## notes

S5 overflow (deck `DECK-tests-other.md`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Artifact contract is gradable.
- [x] One concept; one file removed.
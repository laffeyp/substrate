---
id: 001
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 001 — drop parallel-change aliases from `exceptions.py`

## scope

`src/substrate/exceptions.py` keeps only the `*Error` names for `ProducerNotFound` and `SequenceOutOfRange`; the bare aliases go.

## prerequisites

- 011 (`src/substrate/__init__.py` no longer imports the aliases)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` (errors, rule 6)
- `src/substrate/exceptions.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `ProducerNotFoundError` and `SequenceOutOfRangeError` behave as today.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/exceptions.py`

### Edits

Delete lines assigning `ProducerNotFound = ProducerNotFoundError` and `SequenceOutOfRange = SequenceOutOfRangeError` (lines 42 and 49 as of parent commit).

### Content assertions

- `sh -c '! git grep -nP "\\bProducerNotFound\\b" -- src/substrate/exceptions.py'`
- `sh -c '! git grep -nP "\\bSequenceOutOfRange\\b" -- src/substrate/exceptions.py'`
- `git grep -n ProducerNotFoundError -- src/substrate/exceptions.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
Do not pytest `tests/test_exceptions.py` on this card: it still imports the aliases until card 083.

## observation contract

None; names only.

## rules

- 6: every error name ends in `Error`.
- 12: callers already use `*Error` from parallel change; this removes the old alias only.

## done criteria

`exceptions.py` defines only `ProducerNotFoundError` and `SequenceOutOfRangeError` for those two faults.

## notes

Card 011 has already dropped the aliases from `substrate/__init__.py`. Card 083 rewrites `tests/test_exceptions.py`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
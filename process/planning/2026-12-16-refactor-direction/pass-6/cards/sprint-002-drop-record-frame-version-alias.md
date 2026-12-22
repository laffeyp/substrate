---
id: 002
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 002 — drop `UnsupportedFrameVersion` alias from `record/exceptions.py`

## scope

`record/exceptions.py` exports only `UnsupportedFrameVersionError`; the bare alias goes.

## prerequisites

- 013 (`record/__init__.py` no longer imports the alias)

## context_files

- `../standards/python-form.md`
- `src/substrate/record/exceptions.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Raising and catching `UnsupportedFrameVersionError` is unchanged.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/exceptions.py`

### Edits

Delete line `UnsupportedFrameVersion = UnsupportedFrameVersionError`.

### Content assertions

- `sh -c '! git grep -nP "\\bUnsupportedFrameVersion\\b" -- src/substrate/record/exceptions.py'`

C11a: `git grep -nP '\\bUnsupportedFrameVersion\\b' -- src/substrate/record/exceptions.py` matches the alias line today (exit 0); after the deletion it matches nothing (exit 1) and `!` flips that to 0. Do not pipe through `grep -v UnsupportedFrameVersionError`: that drops the alias line because the line contains both names.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
Do not pytest `tests/record/test_unsupported_frame_version.py` on this card: it still asserts the alias and `baseline=None` until card 253.

## observation contract

None.

## rules

- 6: `Error` suffix on exception classes.

## done criteria

No bare `UnsupportedFrameVersion` remains in `record/exceptions.py`.

## notes

Card 013 has already dropped the alias from `record/__init__.py`. Card 253 rewrites the test.

## self-review checklist

- [x] Scope bounded.
- [x] Gradable assertions.
- [x] One file.
- [x] Signal contract none.
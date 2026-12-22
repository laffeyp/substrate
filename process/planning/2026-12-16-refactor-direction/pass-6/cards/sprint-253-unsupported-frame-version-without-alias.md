---
id: 253
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 253 — unsupported frame version test without alias

## scope

`tests/record/test_unsupported_frame_version.py` drops the test that asserts `substrate.UnsupportedFrameVersion` remains in `__all__`, removes the unused `import substrate`, and removes `baseline` from `RunStarted` fixtures after pass 6 drops the alias and the `RunStarted.baseline` field.

## prerequisites

- Pass 6 cards 002, 008, 011, and 013 (drop `UnsupportedFrameVersion` alias from record exceptions, package faces, and `substrate.__init__`, deck `DECK-src.md`).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/cards/sprint-002-drop-record-frame-version-alias.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/cards/sprint-008-run-started-without-baseline.md`
- `tests/record/test_unsupported_frame_version.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Tests for `UnsupportedFrameVersionError`, older schema decode, and application kinds without version check stay.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_unsupported_frame_version.py`

### Edits

**Imports:** delete the line `import substrate`.

**`_RUN_STARTED` dict:** delete the line `"baseline": None,`.

**Remove** the entire function `test_the_old_name_is_public_and_is_the_same_error`.

**`test_a_supported_version_frame_decodes_to_its_struct`:** in the `RunStarted(...)` call, delete the argument `baseline=None,`.

### Content assertions

- `sh -c '! git grep -n UnsupportedFrameVersion[^E] tests/record/test_unsupported_frame_version.py'`
- `sh -c '! git grep -n "^import substrate" tests/record/test_unsupported_frame_version.py'`
- `sh -c '! git grep -n baseline tests/record/test_unsupported_frame_version.py'`
- `sh -c '! git grep -n test_the_old_name_is_public tests/record/test_unsupported_frame_version.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_unsupported_frame_version.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_unsupported_frame_version.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_unsupported_frame_version.py -q` returns 0

## observation contract

None.

## rules

- 6: only `UnsupportedFrameVersionError` is public after pass 6.
- 21: behavior tests use `Record`, `UnsupportedFrameVersionError`, and lifecycle Structs a caller imports.

## done criteria

The file names neither the bare alias nor `RunStarted.baseline`, and frame-version tests pass.

## notes

S5 overflow. Inventory G0 missed alias and `RunStarted.baseline` fixtures.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Artifact contract is gradable.
- [x] One file, one concept.
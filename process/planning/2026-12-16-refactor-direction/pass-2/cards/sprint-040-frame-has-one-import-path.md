---
id: 040
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 040 — testing_support does not re-export frame

## scope

`src/substrate/testing_support/assertions.py` no longer re-exports `frame`. Its importers are three tests of substrate-ui, which cards 041, 042 and 039 move to one helper that imports `frame` from `substrate.record.framing`.

## prerequisites

- none in substrate

Built with the other substrate cards, before 038, 041, 042 and 039.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, "What does not change" and §1
- `src/substrate/testing_support/assertions.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every other name of the module stays.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/assertions.py`

### Edits

**`src/substrate/testing_support/assertions.py`**, lines 13–14. Old:

```python
from ..record.framing import frame as frame
from ..record.record_reader import load_envelopes
```

New:

```python
from ..record.record_reader import load_envelopes
```

### Content assertions

- `sh -c '! grep -n "framing" src/substrate/testing_support/assertions.py'`
- `sh -c '! git grep -n "assertions import.*frame$" -- src tests research scripts'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/assertions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/assertions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/runtime/test_failure_frames.py tests/runtime/test_resume.py tests/cli/test_failure_surfacing.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: an import path that only tests outside the library use is deleted; `frame` is on the face of `record/`.

## done criteria

`frame` is imported from `record/` only.

## notes

`git grep -nP '\bframe(_envelope)?\(|import frame|frame as|framing'` over both worktrees finds three importers of `frame` from this module, all in `substrate-ui/tests/orchestration/`: `registry/test_boot_scan_restart.py:106`, `registry/test_lazy_turn_index.py:53` and `session/test_session_turn_numbering.py:17`. They fail from this commit until their cards are committed. The module itself does not call it. `substrate_boundary.py` takes only `assert_event` and `assert_no_event`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

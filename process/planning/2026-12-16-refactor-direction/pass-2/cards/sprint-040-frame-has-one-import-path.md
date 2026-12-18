---
id: 040
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 040 — testing_support does not re-export frame

## scope

`src/substrate/testing_support/assertions.py` no longer re-exports `frame`. Its one importer was a test of substrate-ui, which card 039 points at `substrate.record.framing`.

## prerequisites

- none in substrate

Built before 038 and 039, with the other substrate cards.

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

- 11: an import path with no importer is deleted; `frame` is on the face of `record/`.

## done criteria

`frame` is imported from `record/` only.

## notes

`git grep -nE 'import frame|assertions import'` over substrate and substrate-ui finds one importer of `frame` from this module, `substrate-ui/tests/orchestration/registry/test_boot_scan_restart.py:106`. The module itself does not call it. `substrate_boundary.py` takes only `assert_event` and `assert_no_event`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

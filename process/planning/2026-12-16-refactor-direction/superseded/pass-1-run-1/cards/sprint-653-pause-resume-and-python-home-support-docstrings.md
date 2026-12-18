# Sprint 653 — `tests/support/pause_resume.py` and `tests/support/python_home.py` open with one plain sentence

```yaml
---
id: 653
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No written card before this one changes either file.

## scope

Give `tests/support/pause_resume.py` and `tests/support/python_home.py`, two test helper modules with no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and the tests that import them pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/support/pause_resume.py` (69 lines)
- `tests/support/python_home.py` (16 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No code changes. `stage1.__qualname__` and `stage2.__qualname__` (lines 42–43 at `fbddbee4`, lines 44–45 after this card) keep their values, so the fingerprints in records written from this topology do not change.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/pause_resume.py`
- `tests/support/python_home.py`

### Steps

1. In `tests/support/pause_resume.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from enum import StrEnum`), insert these two lines (the sentence, then a blank line):

```python
"""A two-stage topology that pauses for an `ApprovalGranted` event and resumes on it."""

```

   The file is then 71 lines.

2. In `tests/support/python_home.py`, after line 2 and before line 3 (`from __future__ import annotations`), insert these two lines:

```python
"""Sets a bundled app's `PYTHONHOME` and releases it, for the Python-home tests."""

```

   The file is then 18 lines.

### Content assertions

- `sed -n 3p tests/support/pause_resume.py` prints `"""A two-stage topology that pauses for an `ApprovalGranted` event and resumes on it."""`.
- `sed -n 3p tests/support/python_home.py` prints `"""Sets a bundled app's `PYTHONHOME` and releases it, for the Python-home tests."""`.
- `test "$(wc -l < tests/support/pause_resume.py | tr -d ' ')" = 71 && test "$(wc -l < tests/support/python_home.py | tr -d ' ')" = 18` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/pause_resume.py tests/support/python_home.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/pause_resume.py tests/support/python_home.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_external_event.py tests/kernel/test_hold_resumed_run_start.py tests/kernel/test_record_runs.py tests/command_line/test_python_home.py tests/agents/tools/test_bash_environment.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4`. The first three files import `pause_resume`. The other two import `python_home`, which `tests/conftest.py` also loads.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-49 and G4-50 (no module docstring). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

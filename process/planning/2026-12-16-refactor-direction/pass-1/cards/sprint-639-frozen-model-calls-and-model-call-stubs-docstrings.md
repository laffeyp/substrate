# Sprint 639 — `tests/support/frozen_model_calls.py` and `tests/support/model_call_stubs.py` open with one plain sentence

```yaml
---
id: 639
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 521 leaves both files: 521 changes import lines only (lines 9–10 of the first, line 8 of the second) and keeps each file's length.

## scope

Replace the module docstring of `tests/support/frozen_model_calls.py` (lines 3–5, which cite "pre-stage-6" and "card 407c") with one plain sentence, and give `tests/support/model_call_stubs.py`, which has no module docstring, one. The property to check: each file's module docstring is the one line below, and the tests that import them pass.

## prerequisites

- 521

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/support/frozen_model_calls.py` (48 lines)
- `tests/support/model_call_stubs.py` (30 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No code changes; the imports as card 521 leaves them stay.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/frozen_model_calls.py`
- `tests/support/model_call_stubs.py`

### Steps

1. In `tests/support/frozen_model_calls.py`, replace lines 3–5.

   Old:

```python
"""Frozen copy of the pre-stage-6 model-call seam (`call_responder` family), preserved as the
byte-identity reference after the live functions were removed in card 407c. Do not edit to track
live code; it is the 'before.' Mirrors the pre*.py snapshot convention."""
```

   New:

```python
"""A frozen copy of the old `call_responder` functions, the reference byte-identity tests read."""
```

   Line 4 stays blank and line 5 is then `import asyncio`. The file is then 46 lines.

2. In `tests/support/model_call_stubs.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from __future__ import annotations`), insert these two lines (the sentence, then a blank line):

```python
"""Stub model Responders that raise or answer one text, and a helper that drains a body."""

```

   The file is then 32 lines.

### Content assertions

- `sed -n 3p tests/support/frozen_model_calls.py` prints `"""A frozen copy of the old `call_responder` functions, the reference byte-identity tests read."""`.
- `sed -n 3p tests/support/model_call_stubs.py` prints `"""Stub model Responders that raise or answer one text, and a helper that drains a body."""`.
- `test "$(wc -l < tests/support/frozen_model_calls.py | tr -d ' ')" = 46 && test "$(wc -l < tests/support/model_call_stubs.py | tr -d ' ')" = 32` returns 0.
- `sh -c "! grep -qE 'stage-6|407c' tests/support/frozen_model_calls.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/frozen_model_calls.py tests/support/model_call_stubs.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/frozen_model_calls.py tests/support/model_call_stubs.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_model_request.py tests/agents/models/test_respond_seam.py tests/agents/patterns/test_coding_flow_drafter_failure.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4` (12 tests); these three files import the two helpers.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-21 and G4-22. The gap-B search of `DECK-chunk-1.md` asked for a number after "stage " with a space; "pre-stage-6" escaped it.
- Old text goes (chunk 1 Settled 9). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 650 — `test_run_finalised_is_terminal.py` and `tests/record/support.py` open with one plain sentence

```yaml
---
id: 650
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No written card before this one changes either file.

## scope

Give `tests/kernel/test_run_finalised_is_terminal.py` and `tests/record/support.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and the tests that are or import them pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_run_finalised_is_terminal.py` (147 lines)
- `tests/record/support.py` (247 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No code changes; no test is removed or skipped. The committed records under `tests/fixtures/records/` are not regenerated.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_run_finalised_is_terminal.py`
- `tests/record/support.py`

### Steps

1. In `tests/kernel/test_run_finalised_is_terminal.py`, line 3 is blank and line 4 is `from __future__ import annotations`. After line 2 (`# Copyright (C) 2026 Peter Laffey`), insert this one line; the blank line 3 then follows it.

```python
"""Tests that each `RunFinalised` closes its run, and the next frame starts a new run."""
```

   The file is then 148 lines.

2. In `tests/record/support.py`, after line 2 and before line 3 (`import asyncio`), insert these two lines (the sentence, then a blank line):

```python
"""The small topologies the record tests run, and where their committed records sit."""

```

   The file is then 249 lines.

### Content assertions

- `sed -n 3p tests/kernel/test_run_finalised_is_terminal.py` prints `"""Tests that each `RunFinalised` closes its run, and the next frame starts a new run."""`.
- `sed -n 3p tests/record/support.py` prints `"""The small topologies the record tests run, and where their committed records sit."""`.
- `test -z "$(sed -n 4p tests/kernel/test_run_finalised_is_terminal.py)" && test -z "$(sed -n 4p tests/record/support.py)"` returns 0.
- `test "$(wc -l < tests/kernel/test_run_finalised_is_terminal.py | tr -d ' ')" = 148 && test "$(wc -l < tests/record/support.py | tr -d ' ')" = 249` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_run_finalised_is_terminal.py tests/record/support.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_run_finalised_is_terminal.py tests/record/support.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_run_finalised_is_terminal.py tests/record/test_graph.py tests/record/test_narrate.py tests/record/test_record_comparator.py tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py tests/record/test_topology_manifest.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4`; the last six files import `tests.record.support`, whose topologies and record paths the new line leaves as they are.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-43 and G4-44 (no module docstring). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

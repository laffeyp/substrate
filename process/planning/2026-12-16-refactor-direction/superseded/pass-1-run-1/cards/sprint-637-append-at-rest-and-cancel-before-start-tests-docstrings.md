# Sprint 637 — `test_append_at_rest.py` and `test_cancel_before_start.py` open with one plain sentence

```yaml
---
id: 637
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 352 leaves `tests/kernel/test_append_at_rest.py` (it changes line 21, an import, and keeps the file's length). No card before this one changes `tests/kernel/test_cancel_before_start.py`.

## scope

Replace the module docstrings of `tests/kernel/test_append_at_rest.py` (lines 3–8, which open with the card id "K340") and `tests/kernel/test_cancel_before_start.py` (lines 3–12, which open with "K354") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is the one line below, and both pass.

## prerequisites

- 352

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_append_at_rest.py` (204 lines)
- `tests/kernel/test_cancel_before_start.py` (77 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_append_at_rest.py`
- `tests/kernel/test_cancel_before_start.py`

### Steps

1. In `tests/kernel/test_append_at_rest.py`, replace lines 3–8.

   Old:

```python
"""K340 (editor shared item 0(d)): an application event appended to a session's record during a
turn or between turns.

`append_at_rest` appends to a PAUSED record without resuming it: the event, then the pause
restated, so the record still ends paused (kernel vocabulary v0.4, AT-REST APPEND).
"""
```

   New:

```python
"""Tests `append_at_rest`: an event appended to a record at rest, and what it refuses."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 199 lines.

2. In `tests/kernel/test_cancel_before_start.py`, replace lines 3–12.

   Old:

```python
"""K354: a producer cancelled before it starts is recorded, and its run goes on.

The runtime counts a producer in flight when it creates its task, and the count falls only when
the producer's end frame is recorded. A task cancelled before its first step never runs its body,
so it wrote neither `ProducerStarted` nor `ProducerCancelled`: the count stayed up and the run
never ended. An Esc during a session turn's bootstrap does this — the cancel waits in the loop's
queue behind the bootstrap and runs before the new model task's first step (research
`RESEARCH-2026-11-18-core-stalls.md`). These tests put the cancel at that point: right after the
run creates the task, before the task runs.
"""
```

   New:

```python
"""Tests that a Producer cancelled before it starts is recorded and its run still ends."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 68 lines.

### Content assertions

- `sed -n 3p tests/kernel/test_append_at_rest.py` prints `"""Tests `append_at_rest`: an event appended to a record at rest, and what it refuses."""`.
- `sed -n 3p tests/kernel/test_cancel_before_start.py` prints `"""Tests that a Producer cancelled before it starts is recorded and its run still ends."""`.
- `test "$(wc -l < tests/kernel/test_append_at_rest.py | tr -d ' ')" = 199 && test "$(wc -l < tests/kernel/test_cancel_before_start.py | tr -d ' ')" = 68` returns 0.
- `sh -c "! grep -qE 'K340|K354' tests/kernel/test_append_at_rest.py tests/kernel/test_cancel_before_start.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_append_at_rest.py tests/kernel/test_cancel_before_start.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_append_at_rest.py tests/kernel/test_cancel_before_start.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_append_at_rest.py tests/kernel/test_cancel_before_start.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4` (seven and two tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-17 and G4-18. "K340" and "K354" are kernel sprint card ids (Settled G2).
- Old paragraphs go (chunk 1 Settled 9). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

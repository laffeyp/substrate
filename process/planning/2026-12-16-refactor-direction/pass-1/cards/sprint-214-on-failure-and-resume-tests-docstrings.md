# Sprint 214 — the on-failure and resume tests open with one plain sentence

```yaml
---
id: 214
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 085 changes line 14 of `tests/kernel/test_on_failure.py` and card 087 changes import lines of `tests/kernel/test_resume.py`; each keeps its file's line count and leaves the docstring as quoted below.

## scope

Replace the module docstrings of `tests/kernel/test_on_failure.py` (which cites sprint 455) and `tests/kernel/test_resume.py` (which cites F-TERM-3, F-PERS-2 and the path `process/Runtime`, which does not exist) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their eleven tests.

## prerequisites

- 085 (changes line 14 of `test_on_failure.py`; the file stays 70 lines and line 3 is as quoted in step 1)
- 087 (changes import lines of `test_resume.py`; the file stays 188 lines and lines 3–12 are as quoted in step 2)
- Deck order: after 213.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_on_failure.py` (70 lines)
- `tests/kernel/test_resume.py` (188 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no import, test or helper changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_on_failure.py`
- `tests/kernel/test_resume.py`

### Steps

1. In `tests/kernel/test_on_failure.py`, replace line 3.

   Old:

```python
"""`on_failure` (sprint 455): the Decorator over a Producer body that holds the failure path."""
```

   New:

```python
"""Tests that `on_failure` turns a raise in a Producer body into the event its `emit` builds."""
```

   The file stays 70 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `tests/kernel/test_resume.py`, replace lines 3–12.

   Old:

```python
"""Persistent pause/resume (F-TERM-3 / F-PERS-2): a run pauses on pause_await_input,
the process/Runtime is discarded, and a FRESH Runtime.resume() reattaches to the existing
record, restores next_seq from the log tail, injects the external resume event so the
resume Trigger fires the continuation Producer, and drives to a terminal — on the SAME
dense seq sequence as the paused run.

These tests build the topology in the test module so the resume Runtime is genuinely a new
object that knows nothing of the paused run except its on-disk record (the F-PERS-2 promise:
a paused run survives on a named persistent root, resumable by a process that did not start
it)."""
```

   New:

```python
"""Tests that a paused persistent run resumes in a new Runtime from its record alone."""
```

   The file is then 179 lines; the blank line and `from pathlib import Path` follow unchanged.

### Content assertions

- `sed -n 3p tests/kernel/test_on_failure.py` prints `"""Tests that `on_failure` turns a raise in a Producer body into the event its `emit` builds."""`.
- `sed -n 3p tests/kernel/test_resume.py` prints `"""Tests that a paused persistent run resumes in a new Runtime from its record alone."""`.
- `test "$(wc -l < tests/kernel/test_on_failure.py)" -eq 70 && test "$(wc -l < tests/kernel/test_resume.py)" -eq 179` returns 0.
- `sh -c "! grep -qiE 'sprint|F-TERM|F-PERS|process/Runtime' tests/kernel/test_on_failure.py tests/kernel/test_resume.py"` returns 0.
- `head -1 tests/kernel/test_on_failure.py tests/kernel/test_resume.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_on_failure.py tests/kernel/test_resume.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_on_failure.py tests/kernel/test_resume.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_on_failure.py tests/kernel/test_resume.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `11 passed` (5 and 6), as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 121 and 122 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9); the sprint number, the product-spec marks and the path that does not exist go.
- `test_resume.py` also checks that each run reads its events by its own manifest's schema version and that a resume refuses a reserved kind; the sentence names the file's main subject, as PEP 257's one-line summary does.
- `W505` holds docstrings to 100 columns; both new lines are within it (96 and 88).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 225 — the record-writer and replay tests open with one plain sentence

```yaml
---
id: 225
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 103 changes import lines of `tests/record/test_record_writer.py` and `tests/record/test_replay.py` (101 and 171 lines kept) and leaves both docstrings as quoted below.

## scope

Replace the module docstrings of `tests/record/test_record_writer.py` (which cites technical §3, §5 and §3.5) and `tests/record/test_replay.py` (which cites technical §12 and D-5) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their fifteen tests.

## prerequisites

- 103 (lines 3–6 of `test_record_writer.py` and lines 3–4 of `test_replay.py` are as quoted below)
- Deck order: after 224.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_record_writer.py` (101 lines)
- `tests/record/test_replay.py` (171 lines)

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

- `tests/record/test_record_writer.py`
- `tests/record/test_replay.py`

### Steps

1. In `tests/record/test_record_writer.py`, replace lines 3–6.

   Old:

```python
"""Tests for the run record writer/reader/recovery (technical §3, §5).

Covers conformance check 16 (torn-tail recovery) in miniature and the
manifest-is-advisory / segments-are-authoritative invariant (§3.5)."""
```

   New:

```python
"""Tests the record writer, segment rolling, and gap and torn-tail detection on read."""
```

   The file is then 98 lines; the blank line and `import pytest` follow unchanged.

2. In `tests/record/test_replay.py`, replace lines 3–4.

   Old:

```python
"""Replay engine tests (technical §12): Level 1 (stream/counts), Level 2 (input-hash
verification, D-5), Level 3(a) precondition gate (honest refusal), Level 3(b) deferred."""
```

   New:

```python
"""Tests replay at levels 1, 2 and 3a, and its refusal of level 3b and unknown levels."""
```

   The file is then 170 lines; the blank line and `from enum import StrEnum` follow unchanged.

### Content assertions

- `sed -n 3p tests/record/test_record_writer.py` prints `"""Tests the record writer, segment rolling, and gap and torn-tail detection on read."""`.
- `sed -n 3p tests/record/test_replay.py` prints `"""Tests replay at levels 1, 2 and 3a, and its refusal of level 3b and unknown levels."""`.
- `test "$(wc -l < tests/record/test_record_writer.py)" -eq 98 && test "$(wc -l < tests/record/test_replay.py)" -eq 170` returns 0.
- `sh -c "! grep -qE '§|D-5|conformance check' tests/record/test_record_writer.py tests/record/test_replay.py"` returns 0.
- `head -1 tests/record/test_record_writer.py tests/record/test_replay.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_writer.py tests/record/test_replay.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_writer.py tests/record/test_replay.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_record_writer.py tests/record/test_replay.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `15 passed` (6 and 9), as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 143 and 144 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9).
- `W505` holds docstrings to 100 columns; both new lines are within it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

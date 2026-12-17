# Sprint 221 — the framing and graph tests open with one plain sentence

```yaml
---
id: 221
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 098 changes import lines of `tests/record/test_framing.py` (159 lines kept) and card 099 import lines of `tests/record/test_graph.py` (253 lines kept); neither touches the docstrings quoted below.

## scope

Replace the module docstrings of `tests/record/test_framing.py` (which cites technical §3.3) and `tests/record/test_graph.py` (which cites Wave 12) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their 30 tests.

## prerequisites

- 098 (`test_framing.py` stays 159 lines; line 3 is as quoted in step 1)
- 099 (`test_graph.py` stays 253 lines; lines 3–8 are as quoted in step 2)
- Deck order: after 220.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_framing.py` (159 lines)
- `tests/record/test_graph.py` (253 lines)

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

- `tests/record/test_framing.py`
- `tests/record/test_graph.py`

### Steps

1. In `tests/record/test_framing.py`, replace line 3.

   Old:

```python
"""Tests for the frame format and torn-tail recovery (technical §3.3)."""
```

   New:

```python
"""Tests the record frame format, its CRC check and torn-tail recovery."""
```

   The file stays 159 lines; the blank line and `import pytest` follow unchanged.

2. In `tests/record/test_graph.py`, replace lines 3–8.

   Old:

```python
"""Graph-projection tests (Wave 12 prep): topology_graph (static structure) and run_graph
(dynamic run-as-graph). Both are pure read-only projections — same record, same graph; they
accept a root path or an iterable of envelopes; they cite seqs. These pin the structure/edges,
the spawn forest with lifecycle spans, the concurrency the spans encode, and the edge cases
(a still-running instance, a record with no manifest).
"""
```

   New:

```python
"""Tests the topology graph and run graph projections of a run record."""
```

   The file is then 248 lines; the blank line and `import pathlib` follow unchanged.

### Content assertions

- `sed -n 3p tests/record/test_framing.py` prints `"""Tests the record frame format, its CRC check and torn-tail recovery."""`.
- `sed -n 3p tests/record/test_graph.py` prints `"""Tests the topology graph and run graph projections of a run record."""`.
- `test "$(wc -l < tests/record/test_framing.py)" -eq 159 && test "$(wc -l < tests/record/test_graph.py)" -eq 248` returns 0.
- `sh -c "! grep -qiE '§|wave' tests/record/test_framing.py tests/record/test_graph.py"` returns 0.
- `head -1 tests/record/test_framing.py tests/record/test_graph.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_framing.py tests/record/test_graph.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_framing.py tests/record/test_graph.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_framing.py tests/record/test_graph.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `30 passed` (13 and 17), as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 135 and 136 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9).
- `W505` holds docstrings to 100 columns; both new lines are within it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

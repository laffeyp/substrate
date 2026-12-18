# Sprint 211 — `tests/kernel/test_event_types.py` and `tests/kernel/test_failure_frames.py` open with one plain sentence

```yaml
---
id: 211
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. Card 082 changes `test_failure_frames.py` first: it replaces lines 34–36 with three lines (`from substrate.producer import Producer`, `from substrate.view import View`, `from substrate.names import ViewName`), and card 148 then changes the third to `from substrate.view import ViewName`. The docstring and its line numbers, quoted below, are as 082 and 148 leave them. No card of 054–108 changes `test_event_types.py`.

## scope

Replace the module docstring of `tests/kernel/test_event_types.py` (line 3) and of `tests/kernel/test_failure_frames.py` (lines 3–18) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 and card 082's import lines are unchanged, and both files still collect and pass the same tests.

## prerequisites

- 082 (`test_failure_frames.py` imports `Producer`, `View` and `ViewName` from `substrate.producer`, `substrate.view` and `substrate.names`)
- 148 (`test_failure_frames.py` imports `ViewName` from `substrate.view`)
- Deck order: this card runs after 210.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_event_types.py` (58 lines)
- `tests/kernel/test_failure_frames.py` (161 lines, after 082)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_event_types.py` keeps its six test functions and `test_failure_frames.py` its four.
- The fixtures under `tests/fixtures/characterization/` are not touched.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_event_types.py`
- `tests/kernel/test_failure_frames.py`

### Steps

1. In `tests/kernel/test_event_types.py`, replace line 3.

   Old line 3:

```python
"""Tests for the core envelope types (src/substrate/types.py)."""
```

   New line 3:

```python
"""Tests the Event, ProducerRef, BlobRef and Subscription types."""
```

2. In `tests/kernel/test_failure_frames.py`, replace lines 3–18 with one line.

   Old lines 3–18:

```python
"""Sprint 367 — frame-stream pins for the three KERNEL-INTERNAL failure terminals.

Card 361 pinned the two application-surfaced failure paths (`cli_failure`,
`fragment_source_failure`). The kernel's own failure terminals were not pinned: the
RunFinalised a View raising in `update()` writes (`_view_failure`), the one a
writer-internal raise writes (`RunTerminator.record_kernel_error`), and the one a run that goes
quiescent under a never-finalising policy writes (`RunTerminator.fail_stuck_quiescent`).

Stage 4 (card 367) routes all three through the one `AppendCycle._append`, so these pins
guard that the unification left every frame byte-identical. Each pins the whole frame stream
of a deterministic provoker against a committed fixture, using 359's comparator via the 361
helper — the comparator ignores the per-run metadata (`t`, `run_id`, instance ULIDs) and
sentinels the error repr, so these pure in-memory topologies need no normalization beyond the
361 convention. A planted change to a failure frame makes the comparison non-empty
(`test_planted_change_to_a_failure_frame_is_caught`).
"""
```

   New line 3:

```python
"""Tests the run records of a View failure, a kernel error and a stuck run against fixtures."""
```

After the steps, `test_event_types.py` has 58 lines and `test_failure_frames.py` 146.

### Content assertions

- `grep -cxF '"""Tests the Event, ProducerRef, BlobRef and Subscription types."""' tests/kernel/test_event_types.py` prints `1`.
- `grep -cxF '"""Tests the run records of a View failure, a kernel error and a stuck run against fixtures."""' tests/kernel/test_failure_frames.py` prints `1`.
- `sed -n 5p tests/kernel/test_event_types.py` prints `import msgspec`.
- `sed -n 5p tests/kernel/test_failure_frames.py` prints `from __future__ import annotations`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/kernel/test_event_types.py tests/kernel/test_failure_frames.py` prints `1` for each file.
- `grep -c '^from substrate.view import ViewName$' tests/kernel/test_failure_frames.py` prints `1`.
- `sh -c "! grep -nE 'types\.py|Sprint|Stage|Card 361' tests/kernel/test_event_types.py tests/kernel/test_failure_frames.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_event_types.py` prints `6`.
- `grep -cE '^(async )?def test_' tests/kernel/test_failure_frames.py` prints `4`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_event_types.py tests/kernel/test_failure_frames.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_event_types.py tests/kernel/test_failure_frames.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_event_types.py tests/kernel/test_failure_frames.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command above reports `10 passed` (run at `76feb96b`; 082 changes no test).
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their ten tests, and every command above returns 0.

## notes

- Gap-B entries 115 and 116: `test_event_types.py` names `src/substrate/types.py`, which does not exist (the types live in `src/substrate/event.py`); `test_failure_frames.py` cites "sprint 3" and "stage 4".
- Card 082's notes say it leaves the docstring of `test_failure_frames.py` alone; this card is the one that changes it.
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

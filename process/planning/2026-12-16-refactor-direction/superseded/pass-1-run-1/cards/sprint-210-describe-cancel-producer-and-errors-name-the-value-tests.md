# Sprint 210 — `tests/kernel/test_cancel_producer.py` and `tests/kernel/test_errors_name_the_value.py` open with one plain sentence

```yaml
---
id: 210
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. Two cards change these files first, each one import line for one: 079 changes lines 38 and 40 of `test_cancel_producer.py` (to `from substrate.event import PRODUCER_CANCELLED, RUN_FINALISED` and `from substrate.producer import Producer`), and 081 changes lines 17, 22 and 23 of `test_errors_name_the_value.py` (to `from substrate.event import PRODUCER_FAILED`, `from substrate.producer import Producer` and `from substrate.exceptions import describe_error`). The docstrings and their line numbers, quoted below, are as those cards leave them.

## scope

Replace the module docstring of `tests/kernel/test_cancel_producer.py` (lines 3–20) and of `tests/kernel/test_errors_name_the_value.py` (lines 3–8) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 and the import lines of 079 and 081 are unchanged, and both files still collect and pass the same tests.

## prerequisites

- 079 (`test_cancel_producer.py` imports from `substrate.event` and `substrate.producer`)
- 081 (`test_errors_name_the_value.py` imports from `substrate.event`, `substrate.producer` and `substrate.exceptions`)
- Deck order: this card runs after 209.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_cancel_producer.py` (315 lines, after 079)
- `tests/kernel/test_errors_name_the_value.py` (96 lines, after 081)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_cancel_producer.py` keeps its nine test functions and `test_errors_name_the_value.py` its six.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_cancel_producer.py`
- `tests/kernel/test_errors_name_the_value.py`

### Steps

1. In `tests/kernel/test_cancel_producer.py`, replace lines 3–20 with one line.

   Old lines 3–20:

```python
"""Sprint 217c — Runtime.cancel_producer(instance) with the v0.3 provenance annotation.

Nine tests covering the primitive contract:

  1. Cancel a running producer by instance → ProducerRef returned; ProducerCancelled
     lands with cause="external", caller="test".
  2. Cross-thread cancel via loop.call_soon_threadsafe → same envelope shape.
  3. Cancel on an unknown instance → None; no envelope.
  4. Cancel on an already-done instance → None; no envelope.
  5. Cancel a wait_for-wrapped producer (wall budget) → CancelledError propagates cleanly;
     ProducerCancelled carries cause="external", NOT error="budget_exceeded".
  6. Policy path (`_cancel_others`) writes cause="policy", caller=<policy name>.
  7. Topology WITH a park-on-interrupt ProducerCancelled subscriber → Park fires,
     pause_await_input pauses.
  8. Topology WITHOUT any ProducerCancelled subscriber → run ends cleanly at
     quiescence; RunFinalised lands.
  9. Cancel called before Runtime.run/.resume → RuntimeError.
"""
```

   New line 3:

```python
"""Tests `Runtime.cancel_producer` and the cause and caller it records on ProducerCancelled."""
```

2. In `tests/kernel/test_errors_name_the_value.py`, replace lines 3–8 with one line.

   Old lines 3–8:

```python
"""Kernel sprint 297: an error names the value it failed on (design spec §6.2).

`repr()` of an `OSError` keeps errno and the OS text and drops the path, so a session's record read
`FileNotFoundError(2, 'No such file or directory')` for a working folder no one could see. Each test
reads the text a reader of the record, or of a raised error, actually gets.
"""
```

   New line 3:

```python
"""Tests that an error, raised or written to the run record, names the value it failed on."""
```

After the steps, `test_cancel_producer.py` has 298 lines and `test_errors_name_the_value.py` 91.

### Content assertions

- ``grep -cxF '"""Tests `Runtime.cancel_producer` and the cause and caller it records on ProducerCancelled."""' tests/kernel/test_cancel_producer.py`` prints `1`.
- `grep -cxF '"""Tests that an error, raised or written to the run record, names the value it failed on."""' tests/kernel/test_errors_name_the_value.py` prints `1`.
- `sed -n 5p tests/kernel/test_cancel_producer.py` prints `from __future__ import annotations`.
- `sed -n 5p tests/kernel/test_errors_name_the_value.py` prints `from __future__ import annotations`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/kernel/test_cancel_producer.py tests/kernel/test_errors_name_the_value.py` prints `1` for each file.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_cancel_producer.py tests/kernel/test_errors_name_the_value.py` prints `1` for each file.
- `sh -c "! grep -niE 'sprint|§' tests/kernel/test_cancel_producer.py tests/kernel/test_errors_name_the_value.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_cancel_producer.py` prints `9`.
- `grep -cE '^(async )?def test_' tests/kernel/test_errors_name_the_value.py` prints `6`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_cancel_producer.py tests/kernel/test_errors_name_the_value.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_cancel_producer.py tests/kernel/test_errors_name_the_value.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_cancel_producer.py tests/kernel/test_errors_name_the_value.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command above reports `15 passed` (run at `76feb96b`; 079 and 081 change no test).
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their fifteen tests, and every command above returns 0.

## notes

- Gap-B entries 113 and 114: `test_cancel_producer.py` cites "sprint 2" (from "Sprint 217c"), `test_errors_name_the_value.py` cites "sprint 2" and "§".
- `test_errors_name_the_value.py` line 95 (old numbering) passes the paths `runtime/execution.py`, `bus.py` and `topology/definition.py` to `sites_writing_a_repr`; they are code, not docstring, and stay.
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

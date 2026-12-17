# Sprint 213 — `tests/kernel/test_liveness.py` and `tests/kernel/test_locking.py` open with one plain sentence

```yaml
---
id: 213
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. Two cards change these files first, each one import line for one: 084 changes line 25 of `test_liveness.py` (to `from substrate.producer import Producer`), and 085 changes line 7 of `test_locking.py` (to `from substrate.exceptions import BusLockedError`). The docstrings and their line numbers, quoted below, are as those cards leave them.

## scope

Replace the module docstring of `tests/kernel/test_liveness.py` (lines 3–13) and of `tests/kernel/test_locking.py` (line 3) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 and the import lines of 084 and 085 are unchanged, and both files still collect and pass the same tests.

## prerequisites

- 084 (`test_liveness.py` imports `Producer` from `substrate.producer`)
- 085 (`test_locking.py` imports `BusLockedError` from `substrate.exceptions`)
- Deck order: this card runs after 212.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_liveness.py` (135 lines, after 084)
- `tests/kernel/test_locking.py` (25 lines, after 085)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_liveness.py` keeps its three test functions and their `timeout(10)` marks, and `test_locking.py` its two.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_liveness.py`
- `tests/kernel/test_locking.py`

### Steps

1. In `tests/kernel/test_liveness.py`, replace lines 3–13 with one line.

   Old lines 3–13:

```python
"""Liveness / termination regression tests (Priority-A safety net).

A self-feeding Trigger — a Producer emitting an event its OWN Trigger subscribes to —
is the kernel's named divergence hazard ("the substrate provides the tools to prevent
it [firing policies, keyed dedup, TerminationPolicy] but does not detect it", kernel §6).
That bug class manifests as a HANG, not a failed assertion, so it must be caught by a
hard timeout. Every test here carries an explicit timeout and asserts the run TERMINATES
with a finite, expected event count when properly bounded.

The suite-wide `timeout = 30` (pyproject) is the backstop; the per-test marks below are
tighter so a regression fails in a couple of seconds, never wedges the machine."""
```

   New line 3:

```python
"""Tests that a self-feeding Trigger bounded by Once, a cooldown or PerKey terminates."""
```

2. In `tests/kernel/test_locking.py`, replace line 3.

   Old line 3:

```python
"""Persistent-bus locking (technical §11) — conformance check 10 in miniature."""
```

   New line 3:

```python
"""Tests that a locked run-record root refuses a second lock until the first is released."""
```

After the steps, `test_liveness.py` has 125 lines and `test_locking.py` 25.

### Content assertions

- `grep -cxF '"""Tests that a self-feeding Trigger bounded by Once, a cooldown or PerKey terminates."""' tests/kernel/test_liveness.py` prints `1`.
- `grep -cxF '"""Tests that a locked run-record root refuses a second lock until the first is released."""' tests/kernel/test_locking.py` prints `1`.
- `sed -n 5p tests/kernel/test_liveness.py` prints `from enum import StrEnum`.
- `sed -n 5p tests/kernel/test_locking.py` prints `import pytest`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/kernel/test_liveness.py tests/kernel/test_locking.py` prints `1` for each file.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_liveness.py` prints `1`.
- `grep -c '^from substrate.exceptions import BusLockedError$' tests/kernel/test_locking.py` prints `1`.
- `grep -c '@pytest.mark.timeout(10)' tests/kernel/test_liveness.py` prints `3`.
- `sh -c "! grep -nE '§|Priority-A' tests/kernel/test_liveness.py tests/kernel/test_locking.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_liveness.py` prints `3`.
- `grep -cE '^(async )?def test_' tests/kernel/test_locking.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_liveness.py tests/kernel/test_locking.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_liveness.py tests/kernel/test_locking.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_liveness.py tests/kernel/test_locking.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command above reports `5 passed` (run at `76feb96b`; 084 and 085 change no test).
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their five tests, and every command above returns 0.

## notes

- Gap-B entries 119 and 120: both cite "§".
- The old `test_liveness.py` docstring explained the per-test timeouts; the `@pytest.mark.timeout(10)` marks and the suite default `timeout = 30` in `pyproject.toml` (line 123) stay and carry that behavior.
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

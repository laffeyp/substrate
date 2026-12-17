# Sprint 212 — `tests/kernel/test_input_check.py` and `tests/kernel/test_lifecycle_structs.py` open with one plain sentence

```yaml
---
id: 212
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. Two cards change these files first, each one import line for one: 083 changes line 15 of `test_input_check.py` (to `from substrate.exceptions import InputTypeError`), and 084 changes lines 20 and 37 of `test_lifecycle_structs.py` (to `from substrate.event import (` and `from substrate.encoding import canonical_bytes`). The docstrings and their line numbers, quoted below, are as those cards leave them.

## scope

Replace the module docstring of `tests/kernel/test_input_check.py` (lines 3–8) and of `tests/kernel/test_lifecycle_structs.py` (lines 3–12) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 and the import lines of 083 and 084 are unchanged, and both files still collect and pass the same tests.

## prerequisites

- 083 (`test_input_check.py` imports `InputTypeError` from `substrate.exceptions`)
- 084 (`test_lifecycle_structs.py` imports from `substrate.event` and `substrate.encoding`)
- Deck order: this card runs after 211.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_input_check.py` (63 lines, after 083)
- `tests/kernel/test_lifecycle_structs.py` (430 lines, after 084)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_input_check.py` keeps its two test functions and `test_lifecycle_structs.py` its four.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_input_check.py`
- `tests/kernel/test_lifecycle_structs.py`

### Steps

1. In `tests/kernel/test_input_check.py`, replace lines 3–8 with one line.

   Old lines 3–8:

```python
"""The accepted Producer input types (technical §8.3 / F-PROD-3, amended K267).

Replaces test_sealing.py: the kernel no longer seals inputs (read-only mappings, tuples); it
validates them here and hands each Producer a fresh decode of the recorded bytes
(test_input_isolation.py). The rejections are unchanged.
"""
```

   New line 3:

```python
"""Tests which Producer input values `check_input` accepts, and that a rejection names its path."""
```

2. In `tests/kernel/test_lifecycle_structs.py`, replace lines 3–12 with one line.

   Old lines 3–12:

```python
"""Byte-identity characterization for the twelve lifecycle Structs (card 366, stage 3).

Each case builds a payload the way the emit site builds it today (a dict literal from
`kernel/sequencer.py` / `kernel/runtime.py`) AND the same payload as the new
`substrate.lifecycle` Struct, then encodes both through `encoding.canonical_bytes` (the
RFC-8785 pipeline) and asserts the bytes are equal. Twelve kinds, every optional-field
variant the emit sites produce, and the `UNSET`-vs-`None` demonstration on TriggerFired.

The dicts here are transcribed from the emit sites, not copied from any run record.
"""
```

   New line 3:

```python
"""Tests that each lifecycle event Struct encodes to the same bytes as its payload dict."""
```

After the steps, `test_input_check.py` has 58 lines and `test_lifecycle_structs.py` 421.

### Content assertions

- ``grep -cxF '"""Tests which Producer input values `check_input` accepts, and that a rejection names its path."""' tests/kernel/test_input_check.py`` prints `1`.
- `grep -cxF '"""Tests that each lifecycle event Struct encodes to the same bytes as its payload dict."""' tests/kernel/test_lifecycle_structs.py` prints `1`.
- `sed -n 5p tests/kernel/test_input_check.py` prints `import datetime`.
- `sed -n 5p tests/kernel/test_lifecycle_structs.py` prints `from __future__ import annotations`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/kernel/test_input_check.py tests/kernel/test_lifecycle_structs.py` prints `1` for each file.
- `grep -c '^from substrate.exceptions import InputTypeError$' tests/kernel/test_input_check.py` prints `1`.
- `grep -c '^from substrate.encoding import canonical_bytes$' tests/kernel/test_lifecycle_structs.py` prints `1`.
- `sh -c "! grep -nE '§|K267|test_sealing|card 366|kernel/sequencer' tests/kernel/test_input_check.py tests/kernel/test_lifecycle_structs.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_input_check.py` prints `2`.
- `grep -cE '^(async )?def test_' tests/kernel/test_lifecycle_structs.py` prints `4`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_input_check.py tests/kernel/test_lifecycle_structs.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_input_check.py tests/kernel/test_lifecycle_structs.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_input_check.py tests/kernel/test_lifecycle_structs.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command above reports `45 passed` (run at `76feb96b`; 083 and 084 change no test): 18 parametrized cases in `test_input_check.py` and 27 in `test_lifecycle_structs.py`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their forty-five tests, and every command above returns 0.

## notes

- Gap-B entries 117 and 118: `test_input_check.py` cites "§", `test_lifecycle_structs.py` cites "stage 3".
- The old docstrings named `test_sealing.py`, `kernel/sequencer.py`, `kernel/runtime.py` and `substrate.lifecycle`, none of which exists in the tree; they leave with the docstrings.
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

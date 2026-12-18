# Sprint 199 — `tests/command_line/test_python_home.py` and `tests/conformance/test_conformance.py` open with one plain sentence

```yaml
---
id: 199
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. No card of 054–108 changes either file.

## scope

Replace the module docstring of `tests/command_line/test_python_home.py` (lines 3–6) and of `tests/conformance/test_conformance.py` (lines 3–8) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 is unchanged, and both files still collect and pass the same tests.

## prerequisites

- none. Deck order: this card runs after 198.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/command_line/test_python_home.py` (20 lines)
- `tests/conformance/test_conformance.py` (90 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_python_home.py` keeps its one test function and `test_conformance.py` its six.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/command_line/test_python_home.py`
- `tests/conformance/test_conformance.py`

### Steps

1. In `tests/command_line/test_python_home.py`, replace lines 3–6 with one line.

   Old lines 3–6:

```python
"""UI sprint 177: the app's Python home stays with the app. In the packaged app the server starts
with PYTHONHOME pointing into the bundle; a user's `python3` run with it died with "Failed to import
encodings module". After `release_python_home`, a session's bash gets no
PYTHONHOME, and the coding gate, which runs the app's own interpreter, gets it back."""
```

   New line 3:

```python
"""Tests that a released Python home leaves PYTHONHOME unset and the app interpreter keeps it."""
```

2. In `tests/conformance/test_conformance.py`, replace lines 3–8 with one line.

   Old lines 3–8:

```python
"""Conformance-harness tests (product §7; the v1.0 release-gate spine).

Asserts the harness itself: the per-check three-state status (PASS/FAIL/DEFERRED), that
check 6 is a GENUINE third state (not a green pass), and the report semantics. Runs with the
perf probe OFF (check 15 has its own dedicated benchmark + an honest open-floor status), so
this stays green and fast while never hiding the deferred/perf truth."""
```

   New line 3:

```python
"""Tests the conformance harness: each check status, a replay mismatch, and the report totals."""
```

After the steps, `test_python_home.py` has 17 lines and `test_conformance.py` 85.

### Content assertions

- `grep -cxF '"""Tests that a released Python home leaves PYTHONHOME unset and the app interpreter keeps it."""' tests/command_line/test_python_home.py` prints `1`.
- `grep -cxF '"""Tests the conformance harness: each check status, a replay mismatch, and the report totals."""' tests/conformance/test_conformance.py` prints `1`.
- `sed -n 5p tests/command_line/test_python_home.py` prints `from __future__ import annotations`.
- `sed -n 5p tests/conformance/test_conformance.py` prints `import pytest`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/command_line/test_python_home.py tests/conformance/test_conformance.py` prints `1` for each file.
- `sh -c "! grep -nE 'sprint|§|product' tests/command_line/test_python_home.py tests/conformance/test_conformance.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/command_line/test_python_home.py` prints `1`.
- `grep -cE '^(async )?def test_' tests/conformance/test_conformance.py` prints `6`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/command_line/test_python_home.py tests/conformance/test_conformance.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/command_line/test_python_home.py tests/conformance/test_conformance.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line/test_python_home.py tests/conformance/test_conformance.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line/test_python_home.py tests/conformance/test_conformance.py -q` reports `7 passed` (run at `76feb96b`).
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their seven tests, and every command above returns 0.

## notes

- Gap-B entries 91 and 92 (deck, "Review corrections", "Gap B, every file"): `test_python_home.py` cites "sprint 1" (from "UI sprint 177"), `test_conformance.py` cites "§".
- Neither file holds a NOTE comment.
- `test_python_home.py` reads its `released` fixture from `tests/conftest.py` and `BUNDLE` from `tests/support/python_home.py`; neither changes.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 208 — `tests/kernel/test_attach.py` and `tests/kernel/test_budget.py` open with one plain sentence

```yaml
---
id: 208
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. Card 077 changes both files first: it replaces line 19 of `test_attach.py` and line 29 of `test_budget.py` (`from substrate.producer.definition import Producer` becomes `from substrate.producer import Producer`), one line for one. The docstrings and their line numbers, quoted below, are as 077 leaves them.

## scope

Replace the module docstring of `tests/kernel/test_attach.py` (lines 3–8) and of `tests/kernel/test_budget.py` (lines 3–21) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 and card 077's import line are unchanged, and both files still collect and pass the same tests.

## prerequisites

- 077 (both files import `Producer` from `substrate.producer`)
- Deck order: this card runs after 207.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_attach.py` (142 lines, after 077)
- `tests/kernel/test_budget.py` (185 lines, after 077)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_attach.py` keeps its six test functions and `test_budget.py` its twelve.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_attach.py`
- `tests/kernel/test_budget.py`

### Steps

1. In `tests/kernel/test_attach.py`, replace lines 3–8 with one line.

   Old lines 3–8:

```python
"""Live-attach follower tests (technical §13, F-PERS-4).

The follower is read-only by construction: it never opens a file for write, never takes
the lock, never signals the writer. These tests exercise (a) reading a closed record,
(b) following a record across simulated growth (partial tail ignored until complete), and
(c) the read-only guarantee (no .lock created, segment bytes + mtime unchanged)."""
```

   New line 3:

```python
"""Tests that the live-attach follower reads a run record in order without writing to it."""
```

2. In `tests/kernel/test_budget.py`, replace lines 3–21 with one line.

   Old lines 3–21:

```python
"""Kernel `Budget` primitive — Sprint 164 (initial), amended Sprint 166 (fold external F6).

Additive kernel change: `producer_kind` accepts an optional `budget: Budget` kwarg.
Sprint 164 stored the budget on the `ProducerKindReg` and exported `Budget` from
`substrate.api`. Sprint 166 amends Budget to use a named `Cap` struct for its axes
so the enforcement site reads `cap.limit` / `cap.reason` at every call site instead
of positional-tuple access that hides which slot is which.

Enforcement is a follow-on runtime sprint (roadmap v2 S1b); this test file covers
registration only.

Tests pin the additive + typed contract:
- Existing producer_kind registrations (no budget) still work; ProducerKindReg.budget is
  None by default.
- A producer_kind with a Budget stores it verbatim on the ProducerKindReg.
- A Budget can carry wall_seconds only, event_counts only, both, or neither.
- Every Cap carries a named `limit` and a named `reason` — no positional tuples.
- Budget and Cap are re-exported from substrate.api.
"""
```

   New line 3:

```python
"""Tests that a Producer Budget and its Caps reach the registration unchanged and are frozen."""
```

After the steps, `test_attach.py` has 137 lines and `test_budget.py` 167.

### Content assertions

- `grep -cxF '"""Tests that the live-attach follower reads a run record in order without writing to it."""' tests/kernel/test_attach.py` prints `1`.
- `grep -cxF '"""Tests that a Producer Budget and its Caps reach the registration unchanged and are frozen."""' tests/kernel/test_budget.py` prints `1`.
- `sed -n 5p tests/kernel/test_attach.py` prints `import os`.
- `sed -n 5p tests/kernel/test_budget.py` prints `from __future__ import annotations`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/kernel/test_attach.py tests/kernel/test_budget.py` prints `1` for each file.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_attach.py tests/kernel/test_budget.py` prints `1` for each file.
- `sh -c "! grep -nE '§|Sprint 16|roadmap|substrate\.api' tests/kernel/test_attach.py tests/kernel/test_budget.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_attach.py` prints `6`.
- `grep -cE '^(async )?def test_' tests/kernel/test_budget.py` prints `12`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_attach.py tests/kernel/test_budget.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_attach.py tests/kernel/test_budget.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_attach.py tests/kernel/test_budget.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command above reports `18 passed` (run at `76feb96b`; 077 changes no test).
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their eighteen tests, and every command above returns 0.

## notes

- Gap-B entries 109 and 110: `test_attach.py` cites "§", `test_budget.py` cites "sprint 1" (from "Sprint 164").
- `test_budget.py` keeps the text "Sprint 199" in a test name and a message (old lines 146 and 156); those are code, not the docstring, and this card does not touch them. The content assertion's pattern `Sprint 16` matches only the old docstring.
- The old `test_budget.py` docstring said Budget and Cap are re-exported from `substrate.api`; the tests import them from `substrate.topology.registration`.
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 209 — `tests/kernel/test_budget_wall_seconds.py` and `tests/kernel/test_cancel_others.py` open with one plain sentence

```yaml
---
id: 209
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. Two cards change these files first, each one import line for one: 078 changes line 37 of `test_budget_wall_seconds.py`, and 079 changes line 21 of `test_cancel_others.py` (`from substrate.producer.definition import Producer` becomes `from substrate.producer import Producer` in both). The docstrings and their line numbers, quoted below, are as those cards leave them.

## scope

Replace the module docstring of `tests/kernel/test_budget_wall_seconds.py` (lines 3–22) and of `tests/kernel/test_cancel_others.py` (lines 3–8) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 and the import lines of 078 and 079 are unchanged, and both files still collect and pass the same tests.

## prerequisites

- 078 (`test_budget_wall_seconds.py` imports `Producer` from `substrate.producer`)
- 079 (`test_cancel_others.py` imports `Producer` from `substrate.producer`)
- Deck order: this card runs after 208.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_budget_wall_seconds.py` (175 lines, after 078)
- `tests/kernel/test_cancel_others.py` (117 lines, after 079)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_budget_wall_seconds.py` keeps its seven test functions and `test_cancel_others.py` its two.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_budget_wall_seconds.py`
- `tests/kernel/test_cancel_others.py`

### Steps

1. In `tests/kernel/test_budget_wall_seconds.py`, replace lines 3–22 with one line.

   Old lines 3–22:

```python
"""Sprint 199 + 199a: kernel enforcement of `Budget.wall_seconds`, structured payload.

A producer_kind that declares `Budget(wall_seconds=Cap(limit=..., reason=...))` and whose
Producer runs longer than `limit` seconds trips the enforcement site inside
`Runtime._producer_task`. The async-for consumer wraps in `asyncio.wait_for`; on TimeoutError
the emitter writes `substrate.ProducerFailed` with:

    payload = {
        "producer": ref,
        "error": "budget_exceeded",          # short human tag
        "budget_exceeded": {                   # typed discrimination block
            "axis": "wall_seconds",
            "limit": <float>,
            "reason": <str from cap.reason>,
        },
    }

Downstream readers check `payload.get("budget_exceeded")` — a typed dict with three fields,
not a string prefix. Sprint 199a fold closed the KIT_DIARY 44 gap by replacing the interim
string wire form with this structured shape."""
```

   New line 3:

```python
"""Tests that a Producer over its wall-seconds Budget fails with a typed budget_exceeded block."""
```

2. In `tests/kernel/test_cancel_others.py`, replace lines 3–8 with one line.

   Old lines 3–8:

```python
"""cancel-others TerminationPolicy path (kernel §8; F-LIFE-2).

Exercises the runtime CANCEL_OTHERS path: when a subject Producer (an adjudicator)
completes, cancel_all_others cancels the still-running others, which emit
substrate.ProducerCancelled on the log; the run continues to quiescence and finalises. The
subject is spared. This is the cancellation observability R-1 demonstrates."""
```

   New line 3:

```python
"""Tests that cancel_all_others cancels the running candidates and spares the adjudicator."""
```

After the steps, `test_budget_wall_seconds.py` has 156 lines and `test_cancel_others.py` 112.

### Content assertions

- `grep -cxF '"""Tests that a Producer over its wall-seconds Budget fails with a typed budget_exceeded block."""' tests/kernel/test_budget_wall_seconds.py` prints `1`.
- `grep -cxF '"""Tests that cancel_all_others cancels the running candidates and spares the adjudicator."""' tests/kernel/test_cancel_others.py` prints `1`.
- `sed -n 5p tests/kernel/test_budget_wall_seconds.py` prints `from __future__ import annotations`.
- `sed -n 5p tests/kernel/test_cancel_others.py` prints `import asyncio`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_others.py` prints `1` for each file.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_others.py` prints `1` for each file.
- `sh -c "! grep -nE '199a|KIT_DIARY|§|F-LIFE' tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_others.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_budget_wall_seconds.py` prints `7`.
- `grep -cE '^(async )?def test_' tests/kernel/test_cancel_others.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_others.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_others.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_others.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command above reports `9 passed` (run at `76feb96b`; 078 and 079 change no test).
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their nine tests, and every command above returns 0.

## notes

- Gap-B entries 111 and 112: `test_budget_wall_seconds.py` cites "sprint 1" (from "Sprint 199"), `test_cancel_others.py` cites "§".
- `test_budget_wall_seconds.py` keeps "Sprint 199" in the message at old line 145, which is code, not the docstring; this card does not touch it. That is why the content assertion searches for `199a`, which only the old docstring holds.
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

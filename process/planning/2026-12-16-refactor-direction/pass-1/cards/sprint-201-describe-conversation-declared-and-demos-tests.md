# Sprint 201 — `tests/examples/conversation/test_conversation_declared.py` and `tests/examples/conversation/test_conversation_demos.py` open with one plain sentence

```yaml
---
id: 201
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. No card of 054–108 changes either file.

## scope

Replace the module docstring of `tests/examples/conversation/test_conversation_declared.py` (lines 3–9) and of `tests/examples/conversation/test_conversation_demos.py` (lines 3–8) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 is unchanged, and both files still collect and pass the same tests.

## prerequisites

- none. Deck order: this card runs after 200.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/conversation/test_conversation_declared.py` (21 lines)
- `tests/examples/conversation/test_conversation_demos.py` (62 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_conversation_declared.py` keeps its one test function and `test_conversation_demos.py` its five.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/conversation/test_conversation_declared.py`
- `tests/examples/conversation/test_conversation_demos.py`

### Steps

1. In `tests/examples/conversation/test_conversation_declared.py`, replace lines 3–9 with one line.

   Old lines 3–9:

```python
"""Sprint 374 — the conversation engine's declaration keeps the instrument Trigger id equal to its
Producer kind.

`web/app/derive/structure.ts` tags an instrument by `t.id === t.start.kind`, so the pair stays
equal in the converted `natural_conversation` topology. The record-level guard for every
conversation-engine topology is the golden master (`test_golden_master_18_360`).
"""
```

   New line 3:

```python
"""Tests that the natural-conversation instrument Trigger is named after its Producer kind."""
```

2. In `tests/examples/conversation/test_conversation_demos.py`, replace lines 3–8 with one line.

   Old lines 3–8:

```python
"""Conversation demos — CI-mode wiring tests (Wave 13).

Each demo (debate / prisoner's dilemma / intel asymmetry) is the conversation substrate plus a
set of speaker prompts; CI mode proves the wiring runs deterministically and finalises. The
real dynamics (the demonstration) are the walkthrough against local LLMs.
"""
```

   New line 3:

```python
"""Tests that the debate, prisoners_dilemma and intel_asymmetry examples run in CI mode."""
```

After the steps, `test_conversation_declared.py` has 15 lines and `test_conversation_demos.py` 57.

### Content assertions

- `grep -cxF '"""Tests that the natural-conversation instrument Trigger is named after its Producer kind."""' tests/examples/conversation/test_conversation_declared.py` prints `1`.
- `grep -cxF '"""Tests that the debate, prisoners_dilemma and intel_asymmetry examples run in CI mode."""' tests/examples/conversation/test_conversation_demos.py` prints `1`.
- `sed -n 5p tests/examples/conversation/test_conversation_declared.py` prints `from __future__ import annotations`.
- `sed -n 5p tests/examples/conversation/test_conversation_demos.py` prints `import pytest`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/examples/conversation/test_conversation_declared.py tests/examples/conversation/test_conversation_demos.py` prints `1` for each file.
- `sh -c "! grep -nE 'Sprint|Wave|structure\.ts' tests/examples/conversation/test_conversation_declared.py tests/examples/conversation/test_conversation_demos.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/examples/conversation/test_conversation_declared.py` prints `1`.
- `grep -cE '^(async )?def test_' tests/examples/conversation/test_conversation_demos.py` prints `5`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_conversation_declared.py tests/examples/conversation/test_conversation_demos.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_conversation_declared.py tests/examples/conversation/test_conversation_demos.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation/test_conversation_declared.py tests/examples/conversation/test_conversation_demos.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command above reports `6 passed` (run at `76feb96b`).
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their six tests, and every command above returns 0.

## notes

- Gap-B entries 95 and 96: `test_conversation_declared.py` cites "sprint 3" (from "Sprint 374"), `test_conversation_demos.py` cites "wave 1" (from "Wave 13").
- The old docstring of `test_conversation_declared.py` names `web/app/derive/structure.ts`, a substrate-ui file, not a path in this repository; it goes with the docstring.
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

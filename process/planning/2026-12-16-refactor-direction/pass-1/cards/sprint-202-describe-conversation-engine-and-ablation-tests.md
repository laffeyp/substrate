# Sprint 202 — `tests/examples/conversation/test_conversation_engine.py` and `tests/examples/conversation/test_natural_conversation_ablation.py` open with one plain sentence

```yaml
---
id: 202
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. No card of 054–108 changes either file.

## scope

Replace the module docstring of `tests/examples/conversation/test_conversation_engine.py` (lines 3–8) and of `tests/examples/conversation/test_natural_conversation_ablation.py` (lines 3–9) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 is unchanged, and both files still collect and pass the same tests.

## prerequisites

- none. Deck order: this card runs after 201.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/conversation/test_conversation_engine.py` (68 lines)
- `tests/examples/conversation/test_natural_conversation_ablation.py` (56 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_conversation_engine.py` keeps its four test functions and `test_natural_conversation_ablation.py` its two.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/conversation/test_conversation_engine.py`
- `tests/examples/conversation/test_natural_conversation_ablation.py`

### Steps

1. In `tests/examples/conversation/test_conversation_engine.py`, replace lines 3–8 with one line.

   Old lines 3–8:

```python
"""Conversation topology — CI structural + pressure tests (Wave 13).

The N-speaker turn-based substrate under debate / prisoner's dilemma / intel asymmetry:
round-robin turns to a budget, deterministic, with a converge-early-stop and the same
liveness/determinism guarantees the Wave-11 topologies hold.
"""
```

   New line 3:

```python
"""Tests that the conversation topology takes turns round-robin, converges early, and replays."""
```

2. In `tests/examples/conversation/test_natural_conversation_ablation.py`, replace lines 3–9 with one line.

   Old lines 3–9:

```python
"""Natural-conversation ablation — the emergence delta is the demo (Wave 13).

Same two thin speakers, same question. WITHOUT instruments: only Turn events — two parallel
monologues. WITH instruments: common ground accretes and a repair detector fires as a
side-effect of every turn, both Routed back into the speakers, so the turns themselves differ.
The delta — not either run alone — is the demonstration of composition.
"""
```

   New line 3:

```python
"""Tests that natural conversation records different turns with instruments than without."""
```

After the steps, `test_conversation_engine.py` has 63 lines and `test_natural_conversation_ablation.py` 50.

### Content assertions

- `grep -cxF '"""Tests that the conversation topology takes turns round-robin, converges early, and replays."""' tests/examples/conversation/test_conversation_engine.py` prints `1`.
- `grep -cxF '"""Tests that natural conversation records different turns with instruments than without."""' tests/examples/conversation/test_natural_conversation_ablation.py` prints `1`.
- `sed -n 5p tests/examples/conversation/test_conversation_engine.py` prints `import pytest`.
- `sed -n 5p tests/examples/conversation/test_natural_conversation_ablation.py` prints `import pytest`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_natural_conversation_ablation.py` prints `1` for each file.
- `sh -c "! grep -nE 'Wave' tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_natural_conversation_ablation.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/examples/conversation/test_conversation_engine.py` prints `4`.
- `grep -cE '^(async )?def test_' tests/examples/conversation/test_natural_conversation_ablation.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_natural_conversation_ablation.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_natural_conversation_ablation.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_natural_conversation_ablation.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command above reports `6 passed` (run at `76feb96b`).
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their six tests, and every command above returns 0.

## notes

- Gap-B entries 97 and 98: both cite "wave 1" (from "Wave 13" and "Wave-11").
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

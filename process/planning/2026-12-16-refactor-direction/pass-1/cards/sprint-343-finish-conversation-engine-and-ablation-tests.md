# Sprint 343 — finish `test_conversation_engine.py` and `test_natural_conversation_ablation.py`

---
id: 343
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/conversation/test_conversation_engine.py` and `tests/examples/conversation/test_natural_conversation_ablation.py` each open with one sentence saying what it tests, with no wave number.

## prerequisites

- none

## context_files

- `tests/examples/conversation/test_conversation_engine.py`
- `tests/examples/conversation/test_natural_conversation_ablation.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the two files above

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/conversation/test_conversation_engine.py`
- `tests/examples/conversation/test_natural_conversation_ablation.py`

### Edits

`tests/examples/conversation/test_conversation_engine.py`, lines 3–8, old:

```python
"""Conversation topology — CI structural + pressure tests (Wave 13).

The N-speaker turn-based substrate under debate / prisoner's dilemma / intel asymmetry:
round-robin turns to a budget, deterministic, with a converge-early-stop and the same
liveness/determinism guarantees the Wave-11 topologies hold.
"""
```

New:

```python
"""Tests that the conversation topology takes turns round-robin, converges early, and replays."""
```

`tests/examples/conversation/test_natural_conversation_ablation.py`, lines 3–9, old:

```python
"""Natural-conversation ablation — the emergence delta is the demo (Wave 13).

Same two thin speakers, same question. WITHOUT instruments: only Turn events — two parallel
monologues. WITH instruments: common ground accretes and a repair detector fires as a
side-effect of every turn, both Routed back into the speakers, so the turns themselves differ.
The delta — not either run alone — is the demonstration of composition.
"""
```

New:

```python
"""Tests that natural conversation records different turns with instruments than without."""
```

### Content assertions

- `grep -qxF '"""Tests that the conversation topology takes turns round-robin, converges early, and replays."""' tests/examples/conversation/test_conversation_engine.py` returns 0
- `grep -qxF '"""Tests that natural conversation records different turns with instruments than without."""' tests/examples/conversation/test_natural_conversation_ablation.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_natural_conversation_ablation.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_natural_conversation_ablation.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_natural_conversation_ablation.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_natural_conversation_ablation.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files open with their sentence and their tests pass.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

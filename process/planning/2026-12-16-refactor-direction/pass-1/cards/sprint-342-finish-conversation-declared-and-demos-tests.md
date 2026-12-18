# Sprint 342 — finish `test_conversation_declared.py` and `test_conversation_demos.py`

---
id: 342
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/conversation/test_conversation_declared.py` and `tests/examples/conversation/test_conversation_demos.py` each open with one sentence saying what it tests, with no sprint or wave number.

## prerequisites

- none

## context_files

- `tests/examples/conversation/test_conversation_declared.py`
- `tests/examples/conversation/test_conversation_demos.py`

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

- `tests/examples/conversation/test_conversation_declared.py`
- `tests/examples/conversation/test_conversation_demos.py`

### Edits

`tests/examples/conversation/test_conversation_declared.py`, lines 3–9, old:

```python
"""Sprint 374 — the conversation engine's declaration keeps the instrument Trigger id equal to its
Producer kind.

`web/app/derive/structure.ts` tags an instrument by `t.id === t.start.kind`, so the pair stays
equal in the converted `natural_conversation` topology. The record-level guard for every
conversation-engine topology is the golden master (`test_golden_master_18_360`).
"""
```

New:

```python
"""Tests that the natural-conversation instrument Trigger is named after its Producer kind."""
```

`tests/examples/conversation/test_conversation_demos.py`, lines 3–8, old:

```python
"""Conversation demos — CI-mode wiring tests (Wave 13).

Each demo (debate / prisoner's dilemma / intel asymmetry) is the conversation substrate plus a
set of speaker prompts; CI mode proves the wiring runs deterministically and finalises. The
real dynamics (the demonstration) are the walkthrough against local LLMs.
"""
```

New:

```python
"""Tests that the debate, prisoners_dilemma and intel_asymmetry examples run in CI mode."""
```

### Content assertions

- `grep -qxF '"""Tests that the natural-conversation instrument Trigger is named after its Producer kind."""' tests/examples/conversation/test_conversation_declared.py` returns 0
- `grep -qxF '"""Tests that the debate, prisoners_dilemma and intel_asymmetry examples run in CI mode."""' tests/examples/conversation/test_conversation_demos.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_conversation_declared.py tests/examples/conversation/test_conversation_demos.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_conversation_declared.py tests/examples/conversation/test_conversation_demos.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/conversation/test_conversation_declared.py tests/examples/conversation/test_conversation_demos.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_conversation_declared.py tests/examples/conversation/test_conversation_demos.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files open with their sentence and their tests pass.

## notes

No test is named `test_golden_master_18_360`, which the old text of `test_conversation_declared.py` cites.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

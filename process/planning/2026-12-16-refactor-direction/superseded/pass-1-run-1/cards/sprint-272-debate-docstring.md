# Sprint 272 — the debate example opens with one plain sentence

```yaml
---
id: 272
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/examples/debate.py`.

## scope

Replace the module docstring of `src/substrate/examples/debate.py` (lines 3–10, which name `../conversation.py`, a path that does not exist; the engine is `conversation/engine.py`) with one plain sentence saying what the file does. The property to check: the module docstring is one line, equal to the sentence below, and the two conversation test modules pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/debate.py` (45 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed. The file has no NOTE comment.
- No line after the docstring changes; the prompt strings at lines 17–38 are code, not docstring. No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/debate.py`

### Steps

1. Replace lines 3–10 with one line.

   Old:

```python
"""debate — POSITIONAL asymmetry: two advocates argue opposite stipulated sides of one claim.

A thin config over the conversation engine (`../conversation.py`): same information, opposite
assigned sides. The dynamic — pressure-testing the claim from both sides — is a best-response to the
setup, not a prescribed output shape (the emergence-vs-faking lens from the recursive_strategy_-
refinment precursor). CI runs deterministic wiring; walkthrough hands each speaker an
OllamaResponder carrying its PRO/CON system prompt. The committed CI record is in `records/`.
"""
```

   New:

```python
"""Two speakers argue opposite sides of one claim over the conversation engine."""
```

   The file becomes 38 lines; line 5 is `from __future__ import annotations`.

### Content assertions

- `sed -n 3p src/substrate/examples/debate.py` prints `"""Two speakers argue opposite sides of one claim over the conversation engine."""`.
- `sed -n 5p src/substrate/examples/debate.py` prints `from __future__ import annotations`.
- `test "$(wc -l < src/substrate/examples/debate.py | tr -d ' ')" = 38` returns 0.
- `sh -c "! grep -nF '../conversation.py' src/substrate/examples/debate.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/debate.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/debate.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/debate.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation/test_conversation_demos.py tests/examples/conversation/test_score_command.py -q`

## observation contract

- No record changes by design (the record holds Producer `qualname`s, not source text). The record comparison runs at chunk close (checklist G).

## done criteria

The file opens, after the license header, with one plain sentence saying what it does, and every command above returns 0.

## notes

- 82 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

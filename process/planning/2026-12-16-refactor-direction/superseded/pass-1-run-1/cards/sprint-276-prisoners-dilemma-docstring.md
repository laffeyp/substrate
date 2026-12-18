# Sprint 276 — the prisoner's-dilemma example opens with one plain sentence

```yaml
---
id: 276
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/examples/prisoners_dilemma.py`.

## scope

Replace the module docstring of `src/substrate/examples/prisoners_dilemma.py` (lines 3–12, which name `../conversation.py`, a path that does not exist; the engine is `conversation/engine.py`) with one plain sentence saying what the file does. The property to check: the module docstring is one line, equal to the sentence below, and `tests/examples/conversation/test_conversation_demos.py` passes.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/prisoners_dilemma.py` (70 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed. The file has no NOTE comment.
- No line after the docstring changes. No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/prisoners_dilemma.py`

### Steps

1. Replace lines 3–12 with one line.

   Old:

```python
"""prisoners_dilemma — PAYOFF asymmetry: a one-shot game with a defect/cooperate decision.

A thin config over the conversation engine (`../conversation.py`). The deciding player (the
prisoner) structures ITS OWN output into a typed `Decision` event and emits it at its own mouth
(`outcome=`), so the record attributes the choice to the player, not to a downstream prose-parser
(F-OBS-2 provenance), and the bus validates it (F-BUS-6). `_pd_outcome` is the structuring step the
player runs on its own turn; it returns None when the player did not decide this turn (honest
absence — no fabrication). In CI the speaker's DeterministicResponder carries a menu of decision-
bearing phrases, so the choice is deterministic without a stand-in. Record in `records/`.
"""
```

   New:

```python
"""Two prisoners each decide to stay silent or talk, over the conversation engine."""
```

   The file becomes 61 lines; line 5 is `from __future__ import annotations`.

### Content assertions

- `sed -n 3p src/substrate/examples/prisoners_dilemma.py` prints `"""Two prisoners each decide to stay silent or talk, over the conversation engine."""`.
- `sed -n 5p src/substrate/examples/prisoners_dilemma.py` prints `from __future__ import annotations`.
- `test "$(wc -l < src/substrate/examples/prisoners_dilemma.py | tr -d ' ')" = 61` returns 0.
- `sh -c "! grep -nF '../conversation.py' src/substrate/examples/prisoners_dilemma.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/prisoners_dilemma.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/prisoners_dilemma.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/prisoners_dilemma.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation/test_conversation_demos.py -q`

## observation contract

- No record changes by design. The record comparison runs at chunk close (checklist G).

## done criteria

The file opens, after the license header, with one plain sentence saying what it does, and every command above returns 0.

## notes

- 85 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

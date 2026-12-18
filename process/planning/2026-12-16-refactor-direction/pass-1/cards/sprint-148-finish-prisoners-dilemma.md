# Sprint 148 — `prisoners_dilemma.py` opens with one plain sentence

---
id: 148
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the module docstring of `src/substrate/examples/prisoners_dilemma.py`, which cites `F-OBS-2` and `F-BUS-6` and names the missing file `../conversation.py`, with one plain sentence. The property to check: the structure test passes on the module.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/prisoners_dilemma.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the docstring changes; the example's committed run record does not.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/prisoners_dilemma.py`, lines 3–12. Old:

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

### Content assertions

- `sh -c "! grep -qE 'F-(OBS|BUS)-|conversation\.py' src/substrate/examples/prisoners_dilemma.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/prisoners_dilemma.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/prisoners_dilemma.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/prisoners_dilemma.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/prisoners_dilemma.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/prisoners_dilemma.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_conversation_demos.py` returns 0

## done criteria

The module opens with one plain sentence and the example runs as before.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.

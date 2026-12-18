# Sprint 146 — `debate.py` opens with one plain sentence

---
id: 146
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the module docstring of `src/substrate/examples/debate.py`, which names `../conversation.py`, a file that does not exist, with one plain sentence. The property to check: the docstring names no path.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/debate.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the docstring changes; the debate's committed run record does not.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/debate.py`, lines 3–10. Old:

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

### Content assertions

- `sh -c "! grep -q 'conversation\.py' src/substrate/examples/debate.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/debate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/debate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/debate.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/debate.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/debate.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_conversation_demos.py` returns 0

## done criteria

The module opens with one plain sentence and the debate runs as before.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.

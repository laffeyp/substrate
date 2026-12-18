# Sprint 145 — `conversation/score.py` opens with a true sentence

---
id: 145
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the module docstring of `src/substrate/examples/conversation/score.py`, which names `examples.conversation.score`, a module path that does not exist. The property to check: the docstring names no module path.

## prerequisites

- none

## context_files

- `sdd-kit-3/AGENTS.md`
- `src/substrate/examples/conversation/score.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the module docstring changes; the command's help text is the function's docstring and stays.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/score.py`, line 3. Old:

```python
"""Score a record's Grade events: `python -m examples.conversation.score ROOT`."""
```

New:

```python
"""Scores a record's Grade events under a proper scoring rule and prints each speaker's loss."""
```

### Content assertions

- `sh -c "! grep -q 'python -m examples' src/substrate/examples/conversation/score.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/score.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/score.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/conversation/score.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/score.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/conversation/score.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_score_command.py` returns 0

## done criteria

The module says what it does and names no path that does not exist.

## notes

The real path is `substrate.examples.conversation.score` (`tests/examples/conversation/test_score_command.py:56`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.

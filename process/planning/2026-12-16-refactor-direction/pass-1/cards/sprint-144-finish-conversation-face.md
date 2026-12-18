# Sprint 144 — `conversation/__init__.py` states its names

---
id: 144
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the docstring-only `src/substrate/examples/conversation/__init__.py` with one that imports the seven names of `engine.py` its users need and lists them in `__all__`. The property to check: every name in `__all__` imports from the package, and `substrate.examples.conversation.score` is not loaded by it.

## prerequisites

- 143 (finishes `engine.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Package faces (rule 5)"
- `src/substrate/examples/conversation/__init__.py`
- `src/substrate/examples/conversation/engine.py`
- `src/substrate/examples/conversation/score.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- The package does not import `score.py`, so `python -m substrate.examples.conversation.score` runs the module once, and `substrate.examples.conversation.score` stays the module.
- The four conversation examples load no adapter they did not load before: each already imports `engine.py`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/__init__.py`, lines 3–5. Old:

```python
"""The conversation engine (`engine`), its side Producers (`instruments`) and the calibration
score (`score`), used by the conversation examples (natural_conversation, debate,
prisoners_dilemma, intel_asymmetry)."""
```

New:

```python
"""Exports the turn-based conversation engine: its Topology, speakers, transcript and slots."""

from substrate.examples.conversation.engine import (
    CG_SLOT,
    REPAIR_SLOT,
    TRANSCRIPT,
    Turn,
    conversation_topology,
    instrument,
    speakers,
)

__all__ = [
    "CG_SLOT",
    "REPAIR_SLOT",
    "TRANSCRIPT",
    "Turn",
    "conversation_topology",
    "instrument",
    "speakers",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import sys, substrate.examples.conversation as p; [getattr(p, n) for n in p.__all__]; assert len(p.__all__) == 7; assert 'substrate.examples.conversation.score' not in sys.modules"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/conversation/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/conversation/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation` returns 0

## done criteria

The conversation package states the seven names its users need, and every conversation test passes.

## notes

- The four conversation examples import six of the names: `conversation_topology`, `speakers`, `instrument`, `CG_SLOT`, `REPAIR_SLOT` and `TRANSCRIPT`. `Turn` is in the type of `instrument`'s `input` argument. `Converged` and `TURN_MAX_TOKENS` are used only in `engine.py` and its tests, so the face leaves them out (the form, "Package faces"; rule 11).
- `score.py` is the command behind `python -m substrate.examples.conversation.score` (`test_score_command.py:56`). Importing it here would load `click` and `rich` into the four examples, and its function `score` would replace the module of the same name on the package.
- Importing `substrate.examples.conversation.score` or an `instruments` module will now also load `engine.py`, and with it `models.deterministic_responder` and `models.ollama.responder`. Before this card it did not. None of them is an example; the deck records the measurement.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.

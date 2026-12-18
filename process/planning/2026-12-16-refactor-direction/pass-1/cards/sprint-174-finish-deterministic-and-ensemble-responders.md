---
id: 174
status: pending
phase: 1
pass_kind: docs
---

# Sprint 174 — finish the deterministic and ensemble Responders

## scope

Finish `src/substrate/models/deterministic_responder.py` and `src/substrate/models/ensemble_responder.py`: each opens with one plain sentence that says what the module does. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/deterministic_responder.py`
- `src/substrate/models/ensemble_responder.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No code line changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/deterministic_responder.py`
- `src/substrate/models/ensemble_responder.py`

### Edits

**`src/substrate/models/deterministic_responder.py`**, lines 2–4. Old:

```
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""A Responder that answers each prompt with text derived from a seed; it calls no model."""

from __future__ import annotations
```

**`src/substrate/models/ensemble_responder.py`**, lines 3–7. Old:

```
"""EnsembleResponder: one Responder that routes each successive call to the next of several backing
Responders, round-robin from index 0, so call K goes to the backer at index K mod N.

The counter is a plain int with no lock. Concurrent calls on one EnsembleResponder race on it and
still route, with an uneven spread."""
```

New:

```
"""A Responder that sends each successive call to the next of several backing Responders."""
```

### Content assertions

- `grep -qxF '"""A Responder that answers each prompt with text derived from a seed; it calls no model."""' src/substrate/models/deterministic_responder.py`
- `grep -qxF '"""A Responder that sends each successive call to the next of several backing Responders."""' src/substrate/models/ensemble_responder.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/deterministic_responder.py src/substrate/models/ensemble_responder.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/deterministic_responder.py src/substrate/models/ensemble_responder.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/models/deterministic_responder.py src/substrate/models/ensemble_responder.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/deterministic_responder.py src/substrate/models/ensemble_responder.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "models/deterministic_responder.py or models/ensemble_responder.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_ensemble.py tests/agents/models/test_responder_protocol.py tests/agents/models/test_respond_seam.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

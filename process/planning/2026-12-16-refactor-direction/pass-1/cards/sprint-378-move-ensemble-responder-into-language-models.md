# Sprint 378 — move ensemble_responder into language_models

```yaml
---
id: 378
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4` as card 375 leaves it.

## scope

Move `src/substrate/models/ensemble_responder.py` to `src/substrate/language_models/ensemble_responder.py` unchanged; the old path becomes a module that re-exports `EnsembleResponder`. The property to check: `substrate.models.ensemble_responder.EnsembleResponder is substrate.language_models.ensemble_responder.EnsembleResponder`.

## prerequisites

- 375 (the moved module's `from .model_call import ...` needs `language_models/model_call.py`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/ensemble_responder.py` (35 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- The moved file's content does not change; its docstring (lines 3–7) already says what it does and cites nothing.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/language_models/ensemble_responder.py`

### Files modified

- `src/substrate/models/ensemble_responder.py` (moved, then recreated as a re-export)

### Steps

1. `git mv src/substrate/models/ensemble_responder.py src/substrate/language_models/ensemble_responder.py`. Do not edit the moved file.
2. Create `src/substrate/models/ensemble_responder.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models.ensemble_responder` at its old path."""

from ..language_models.ensemble_responder import EnsembleResponder

__all__ = ["EnsembleResponder"]
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/models/ensemble_responder.py`.

### Content assertions

- `grep -c '^class EnsembleResponder:$' src/substrate/language_models/ensemble_responder.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.ensemble_responder as o, substrate.language_models.ensemble_responder as n; assert o.EnsembleResponder is n.EnsembleResponder and o.__all__ == ['EnsembleResponder']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/ensemble_responder.py src/substrate/models/ensemble_responder.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/ensemble_responder.py src/substrate/models/ensemble_responder.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/ensemble_responder.py src/substrate/models/ensemble_responder.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_ensemble.py tests/agents/models/test_respond_seam.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`ensemble_responder.py` lives in `language_models/`, the old path re-exports the class, and every command above returns 0.

## notes

- Inventory instance M1, for this module. Its docstring is not a pass-1 instance (inventory, search B: `ok`).
- substrate-ui does not import this path; its only importers are `tests/agents/models/test_ensemble.py` and `test_respond_seam.py`, retargeted later, after which the old path is removed (deck rows; chunk 1, Settled 13).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

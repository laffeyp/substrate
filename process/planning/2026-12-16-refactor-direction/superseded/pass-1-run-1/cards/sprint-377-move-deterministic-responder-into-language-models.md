# Sprint 377 — move deterministic_responder into language_models

```yaml
---
id: 377
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4` as card 375 leaves it.

## scope

Move `src/substrate/models/deterministic_responder.py` to `src/substrate/language_models/deterministic_responder.py` and give it a one-sentence description; the old path becomes a module that re-exports `DeterministicResponder`. The property to check: `substrate.models.deterministic_responder.DeterministicResponder is substrate.language_models.deterministic_responder.DeterministicResponder`.

## prerequisites

- 375 (the moved module's `from .model_call import ...` needs `language_models/model_call.py`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/deterministic_responder.py` (35 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- The class body does not change, so every canned reply, and every run record built with it, is the same.
- Every importer of `substrate.models.deterministic_responder` (31 in substrate, 61 import lines in substrate-ui) keeps working.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/language_models/deterministic_responder.py`

### Files modified

- `src/substrate/models/deterministic_responder.py` (moved, then recreated as a re-export)

### Steps

1. `git mv src/substrate/models/deterministic_responder.py src/substrate/language_models/deterministic_responder.py`.
2. In `src/substrate/language_models/deterministic_responder.py`, replace line 3, which is blank, with two lines: the docstring below and a blank line. Every other line stays.

```python
"""A Responder that answers each prompt with text derived from a seed; it calls no model."""

```

3. Create `src/substrate/models/deterministic_responder.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models.deterministic_responder` at its old path."""

from ..language_models.deterministic_responder import DeterministicResponder

__all__ = ["DeterministicResponder"]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/deterministic_responder.py src/substrate/models/deterministic_responder.py`.

### Content assertions

- `grep -c '^class DeterministicResponder:$' src/substrate/language_models/deterministic_responder.py` prints `1`.
- `grep -c '^from \.model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt$' src/substrate/language_models/deterministic_responder.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.deterministic_responder as o, substrate.language_models.deterministic_responder as n; assert o.DeterministicResponder is n.DeterministicResponder and o.__all__ == ['DeterministicResponder']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/deterministic_responder.py src/substrate/models/deterministic_responder.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/deterministic_responder.py src/substrate/models/deterministic_responder.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/deterministic_responder.py src/substrate/models/deterministic_responder.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models tests/examples/test_topology_replay.py -q`

## observation contract

- No record changes by design: the `stub[...]` replies depend only on the seed and the prompt. The run records are compared at chunk close (checklist G), not in this card (direction 25).

## done criteria

`deterministic_responder.py` lives in `language_models/` with a one-sentence description, the old path re-exports the class, and every command above returns 0.

## notes

- Inventory instances D4 and M1, for this module.
- `usage.model` is `type(self).__name__`, the class name, not its module, so no record names the module path.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 385 — move the Ollama Responder into language_models

```yaml
---
id: 385
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4` as cards 375, 383 and 384 leave it.

## scope

Move `src/substrate/models/ollama/responder.py` to `src/substrate/language_models/ollama/responder.py` and give it a one-sentence description; its relative imports (`..model_call`, `. introspection`, `.connection`) then reach the modules at the new place. The old path becomes a module that re-exports `OllamaResponder`, `ToolStreamEvent` and `ollama_think_field`. The property to check: the three names are the same objects at both paths, and the moved module's `post_chat` is the one in `substrate.language_models.ollama.connection`.

## prerequisites

- 375, 383, 384

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/ollama/responder.py` (258 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- No line of the moved file changes except the docstring added at line 3.
- Every importer of `substrate.models.ollama.responder`, in substrate and in substrate-ui, keeps working.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/language_models/ollama/responder.py`

### Files modified

- `src/substrate/models/ollama/responder.py` (moved, then recreated as a re-export)

### Steps

1. `git mv src/substrate/models/ollama/responder.py src/substrate/language_models/ollama/responder.py`.
2. In `src/substrate/language_models/ollama/responder.py`, replace line 3, which is blank, with two lines: the docstring below and a blank line. Every other line stays.

```python
"""The Responder for a model served by Ollama, with tool calls, streaming and thinking."""

```

3. Create `src/substrate/models/ollama/responder.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models.ollama.responder` at its old path."""

from ...language_models.ollama.responder import (
    OllamaResponder,
    ToolStreamEvent,
    ollama_think_field,
)

__all__ = ["OllamaResponder", "ToolStreamEvent", "ollama_think_field"]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/ollama/responder.py src/substrate/models/ollama/responder.py`.

### Content assertions

- `grep -c '^class OllamaResponder:$' src/substrate/language_models/ollama/responder.py` prints `1`.
- `sh -c "! grep -q '^class ' src/substrate/models/ollama/responder.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.ollama.responder as o, substrate.language_models.ollama.responder as n, substrate.language_models.ollama.connection as c; assert all(getattr(o, k) is getattr(n, k) for k in o.__all__) and n.post_chat is c.post_chat and n.introspection.__name__ == 'substrate.language_models.ollama.introspection'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/ollama/responder.py src/substrate/models/ollama/responder.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/ollama/responder.py src/substrate/models/ollama/responder.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/ollama/responder.py src/substrate/models/ollama/responder.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`responder.py` lives in `language_models/ollama/` with a one-sentence description, the old path re-exports its three names, and every command above returns 0.

## notes

- Inventory instances D9 and M1, for this module.
- The three names are every name an importer takes from the old path in substrate and substrate-ui (inventory I-5).
- `tests/agents/models/test_ollama_connection.py` keeps importing `post_chat`, `show_model` and `stream_chat` from the old `connection.py` (a whole copy until its own retarget) and `OllamaResponder` from this re-export; its sleep patch sets `asyncio.sleep` on the `asyncio` module itself, so it reaches both copies.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 581 — the old models/ollama/connection.py becomes a re-export

```yaml
---
id: 581
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (old reduced). Models deck row +45. Written against substrate `fbddbee4` as card 372 leaves `src/substrate/models/ollama/connection.py` (132 lines), and after card 503 retargets the test that patched its `asyncio`.

## scope

Replace the whole content of `src/substrate/models/ollama/connection.py`, until now a full copy of `src/substrate/language_models/ollama/connection.py` (card 383; deck Settled M3), with a module that re-exports the connection's five public functions from the new place. substrate-ui imports `ollama_base_url` from this path (`substrate_boundary.py:14`, `topologies/session/model_drivers/ollama_probe.py:13`, `topologies/session/model_drivers/roster.py:11`), so it stays (Settled M6). The property to check: each of the five names at the old path is the same object as at the new path, and the old file defines no function or class.

## prerequisites

- 383 (the new `language_models/ollama/connection.py`)
- 384, 385, 391 (the old `ollama/introspection.py`, `ollama/responder.py` and `ollama/__init__.py` no longer import `.connection`)
- 503 (retargets `tests/agents/models/test_ollama_connection.py`: line 16, `from substrate.models.ollama.connection import post_chat, show_model, stream_chat`, and line 46, `monkeypatch.setattr("substrate.models.ollama.connection.asyncio.sleep", fake)`; a re-export has no `asyncio` attribute)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/ollama/connection.py` (132 lines, as card 372 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/language_models/ollama/connection.py` is not touched.
- Every import of `substrate.models.ollama.connection` in substrate-ui keeps working.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/ollama/connection.py`

### Steps

1. Check that nothing patches an attribute of the old module by its dotted path. Each returns 0; if either prints a line, stop and report it.
   - `sh -c "! git grep -nE '[.]models[.]ollama[.]connection[.]' -- src tests research scripts"`
   - `sh -c "! git -C ../substrate-ui grep -nE 'substrate[.]models[.]ollama[.]connection[.]'"`

   The pattern needs a `.` right before `models`, so `language_models.ollama.connection.` does not match it.
2. Replace the whole content of `src/substrate/models/ollama/connection.py` with exactly this:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models.ollama.connection` at its old path."""

from ...language_models.ollama.connection import (
    is_ollama_cloud_model,
    ollama_base_url,
    post_chat,
    show_model,
    stream_chat,
)

__all__ = [
    "is_ollama_cloud_model",
    "ollama_base_url",
    "post_chat",
    "show_model",
    "stream_chat",
]
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/models/ollama/connection.py`.

### Content assertions

- `sh -c "! grep -qE '^(class|def|async def) ' src/substrate/models/ollama/connection.py"` returns 0.
- `sh -c "! grep -qE 'DESIGN-|_ServerError|httpx' src/substrate/models/ollama/connection.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.ollama.connection as o, substrate.language_models.ollama.connection as n; assert len(o.__all__) == 5 and all(getattr(o, k) is getattr(n, k) for k in o.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/ollama/connection.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/ollama/connection.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/ollama/connection.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

The old connection module only re-exports the five functions from `substrate.language_models.ollama.connection`, and every command above returns 0.

## notes

- Inventory instance D7 (the old file had no description; the new place got one in card 383) and M1.
- The five names are every public name the module defined; I-5 found substrate and substrate-ui importing four of them, and the old `ollama/__init__.py` stated the fifth, `is_ollama_cloud_model`.
- The re-export follows chunk 1's form for an old place (deck chunk 1, Settled 6; card 003), as cards 375–387 do.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

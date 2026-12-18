# Sprint 387 — move the command-line Responder into language_models

```yaml
---
id: 387
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4` as cards 375 and 386 leave it.

## scope

Move `src/substrate/models/command_line/responder.py` to `src/substrate/language_models/command_line/responder.py` and give it a one-sentence description; its relative imports (`..model_call` at line 11, `.stream_parsers` inside four methods) then reach the modules at the new place. The old path becomes a module that re-exports `CommandLineResponder`. The property to check: `substrate.models.command_line.responder.CommandLineResponder is substrate.language_models.command_line.responder.CommandLineResponder`.

## prerequisites

- 375, 386

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/command_line/responder.py` (269 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- No line of the moved file changes except the docstring added at line 3.
- Every importer of `substrate.models.command_line.responder`, in substrate and in substrate-ui, keeps working.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/language_models/command_line/responder.py`

### Files modified

- `src/substrate/models/command_line/responder.py` (moved, then recreated as a re-export)

### Steps

1. `git mv src/substrate/models/command_line/responder.py src/substrate/language_models/command_line/responder.py`.
2. In `src/substrate/language_models/command_line/responder.py`, replace line 3, which is blank, with two lines: the docstring below and a blank line. Every other line stays.

```python
"""The Responder that runs a model's command-line program and reads the reply it prints."""

```

3. Create `src/substrate/models/command_line/responder.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models.command_line.responder` at its old path."""

from ...language_models.command_line.responder import CommandLineResponder

__all__ = ["CommandLineResponder"]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/command_line/responder.py src/substrate/models/command_line/responder.py`.

### Content assertions

- `grep -c '^class CommandLineResponder:$' src/substrate/language_models/command_line/responder.py` prints `1`.
- `grep -c '^from \.\.model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt$' src/substrate/language_models/command_line/responder.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.command_line.responder as o, substrate.language_models.command_line.responder as n; assert o.CommandLineResponder is n.CommandLineResponder and o.__all__ == ['CommandLineResponder']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/command_line/responder.py src/substrate/models/command_line/responder.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/command_line/responder.py src/substrate/models/command_line/responder.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/command_line/responder.py src/substrate/models/command_line/responder.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

`responder.py` lives in `language_models/command_line/` with a one-sentence description, the old path re-exports the class, and every command above returns 0.

## notes

- Inventory instances D10 and M1, for this module.
- `src/substrate/testing_support/harness_stream_replay.py:8` imports the class from the old path; it keeps working and is retargeted later (deck, "Cross-package").

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

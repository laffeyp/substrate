# Sprint 381 — move token_count into language_models

```yaml
---
id: 381
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4` as card 380 leaves it.

## scope

Move `src/substrate/models/token_count.py` to `src/substrate/language_models/token_count.py` and replace its 14-line docstring with one sentence; the moved module reads the tokenizer from `language_models/tokenizers/` (card 380) through its unchanged `Path(__file__).parent / "tokenizers"`. The old path becomes a module that re-exports `CLAUDE_FACTOR`, `TOKENIZER_NAME` and `count_tokens`. The property to check: `substrate.models.token_count.count_tokens is substrate.language_models.token_count.count_tokens`, and it counts `"hello world"` the same as before.

## prerequisites

- 380

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/token_count.py` (43 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- `CLAUDE_FACTOR` stays `1.50`, `TOKENIZER_NAME` stays `"claude-tokenizer"`, and line 28 (`_TOKENIZER_FILE`) is not edited.
- Every importer of `substrate.models.token_count`, in substrate and in substrate-ui, keeps working.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/language_models/token_count.py`

### Files modified

- `src/substrate/models/token_count.py` (moved, then recreated as a re-export)

### Steps

1. `git mv src/substrate/models/token_count.py src/substrate/language_models/token_count.py`.
2. In `src/substrate/language_models/token_count.py`, replace lines 3–16 (the docstring that begins `"""A prompt's tokens, counted (session vocabulary § AG, K352).` and ends with a line holding only `"""`) with this one line:

```python
"""Counts the tokens of a text with the published Claude tokenizer stored beside this module."""
```

   Every other line stays. The file is then 30 lines.
3. Create `src/substrate/models/token_count.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.language_models.token_count` at its old path."""

from ..language_models.token_count import CLAUDE_FACTOR, TOKENIZER_NAME, count_tokens

__all__ = ["CLAUDE_FACTOR", "TOKENIZER_NAME", "count_tokens"]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/language_models/token_count.py src/substrate/models/token_count.py`.

### Content assertions

- `sh -c "! grep -qE '§|K352|RESEARCH-' src/substrate/language_models/token_count.py"` returns 0.
- `grep -c '^_TOKENIZER_FILE: Final\[Path\] = Path(__file__).parent / "tokenizers" / "claude-tokenizer.json"$' src/substrate/language_models/token_count.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models.token_count as o, substrate.language_models.token_count as n; assert o.count_tokens is n.count_tokens and o.CLAUDE_FACTOR == 1.50 and o.TOKENIZER_NAME == 'claude-tokenizer'; assert n._TOKENIZER_FILE.is_file() and 'language_models' in n._TOKENIZER_FILE.parts; assert n.count_tokens('hello world') > 0"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/language_models/token_count.py src/substrate/models/token_count.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/language_models/token_count.py src/substrate/models/token_count.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/language_models/token_count.py src/substrate/models/token_count.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/test_token_count.py tests/test_installed_public_examples.py -q`

## observation contract

- No record changes by design: the tokenizer file is the same bytes. The run records are compared at chunk close (checklist G), not in this card (direction 25).

## done criteria

`token_count.py` lives in `language_models/` with a one-sentence description, reads the tokenizer beside it, the old path re-exports its three names, and every command above returns 0.

## notes

- Inventory instances D2 (the docstring cites `§ AG` and `K352`) and M1, for this module.
- The old docstring's measurement (the factor of 1.43 to 1.50 against Claude's counts) and the research path are history, which deck chunk 1, Settled 9 sends out of the description; `RESEARCH-2026-11-14-token-counting.md` in substrate-ui still holds it.
- `src/substrate/models/tokenizers/` is no longer read after this card; 382 removes it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

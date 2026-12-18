# Sprint 382 — remove the old tokenizer files

```yaml
---
id: 382
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `fbddbee4` as card 381 leaves it.

## scope

Remove `src/substrate/models/tokenizers/claude-tokenizer.json` and `src/substrate/models/tokenizers/LICENSE`, which nothing reads after card 381; their copies live in `src/substrate/language_models/tokenizers/` (card 380). The property to check: the folder `src/substrate/models/tokenizers` no longer exists, and `count_tokens` still counts.

## prerequisites

- 380, 381

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card.

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- none

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/language_models/tokenizers/` is not touched.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/tokenizers/claude-tokenizer.json` (removed)
- `src/substrate/models/tokenizers/LICENSE` (removed)

### Steps

1. `sh -c "! git grep -n 'models/tokenizers' -- src tests research scripts pyproject.toml"` returns 0; if it prints a line, stop and report it.
2. `git rm src/substrate/models/tokenizers/claude-tokenizer.json src/substrate/models/tokenizers/LICENSE`.

### Content assertions

- `test ! -e src/substrate/models/tokenizers` returns 0.
- `test -s src/substrate/language_models/tokenizers/LICENSE && test -s src/substrate/language_models/tokenizers/claude-tokenizer.json` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/test_token_count.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

The old tokenizer folder is gone, the token count test passes, and every command above returns 0.

## notes

- Inventory instance M1, for the data folder; chunk 1, Settled 13 (an old place no importer needs is removed inside pass 1).
- No ruff or mypy command: the card changes no Python file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

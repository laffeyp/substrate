# Sprint 380 — the tokenizer files at their new place in language_models

```yaml
---
id: 380
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: the data files are put beside where `token_count.py` goes in 381; card 382 removes the old copies). Written against substrate `fbddbee4` as card 369 leaves it.

## scope

Copy `src/substrate/models/tokenizers/claude-tokenizer.json` and `src/substrate/models/tokenizers/LICENSE` into a new folder `src/substrate/language_models/tokenizers/`, byte for byte. The property to check: `cmp` finds each copy identical to its source.

## prerequisites

- 369 (the folder `src/substrate/language_models/`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card. The two files are copied, not edited:

- `src/substrate/models/tokenizers/LICENSE` (11 lines: the source note and the MIT licence)
- `src/substrate/models/tokenizers/claude-tokenizer.json` (1,774,213 bytes; a Hugging Face `tokenizers` file)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above, read only

### Invariants

- `process/signals/current.json` is not modified.
- No existing file changes.
- The folder `language_models/tokenizers/` gets no `__init__.py`: it holds data, not modules, as `models/tokenizers/` does today.

## artifact contract

### Files created

- `src/substrate/language_models/tokenizers/claude-tokenizer.json`
- `src/substrate/language_models/tokenizers/LICENSE`

### Files modified

- none

### Steps

1. `test ! -e src/substrate/language_models/tokenizers` returns 0.
2. `mkdir src/substrate/language_models/tokenizers`.
3. `cp src/substrate/models/tokenizers/claude-tokenizer.json src/substrate/models/tokenizers/LICENSE src/substrate/language_models/tokenizers/`.
4. `git add src/substrate/language_models/tokenizers/claude-tokenizer.json src/substrate/language_models/tokenizers/LICENSE`.

### Content assertions

- `cmp src/substrate/models/tokenizers/claude-tokenizer.json src/substrate/language_models/tokenizers/claude-tokenizer.json` returns 0.
- `cmp src/substrate/models/tokenizers/LICENSE src/substrate/language_models/tokenizers/LICENSE` returns 0.
- `test ! -e src/substrate/language_models/tokenizers/__init__.py` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 python -c "from tokenizers import Tokenizer; t = Tokenizer.from_file('src/substrate/language_models/tokenizers/claude-tokenizer.json'); assert len(t.encode('hello world', add_special_tokens=False).ids) > 0"`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

The two tokenizer files exist, identical, under `language_models/tokenizers/`, and the command above returns 0.

## notes

- Inventory instance M1, for the data folder; deck Settled M3 (copy, then remove).
- `pyproject.toml` packs `src/substrate` whole into the wheel and the sdist (`[tool.hatch.build.targets.wheel] packages = ["src/substrate"]`), so the new folder ships with no packaging change.
- No ruff or mypy command: the card changes no Python file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

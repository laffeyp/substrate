---
id: 358
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 358 — the old Game of Life goes

## scope

`src/substrate/examples/game_of_life.py` and its two records, one of them in the folder `game_of_life_glider/`, are removed. `examples/game_of_life/` is the example, with both its records.

## prerequisites

- 284, 285, 286, 287, 288 (the new example, its records and its tests)
- 344, 347 (the last files that named the old module or its second record)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/game_of_life.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `examples/game_of_life/` does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/game_of_life.py`, removed
- `src/substrate/examples/game_of_life/` and `src/substrate/examples/game_of_life_glider/`, one record each, removed

### Edits

`git rm -r src/substrate/examples/game_of_life.py src/substrate/examples/game_of_life src/substrate/examples/game_of_life_glider`.

### Content assertions

- Run before the removal: `sh -c '! git grep -nE "substrate[.]examples[.]game_of_life|substrate/examples/game_of_life|game_of_life_topology|game_of_life_glider" -- ":!process" ":!docs/specs" ":!CHANGELOG.md" ":!src/substrate/examples/game_of_life.py" ":!src/substrate/examples/game_of_life" ":!src/substrate/examples/game_of_life_glider"'`
- `sh -c 'test -z "$(git ls-files src/substrate/examples | grep game_of_life)"'`

### Command exit codes

- `git rm -r src/substrate/examples/game_of_life.py src/substrate/examples/game_of_life src/substrate/examples/game_of_life_glider` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.

## done criteria

The old module and its records are gone, and nothing named them.

## notes

If the first assertion fails, stop and report the file it names (E4).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its records, one concept.

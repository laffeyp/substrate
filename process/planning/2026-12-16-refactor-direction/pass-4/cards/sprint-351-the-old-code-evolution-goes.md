---
id: 351
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 351 — the old code evolution goes

## scope

`src/substrate/examples/code_evolution.py` is removed. `examples/code_evolution/` is the example. The old one had no record.

## prerequisites

- 191, 192, 193, 194, 195, 196 (the new example, its record and its tests, and the old task)
- 332 (the last file that imported the old module)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/code_evolution.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `examples/code_evolution/` does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/code_evolution.py`, removed

### Edits

`git rm src/substrate/examples/code_evolution.py`.

### Content assertions

- Run before the removal: `sh -c '! git grep -nE "substrate[.]examples[.]code_evolution|substrate/examples/code_evolution|code_evolution_topology" -- ":!process" ":!docs/specs" ":!CHANGELOG.md" ":!src/substrate/examples/code_evolution.py"'`
- `sh -c 'test -z "$(git ls-files src/substrate/examples | grep code_evolution)"'`

### Command exit codes

- `git rm src/substrate/examples/code_evolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.

## done criteria

The old module is gone, and nothing named it.

## notes

If the first assertion fails, stop and report the file it names (E4).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

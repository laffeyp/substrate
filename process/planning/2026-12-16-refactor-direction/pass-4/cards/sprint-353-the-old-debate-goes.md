---
id: 353
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 353 — the old debate goes

## scope

`src/substrate/examples/debate.py` and its record are removed. `examples/debate/` is the example.

## prerequisites

- 118, 119, 120, 121, 122 (the new example, its record and its tests; 118 compares its prompts with the old module)
- 331, 347 (the last files that imported the old module)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/debate.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `examples/debate/` does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/debate.py`, removed
- `src/substrate/examples/debate/records/ci_mode.record/`, removed

### Edits

`git rm -r src/substrate/examples/debate.py src/substrate/examples/debate`.

### Content assertions

- Run before the removal: `sh -c '! git grep -nE "substrate[.]examples[.]debate|substrate/examples/debate|debate_topology" -- ":!process" ":!docs/specs" ":!CHANGELOG.md" ":!src/substrate/examples/debate.py" ":!src/substrate/examples/debate"'`
- `sh -c 'test -z "$(git ls-files src/substrate/examples | grep debate)"'`

### Command exit codes

- `git rm -r src/substrate/examples/debate.py src/substrate/examples/debate` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.

## done criteria

The old module and its record are gone, and nothing named them.

## notes

If the first assertion fails, stop and report the file it names (E4).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its record, one concept.

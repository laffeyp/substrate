---
id: 350
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 350 — the old recursive decomposition goes

## scope

`src/substrate/examples/recursive_decomposition.py` and its record are removed. `examples/recursive_decomposition/` is the example.

## prerequisites

- 180, 181, 182, 183, 184 (the new example, its record and its tests)
- 330, 331, 347 (the last files that imported the old module)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/recursive_decomposition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `examples/recursive_decomposition/` does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/recursive_decomposition.py`, removed
- `src/substrate/examples/recursive_decomposition/records/ci_mode.record/`, removed

### Edits

`git rm -r src/substrate/examples/recursive_decomposition.py src/substrate/examples/recursive_decomposition`.

### Content assertions

- Run before the removal: `sh -c '! git grep -nE "substrate[.]examples[.]recursive_decomposition|substrate/examples/recursive_decomposition|recursive_decomposition_topology" -- ":!process" ":!docs/specs" ":!CHANGELOG.md" ":!src/substrate/examples/recursive_decomposition.py" ":!src/substrate/examples/recursive_decomposition"'`
- `sh -c 'test -z "$(git ls-files src/substrate/examples | grep recursive_decomposition)"'`

### Command exit codes

- `git rm -r src/substrate/examples/recursive_decomposition.py src/substrate/examples/recursive_decomposition` returns 0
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

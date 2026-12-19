---
id: 348
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 348 — the old adversarial pair goes

## scope

`src/substrate/examples/adversarial_pair.py` and its record are removed. `examples/adversarial_pair/` is the example.

## prerequisites

- 166, 167, 168, 169 (the new example, its record and its tests)
- 331, 347 (the last files that imported the old module)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/adversarial_pair.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `examples/adversarial_pair/` does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/adversarial_pair.py`, removed
- `src/substrate/examples/adversarial_pair/records/ci_mode.record/`, removed

### Edits

`git rm -r src/substrate/examples/adversarial_pair.py src/substrate/examples/adversarial_pair`.

### Content assertions

- Run before the removal: `sh -c '! git grep -nE "substrate[.]examples[.]adversarial_pair|substrate/examples/adversarial_pair|adversarial_pair_topology" -- ":!process" ":!docs/specs" ":!CHANGELOG.md" ":!src/substrate/examples/adversarial_pair.py" ":!src/substrate/examples/adversarial_pair"'`
- `sh -c 'test -z "$(git ls-files src/substrate/examples | grep adversarial_pair)"'`

### Command exit codes

- `git rm -r src/substrate/examples/adversarial_pair.py src/substrate/examples/adversarial_pair` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.

## done criteria

The old module and its record are gone, and nothing named them.

## notes

If the first assertion fails, stop and report the file it names (E4). The record is one folder that a script wrote, and is counted as one thing.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its record, one concept.

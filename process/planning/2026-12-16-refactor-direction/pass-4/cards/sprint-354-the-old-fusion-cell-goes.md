---
id: 354
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 354 — the old pair of analysts goes

## scope

`src/substrate/examples/intel_asymmetry.py` and its record are removed. `examples/intel_asymmetry/` is the example.

## prerequisites

- 132, 133, 134, 135, 136 (the new example, its record and its tests; 132 compares its prompts with the old module)
- 331, 347 (the last files that imported the old module)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/intel_asymmetry.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `examples/intel_asymmetry/` does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/intel_asymmetry.py`, removed
- `src/substrate/examples/intel_asymmetry/records/ci_mode.record/`, removed

### Edits

`git rm -r src/substrate/examples/intel_asymmetry.py src/substrate/examples/intel_asymmetry`.

### Content assertions

- Run before the removal: `sh -c '! git grep -nE "substrate[.]examples[.]intel_asymmetry|substrate/examples/intel_asymmetry|intel_asymmetry_topology" -- ":!process" ":!docs/specs" ":!CHANGELOG.md" ":!src/substrate/examples/intel_asymmetry.py" ":!src/substrate/examples/intel_asymmetry"'`
- `sh -c 'test -z "$(git ls-files src/substrate/examples | grep intel_asymmetry)"'`

### Command exit codes

- `git rm -r src/substrate/examples/intel_asymmetry.py src/substrate/examples/intel_asymmetry` returns 0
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

---
id: 349
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 349 — the old pair coding goes

## scope

`src/substrate/examples/pair_coding.py` and its record are removed. `examples/pair_coding/` is the example.

## prerequisites

- 173, 174, 175, 176 (the new example, its record and its tests)
- 330, 331, 347 (the last files that imported the old module)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/pair_coding.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `examples/pair_coding/` does not change.
- `launch/pair_coding.py` of substrate-ui is another module, and does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/pair_coding.py`, removed
- `src/substrate/examples/pair_coding/records/ci_mode.record/`, removed

### Edits

`git rm -r src/substrate/examples/pair_coding.py src/substrate/examples/pair_coding`.

### Content assertions

- Run before the removal: `sh -c '! git grep -nE "substrate[.]examples[.]pair_coding|substrate/examples/pair_coding|pair_coding_topology" -- ":!process" ":!docs/specs" ":!CHANGELOG.md" ":!src/substrate/examples/pair_coding.py" ":!src/substrate/examples/pair_coding"'`
- `sh -c 'test -z "$(git ls-files src/substrate/examples | grep pair_coding)"'`

### Command exit codes

- `git rm -r src/substrate/examples/pair_coding.py src/substrate/examples/pair_coding` returns 0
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

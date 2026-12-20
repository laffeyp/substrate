---
id: 347
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 347 — the old CI configurations go

## scope

`src/substrate/examples/ci_configurations.py` is removed. Each example has its own `ci_configuration.py`.

## prerequisites

- 325, 327, 328, 330, 332 (the tests that imported it)
- 333 (the record script)
- 334, 335, 337, 338, 339 (the documents that named it)
- 346 (the old guide and the old face, which named it)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/ci_configurations.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No file outside `process/` names the module.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/ci_configurations.py`, removed

### Edits

`git rm src/substrate/examples/ci_configurations.py`.

### Content assertions

- Run before the removal: `sh -c '! git grep -nE "ci_configurations|CI_CONFIGURATIONS" -- ":!process" ":!docs/specs" ":!CHANGELOG.md" ":!src/substrate/examples/ci_configurations.py"'`
- `sh -c '! test -e src/substrate/examples/ci_configurations.py'`

### Command exit codes

- `git rm src/substrate/examples/ci_configurations.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.

## done criteria

The module is gone, and nothing named it.

## notes

This card comes first among the removals because the module imports eight of the old examples. If the first assertion fails, stop and report the file it names (E4).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

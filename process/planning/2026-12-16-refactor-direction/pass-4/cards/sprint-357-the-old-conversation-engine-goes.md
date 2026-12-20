---
id: 357
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 357 — the old conversation engine goes

## scope

The package `src/substrate/examples/conversation/` is removed: the engine, the score command and the instruments. `examples/conversation/` is the engine. The line of the form's tree that names its `exceptions.py` goes with it.

## prerequisites

- 109, 110, 111, 112, 113, 114, 115 (the new engine, its score and its tests)
- 323, 324 (change the form before this card, and the test that reads it)
- 332, 344 (the last files that named the old package)
- 353, 354, 355, 356 (the four old examples that import it)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/conversation/`, its nine modules
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree"
- `tests/test_structure.py`, as card 324 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `examples/conversation/` does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/`, the package of nine modules, removed
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

`git rm -r src/substrate/examples/conversation`.

**`FORM-substrate.md`**, in "The target tree". Old:

```
  examples/
    conversation/instruments/exceptions.py
  installation/
```

New:

```
  examples/
  installation/
```

### Content assertions

- Run before the removal: `sh -c '! git grep -nE "substrate[.]examples[.]conversation|substrate/examples/conversation|conversation_topology" -- ":!process" ":!docs/specs" ":!CHANGELOG.md" ":!.substrate" ":!src/substrate/examples/conversation"'`
- `sh -c 'test -z "$(git ls-files src/substrate/examples/conversation)"'`

### Command exit codes

- `git rm -r src/substrate/examples/conversation` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.

## done criteria

The old package is gone, nothing named it, and the form's tree does not ask for its module.

## notes

Checklist F4: the card that removes a module the tree names changes the line in the same commit. The structure test asks for every file of the tree, so the removal without the line would be refused by the hook.

The first assertion leaves out `.substrate/`, whose notes are a dated record. One of them, `memory/project-assay-roadmap.md`, names the old test `test_conversation_topology`.

If the first assertion fails, stop and report the file it names (E4).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One package and one line of the tree, one concept.

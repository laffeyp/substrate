---
id: 356
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 356 — the old natural conversation goes

## scope

`src/substrate/examples/natural_conversation.py` and its two records, one of them in the folder `natural_conversation_bare/`, are removed. `examples/natural_conversation/` is the example, with both its records.

## prerequisites

- 139, 140, 141, 142, 143, 144 (the new example, its records and its tests; 139 compares its prompts with the old module)
- 331, 339, 344, 347 (the last files that named the old module or its second record)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/natural_conversation.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `examples/natural_conversation/` does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/natural_conversation.py`, removed
- `src/substrate/examples/natural_conversation/` and `src/substrate/examples/natural_conversation_bare/`, one record each, removed

### Edits

`git rm -r src/substrate/examples/natural_conversation.py src/substrate/examples/natural_conversation src/substrate/examples/natural_conversation_bare`.

### Content assertions

- Run before the removal: `sh -c '! git grep -nE "substrate[.]examples[.]natural_conversation|substrate/examples/natural_conversation|natural_conversation_topology|natural_conversation_bare" -- ":!process" ":!docs/specs" ":!CHANGELOG.md" ":!src/substrate/examples/natural_conversation.py" ":!src/substrate/examples/natural_conversation" ":!src/substrate/examples/natural_conversation_bare"'`
- `sh -c 'test -z "$(git ls-files src/substrate/examples | grep natural_conversation)"'`

### Command exit codes

- `git rm -r src/substrate/examples/natural_conversation.py src/substrate/examples/natural_conversation src/substrate/examples/natural_conversation_bare` returns 0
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

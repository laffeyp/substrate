---
id: 204
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 204 — the name map of the old tool loop's record goes

## scope

`tests/golden/name_map_tool_loop_387.json` is removed. The test that read it went in card 203.

## prerequisites

- 203 (removes the one test that reads it)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/golden/name_map_tool_loop_387.json`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The other two files of `tests/golden/` stay.

## artifact contract

### Files created

- none

### Files modified

- `tests/golden/name_map_tool_loop_387.json`, removed

### Edits

**`tests/golden/name_map_tool_loop_387.json`**: `git rm tests/golden/name_map_tool_loop_387.json`.

### Content assertions

- `sh -c 'test ! -e tests/golden/name_map_tool_loop_387.json'`
- `sh -c '! git grep -n "name_map_tool_loop_387" -- "*.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/tool_loop/test_tool_loop_declared.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: data nobody reads is deleted.

## done criteria

The file is gone and no code names it.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

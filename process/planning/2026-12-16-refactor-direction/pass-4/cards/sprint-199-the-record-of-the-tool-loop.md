---
id: 199
status: pending
phase: 4
pass_kind: observation
---

# Sprint 199 — the calculator's tool loop has its record

## scope

`examples/tool_loop/records/ci_mode.record` is written by the record script and committed. A fresh run matches it event for event.

## prerequisites

- 198 (creates `ci_mode`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "Writing a record, and proving it, in a card"
- `scripts/gen_topology_records.py`, as card 014 leaves it

## signal contract

### Emits

- `ToolCall` and `ToolResult`, twice each; `FinalAnswer`, once; the lifecycle events of one run

### Consumes

- the files under `context_files`

### Invariants

- The record of the old example is not touched.

## artifact contract

### Files created

- `examples/tool_loop/records/ci_mode.record/`, the two files the run writes

### Files modified

- none

### Edits

None by hand. In this order, from the root of the repository:

1. `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.tool_loop`
2. `git add examples/tool_loop`
3. the commands below

### Content assertions

- `test -s examples/tool_loop/records/ci_mode.record/manifest.json`
- `sh -c 'test "$(grep -c "\"kind\":\"ToolResult\"" examples/tool_loop/records/ci_mode.record/events-000001.open.jsonl)" -eq 2'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.tool_loop'` returns 0
- `uv run --locked --extra dev --python 3.12 substrate replay examples/tool_loop/records/ci_mode.record --level 2` returns 0

## observation contract

### Expected runtime signals

- `add` gives 5, `mul` gives 20, and the `FinalAnswer` is "20" after two steps.

## rules

- 12: the record scripts write the record and compare it.

## done criteria

The committed record is what the CI configuration writes, and it replays.

## notes

The record scripts did not know the old record of this example; a test compared it. They know the new one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the library's events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One record of two files, one concept.

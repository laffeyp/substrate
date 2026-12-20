---
id: 173
status: pending
phase: 4
pass_kind: observation
---

# Sprint 173 — pair coding has its record

## scope

`examples/pair_coding/records/ci_mode.record` is written by the record script and committed. A fresh run matches it event for event.

## prerequisites

- 172 (creates `ci_mode`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "Writing a record, and proving it, in a card"
- `scripts/gen_topology_records.py`, as card 014 leaves it

## signal contract

### Emits

- `CodeChunk`, three times; `Suggestion`, three times; `ModelUsage`, six times; the lifecycle events of one run

### Consumes

- the files under `context_files`

### Invariants

- The record of the old example is not touched.

## artifact contract

### Files created

- `examples/pair_coding/records/ci_mode.record/`, the two files the run writes

### Files modified

- none

### Edits

None by hand. In this order, from the root of the repository:

1. `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.pair_coding`
2. `git add examples/pair_coding`
3. the commands below

### Content assertions

- `test -s examples/pair_coding/records/ci_mode.record/manifest.json`
- `sh -c 'test "$(grep -c "\"kind\":\"CodeChunk\"" examples/pair_coding/records/ci_mode.record/events-000001.open.jsonl)" -eq 3'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.pair_coding'` returns 0
- `uv run --locked --extra dev --python 3.12 substrate replay examples/pair_coding/records/ci_mode.record --level 2` returns 0

## observation contract

### Expected runtime signals

- Chunks 0, 1 and 2, a `Suggestion` after each, two firings of `next-chunk`, and `substrate.RunFinalised` last.

## rules

- 12: the record scripts write the record and compare it.

## done criteria

The committed record is what the CI configuration writes, and it replays.

## notes

The frames differ from the old record by design (C9): a chunk is what the driver's stand-in answers, `ChunkBoundary` is gone, the usage of each model call is recorded, the inputs are Structs, and the Producers, the View and the Slot have the names of card 170.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One record of two files, one concept.

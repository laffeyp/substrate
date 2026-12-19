---
id: 191
status: pending
phase: 4
pass_kind: observation
---

# Sprint 191 — code evolution has its record

## scope

`examples/code_evolution/records/ci_mode.record` is written by the record script and committed. It is the example's first. A fresh run matches it event for event.

## prerequisites

- 190 (creates `ci_mode`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "Writing a record, and proving it, in a card"
- `scripts/gen_topology_records.py`, as card 014 leaves it

## signal contract

### Emits

- `Spawn`, `ModelUsage`, `Genome` and `Fitness`, twice each; `Evolved`, once; the lifecycle events of one run

### Consumes

- the files under `context_files`

### Invariants

- No other record changes.

## artifact contract

### Files created

- `examples/code_evolution/records/ci_mode.record/`, the files the run writes

### Files modified

- none

### Edits

None by hand. In this order, from the root of the repository:

1. `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.code_evolution`
2. `git add examples/code_evolution`
3. the commands below

### Content assertions

- `test -s examples/code_evolution/records/ci_mode.record/manifest.json`
- `sh -c 'test "$(grep -c "\"kind\":\"Genome\"" examples/code_evolution/records/ci_mode.record/events-000001.open.jsonl)" -eq 2'`
- `sh -c 'test "$(grep -c "\"kind\":\"Evolved\"" examples/code_evolution/records/ci_mode.record/events-000001.open.jsonl)" -eq 1'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.code_evolution'` returns 0
- `uv run --locked --extra dev --python 3.12 substrate replay examples/code_evolution/records/ci_mode.record --level 2` returns 0

## observation contract

### Expected runtime signals

- Two generations of one program each, both at the same cost, and `Evolved` with `gen` 1.

## rules

- 12: the record scripts write the record and compare it.

## done criteria

The committed record is what the CI configuration writes, and it replays.

## notes

The old example had no committed record, because its candidates ran at the same time and their order varied. The gate's output, which holds times and places, is not recorded: only the cost is.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One record, one concept.

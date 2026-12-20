---
id: 166
status: pending
phase: 4
pass_kind: observation
---

# Sprint 166 — the adversarial pair has its record

## scope

`examples/adversarial_pair/records/ci_mode.record` is written by the record script and committed. A fresh run matches it event for event.

## prerequisites

- 165 (creates `ci_mode`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "Writing a record, and proving it, in a card"
- `scripts/gen_topology_records.py`, as card 014 leaves it

## signal contract

### Emits

- `Artifact`, four times; `Challenge`, four times; `ModelUsage`, eight times; the lifecycle events of one run

### Consumes

- the files under `context_files`

### Invariants

- The record of the old example is not touched.

## artifact contract

### Files created

- `examples/adversarial_pair/records/ci_mode.record/`, the two files the run writes

### Files modified

- none

### Edits

None by hand. In this order, from the root of the repository:

1. `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.adversarial_pair`
2. `git add examples/adversarial_pair`
3. the commands below

### Content assertions

- `test -s examples/adversarial_pair/records/ci_mode.record/manifest.json`
- `sh -c 'test "$(grep -c "\"kind\":\"Artifact\"" examples/adversarial_pair/records/ci_mode.record/events-000001.open.jsonl)" -eq 4'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.adversarial_pair'` returns 0
- `uv run --locked --extra dev --python 3.12 substrate replay examples/adversarial_pair/records/ci_mode.record --level 2` returns 0

## observation contract

### Expected runtime signals

- Versions 0 to 3 of the `Artifact`, a `Challenge` for each, three firings of `refine`, and `substrate.RunFinalised` last.

## rules

- 12: the record scripts write the record and compare it.

## done criteria

The committed record is what the CI configuration writes, and it replays.

## notes

The frames differ from the old record by design (C9): the inputs are Structs, `Challenge` has no `severity`, the usage of each model call is recorded, the View is `kind-latest-artifact`, and the qualified names of the bodies changed. The prompts did not change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One record of two files, one concept.

---
id: 262
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 262 — the old walkthrough records and their script go

## scope

`docs/walkthroughs/records/` and `scripts/gen_walkthrough_records.py` are removed. The records of the three examples take the place of the old ones, and the record scripts write them.

## prerequisites

- 224, 230, 237 (write the new records)
- 260 (takes the old records out of `docs/walkthroughs/README.md`)
- 336 (takes the old records and the script out of `CONTRIBUTING.md`)
- 341 (takes the old records out of `demo.sh` and `docs/demo.md`)
- 342 (takes the old records out of `docs/design/substrate-as-a-tool.md`)
- 343 (takes the old records out of `docs/tool-loop/tool-loop-futures.md`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `scripts/gen_walkthrough_records.py`
- `docs/walkthroughs/records/README.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No file outside `process/` names what is removed.

## artifact contract

### Files created

- none

### Files modified

- `docs/walkthroughs/records/`, the folder with its README and the four records `r1`, `r2`, `r3` and `r3-inner`, removed with `git rm`
- `scripts/gen_walkthrough_records.py`, removed with `git rm`

### Edits

None but the two removals. The first two assertions below run before them.

### Content assertions

- `sh -c '! git grep -nE "walkthroughs/records|gen_walkthrough_records" -- ":!process" ":!docs/walkthroughs/records" ":!scripts/gen_walkthrough_records.py"'`
- `sh -c 'for e in ensemble pipeline code_synthesis; do test -f "examples/$e/records/ci_mode.record/manifest.json" || exit 1; done'`
- `sh -c '! test -e docs/walkthroughs/records && ! test -e scripts/gen_walkthrough_records.py'`

### Command exit codes

- `git rm -r docs/walkthroughs/records scripts/gen_walkthrough_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check scripts` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.
- 12: one script writes the records of every example.

## done criteria

Both are gone, and nothing outside `process/` names them.

## notes

This is the only card of the group that waits for another group built later, so it is built after 343. If the first assertion fails, a file still names the old records: stop and report it (E4).

The old records `r1` to `r3-inner` were written under the vocabulary 0.2 and name Producers and Triggers that the code no longer has.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One folder and one script, one concept.

---
id: 050
status: pending
phase: 6
pass_kind: docs
---

# Sprint 050 — budget and robustness topologies need no pass-6 edit

## scope

`tests/runtime/test_budget.py` and `tests/runtime/robustness_topologies.py` already use only non-deprecated imports. This card records the inventory and runs the group grep so G0 can show they were read and need no code change in pass 6.

## prerequisites

- none

## context_files

- `tests/runtime/test_budget.py`
- `tests/runtime/robustness_topologies.py`
- `pass-6/DECK-tests-runtime.md` inventory

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Neither file is modified.

## artifact contract

### Files created

- none

### Files modified

- none

### Content assertions

- `sh -c '! git grep -nE "substrate\\.runtime\\.|topology\\.definition|producer\\.definition|view\\.definition|external_event|append_at_rest|resume_event=|inject_event" -- tests/runtime/test_budget.py tests/runtime/robustness_topologies.py'` exits 0 (no matches). `git grep` exits 1 when it finds nothing; `!` flips that to 0.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_budget.py tests/runtime/robustness_topologies.py` returns 0
- The grep under **Content assertions** exits 0

## observation contract

None.

## rules

- 12: confirms no deprecated name before the builder skips edits.

## done criteria

Deck and G0 show both files carded with no pass-6 diff.

## notes

`robustness_topologies.py` is only imported by runtime tests; it required no deprecated path at commit `28293b02`.

## self-review checklist

- [x] No file edits; grep-only card per direction 25.
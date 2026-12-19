---
id: 337
status: pending
phase: 4
pass_kind: docs
---

# Sprint 337 — round 6 of the runbook is in the archive

## scope

`RUNBOOK-2026-12-18-substrate-r6.md` moves to `process/archive/`, unchanged. Round 7 is the one runbook at the top of the repository.

## prerequisites

- 334, 335, 336 (create round 7 and move the links to it)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/WORKING_AGREEMENT.md`, "Documents"

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- The text of round 6 does not change.

## artifact contract

### Files created

- none

### Files modified

- `RUNBOOK-2026-12-18-substrate-r6.md`, moved to `process/archive/`

### Edits

`git mv RUNBOOK-2026-12-18-substrate-r6.md process/archive/`.

### Content assertions

- `sh -c 'test "$(ls RUNBOOK-*.md)" = "RUNBOOK-2026-12-19-substrate-r7.md"'`
- `sh -c '! git grep -n "substrate-r6" -- ":!process" ":!RUNBOOK-2026-12-19-substrate-r7.md"'`
- `sh -c 'git show HEAD:RUNBOOK-2026-12-18-substrate-r6.md | cmp - process/archive/RUNBOOK-2026-12-18-substrate-r6.md'`, run before the commit

### Command exit codes

- `git mv RUNBOOK-2026-12-18-substrate-r6.md process/archive/` returns 0

## observation contract

None; documentation.

## rules

- 12: the archive that holds rounds 4 and 5 holds round 6.

## done criteria

One runbook is at the top, and it is round 7.

## notes

Card 464 of pass 1 did the same with round 5. substrate-ui's runbook names round 6 in one line, which card 363 changes there.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

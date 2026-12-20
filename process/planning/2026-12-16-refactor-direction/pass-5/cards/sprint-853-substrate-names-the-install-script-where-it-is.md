---
id: 853
status: pending
phase: 5
pass_kind: docs
---

# Sprint 853 — substrate names the install script where it is

*Committed in substrate.*

## scope

The three documents of substrate that tell how substrate-ui installs or bundles this library name `scripts/release/install-local-substrate.sh` and `scripts/release/fetch-python-runtime.sh`, where card 851 puts them.

## prerequisites

- 851, built in the `substrate-ui` that stands beside this repository

## context_files

- `../sdd-kit-3/AGENTS.md`
- `RUNBOOK-2026-12-19-substrate-r7.md`, lines 35 and 122
- `docs/architecture/public-api-migration.md`, line 63
- `process/planning/2026-12-16-refactor-direction/RUNBOOK.md`, lines 85, 88, 126 and 147

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Records of the past keep the path they were written with: `process/archive/`, `process/sprints/`, the older plans, and the cards, decks and `CLOSE.md` of this refactor's passes.

## artifact contract

### Files created

- none

### Files modified

- `RUNBOOK-2026-12-19-substrate-r7.md`
- `docs/architecture/public-api-migration.md`
- `process/planning/2026-12-16-refactor-direction/RUNBOOK.md`

### Edits

```
perl -pi -e 's{(?<![\w/-])scripts/(?=install-local-substrate\.sh|fetch-python-runtime\.sh)}{scripts/release/}g' RUNBOOK-2026-12-19-substrate-r7.md docs/architecture/public-api-migration.md process/planning/2026-12-16-refactor-direction/RUNBOOK.md
```

### Content assertions

- `sh -c '! grep -nE "scripts/(install-local|fetch-python)" RUNBOOK-2026-12-19-substrate-r7.md docs/architecture/public-api-migration.md process/planning/2026-12-16-refactor-direction/RUNBOOK.md'`
- `sh -c 'test "$(cat RUNBOOK-2026-12-19-substrate-r7.md docs/architecture/public-api-migration.md process/planning/2026-12-16-refactor-direction/RUNBOOK.md | grep -oE "scripts/release/(install-local-substrate|fetch-python-runtime)\.sh" | wc -l)" -eq 7'`
- `test -f ../substrate-ui/scripts/release/install-local-substrate.sh`
- `test -f ../substrate-ui/scripts/release/fetch-python-runtime.sh`

### Command exit codes

- `git diff --check` returns 0

## observation contract

None; the card changes documents.

## done criteria

A reader who follows a document of substrate finds the script.

## notes

The runbook of the refactor gives the command that makes the next pass's worktree, which is cut from the end of this pass, so its path is the new one.

Substrate's commit hook reads all of `../substrate-ui/scripts` and does not change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One path in three documents, one concept.

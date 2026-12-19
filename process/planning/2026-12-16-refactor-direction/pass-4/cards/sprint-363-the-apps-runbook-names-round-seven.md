---
id: 363
status: pending
phase: 4
pass_kind: docs
---

# Sprint 363 — the app's runbook names substrate's round 7

## scope

One line of substrate-ui's `RUNBOOK-2026-12-18-project-r13.md` gives the path of substrate's runbook. It names round 7. The card is committed in substrate-ui.

## prerequisites

- 337 (moves round 6 to substrate's archive)
- 362 (substrate-ui's commit hook passes again)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../substrate-ui/RUNBOOK-2026-12-18-project-r13.md`, line 63
- `../substrate-ui/WORKING_AGREEMENT.md`, line 731

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- Nothing else of the runbook changes.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/RUNBOOK-2026-12-18-project-r13.md`

### Edits

**`../substrate-ui/RUNBOOK-2026-12-18-project-r13.md`**, line 63 at `c74168a0`, a part of the line. Old:

```markdown
`../substrate/RUNBOOK-2026-12-18-substrate-r6.md`
```

New:

```markdown
`../substrate/RUNBOOK-2026-12-19-substrate-r7.md`
```

### Content assertions

- `sh -c '! git -C ../substrate-ui grep -n "substrate-r6" -- . ":(exclude)process"'`
- `test -f RUNBOOK-2026-12-19-substrate-r7.md`

### Command exit codes

- `git -C ../substrate-ui diff --check` returns 0

## observation contract

None; documentation.

## rules

- 16: the line gives the place the file has.

## done criteria

The path leads to a file.

## notes

The commit is made in `../substrate-ui`, on its branch `pass4`, with that repository's hook: `git -C ../substrate-ui -c core.hooksPath=.githooks commit`.

substrate-ui's working agreement says of its runbook: "one copy, edited in place". So this is an edit and not a new round, as it would be in substrate.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

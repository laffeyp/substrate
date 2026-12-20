---
id: 363
status: pending
phase: 4
pass_kind: docs
---

# Sprint 363 — the app's runbook names substrate's round 7

## scope

In substrate-ui, `RUNBOOK-2026-12-18-project-r13.md` gives the path of round 7 of substrate's runbook. The change is made in place: the first lines give its date, and the text before it is kept in `process/archive/`. The card is committed in substrate-ui.

## prerequisites

- 337 (moves round 6 to substrate's archive)
- 362 (substrate-ui's commit hook passes again)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../substrate-ui/RUNBOOK-2026-12-18-project-r13.md`, lines 1–5 and 63
- `../substrate-ui/WORKING_AGREEMENT.md`, line 731

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- No command, date of a run or output of the runbook changes.

## artifact contract

### Files created

- `../substrate-ui/process/archive/RUNBOOK-2026-12-18-project-r13-before-substrate-r7.md`, a copy of the runbook before this card

### Files modified

- `../substrate-ui/RUNBOOK-2026-12-18-project-r13.md`

### Edits

First `cp ../substrate-ui/RUNBOOK-2026-12-18-project-r13.md ../substrate-ui/process/archive/RUNBOOK-2026-12-18-project-r13-before-substrate-r7.md`. Then the edits below. Line numbers are those of the file at `c74168a0`, and each old text is a part of its line.

**`../substrate-ui/RUNBOOK-2026-12-18-project-r13.md`**, line 3. Old:

```markdown
*2026-12-18, round 13 (round 12, 2026-12-16, is `process/archive/RUNBOOK-2026-12-16-project-r12.md`).
```

New:

```markdown
*2026-12-19, round 13, changed in place (its text of 2026-12-18 is `process/archive/RUNBOOK-2026-12-18-project-r13-before-substrate-r7.md`; round 12, 2026-12-16, is `process/archive/RUNBOOK-2026-12-16-project-r12.md`).
```

**`../substrate-ui/RUNBOOK-2026-12-18-project-r13.md`**, line 5. Old:

```markdown
section 1.6 names round 6 of Substrate's runbook.
```

New:

```markdown
section 1.6 names Substrate's runbook, since 2026-12-19 its round 7.
```

**`../substrate-ui/RUNBOOK-2026-12-18-project-r13.md`**, line 63. Old:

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
- `sh -c 'cd ../substrate-ui && git show HEAD:RUNBOOK-2026-12-18-project-r13.md | cmp - process/archive/RUNBOOK-2026-12-18-project-r13-before-substrate-r7.md'`, run before the commit

### Command exit codes

- `git -C ../substrate-ui diff --check` returns 0

## observation contract

None; documentation.

## rules

- 16: the line gives the place the file has.

## done criteria

The path leads to a file, the first lines give the date of the change, and the prior text is in the archive.

## notes

The commit is made in `../substrate-ui`, on its branch `pass4`, with that repository's hook: `git -C ../substrate-ui -c core.hooksPath=.githooks commit`.

substrate-ui's working agreement says of its ground files, the runbook among them: "one copy, edited in place, dated on the first line; a prior version goes to `process/archive/`". So this is an edit and not a new round, as it would be in substrate. The file keeps its name, which `README.md` and `WORKING_AGREEMENT.md` of that repository give. The archived copy has a name of its own, because round 13 will itself go to that folder when round 14 is written.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and its archived copy, one concept.

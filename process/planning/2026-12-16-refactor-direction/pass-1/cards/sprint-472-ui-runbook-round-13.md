# Sprint 472 — substrate-ui's runbook, round 13, links to substrate's round 6

---
id: 472
status: pending
phase: 1
pass_kind: docs
---

## scope

Section 1.6 of `../substrate-ui/RUNBOOK-2026-12-16-project-r12.md` links to substrate's round 5, which card 464 moved. That runbook's own rule is "No in-place edits to … this runbook. New round, new file." Round 12 moves to `process/archive/`, round 13 takes its place with four lines changed, and the two documents that name round 12 follow. The checkable property: one runbook sits at the top, it is round 13, and the substrate runbook it names exists.

## prerequisites

- 464 (substrate's round 6, which names round 13 of this runbook), 470 (the branch)

## where this card runs

This card changes files in `../substrate-ui` only and is committed there, on the branch `pass1-run2` that card 470 cut from its HEAD. From the root of the substrate repository:

```sh
cd ../substrate-ui
git switch pass1-run2
```

Every command below runs in `../substrate-ui`.

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../substrate-ui/RUNBOOK-2026-12-16-project-r12.md`
- `../substrate-ui/README.md`, line 46; `../substrate-ui/WORKING_AGREEMENT.md`, "Documents"

## signal contract

### Emits

- none — documentation

### Consumes

- the context files

### Invariants

- round 12's text is not changed
- no command output or date of a run is written that round 12 does not hold

## artifact contract

### Files created

- `../substrate-ui/RUNBOOK-2026-12-18-project-r13.md`

### Files modified

- `../substrate-ui/RUNBOOK-2026-12-16-project-r12.md` (moves to `process/archive/`)
- `../substrate-ui/README.md`
- `../substrate-ui/WORKING_AGREEMENT.md`

### Edits

**1.**

```sh
git mv RUNBOOK-2026-12-16-project-r12.md process/archive/
cp process/archive/RUNBOOK-2026-12-16-project-r12.md RUNBOOK-2026-12-18-project-r13.md
```

Steps 2 to 5 edit `RUNBOOK-2026-12-18-project-r13.md`.

**2.** Line 3, old:

```text
*2026-12-16, round 12 (round 11, 2026-12-04, is `process/archive/RUNBOOK-2026-12-04-project-r11.md`).
```

New:

```text
*2026-12-18, round 13 (round 12, 2026-12-16, is `process/archive/RUNBOOK-2026-12-16-project-r12.md`).
```

**3.** Line 5, old:

```text
*What changed from round 11: the method stays `../sdd-kit-3/` (the 2026-12-14 adoption of `../sdd-kit-k2-beta/` was an experiment and is not in use); the Python commands run in this repository's own `.venv` (`uv run --project .`), with Substrate installed into it non-editably by `scripts/install-local-substrate.sh`; the window, backend and session code moved in the topology-foundation refactor (PRs #17, #18), so the code paths, the client-spec folders and the `npm run build` contents are rewritten; the commit hook list is 21 hooks, not 13; CI installs this repository's locked environment and reports client coverage through nyc; `../substrate/` has its own runbook again. Chapters 5A, 5B, 6 and 8A.5 are carried from round 11 unchanged and were not re-run.*
```

New:

```text
*What changed from round 12: section 1.6 names round 6 of Substrate's runbook. Pass 1 of Substrate's refactor of 2026-12-16 gave the library a new layout; the name and private-import baselines and the import contracts here follow it. Nothing was run again: every date and output below is round 12's.*
```

**4.** Line 9, old:

```text
| Last updated | 2026-12-16 |
```

New:

```text
| Last updated | 2026-12-18 |
```

**5.** Line 63, old:

```text
`../substrate/RUNBOOK-2026-12-16-substrate-r5.md`
```

New:

```text
`../substrate/RUNBOOK-2026-12-18-substrate-r6.md`
```

**6.** `README.md`, line 46, and `WORKING_AGREEMENT.md`, line 731, one occurrence each, old:

```text
`RUNBOOK-2026-12-16-project-r12.md`
```

New:

```text
`RUNBOOK-2026-12-18-project-r13.md`
```

### Content assertions

Each returns 0.

- `sh -c 'test "$(ls RUNBOOK-*.md)" = RUNBOOK-2026-12-18-project-r13.md'`
- `test -f process/archive/RUNBOOK-2026-12-16-project-r12.md`
- `test -f ../substrate/RUNBOOK-2026-12-18-substrate-r6.md`
- `sh -c '! grep -n "project-r12" README.md WORKING_AGREEMENT.md'`
- `sh -c 'test "$(git diff --no-index --numstat process/archive/RUNBOOK-2026-12-16-project-r12.md RUNBOOK-2026-12-18-project-r13.md | cut -f1)" = 4'`

### Command exit codes

- `git diff --check` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add RUNBOOK-2026-12-18-project-r13.md README.md WORKING_AGREEMENT.md process/archive/RUNBOOK-2026-12-16-project-r12.md
git commit -m "pass 1, card 472: runbook round 13 links to substrate's round 6"
```

## observation contract

Not required: `pass_kind: docs`.

## done criteria

Round 13 stands at the top of substrate-ui, its link to substrate's runbook resolves, and the two documents that name the runbook name round 13.

## notes

Commit `7beaf47e` did the same for round 12: it moved round 11 to `process/archive/`, wrote the new file and changed the one line in `README.md` and in `WORKING_AGREEMENT.md`. It made no archive copy of the working agreement for a one-line link change, and this card makes none. Four files change because a round is one thing. Step 13 of card 464 already names round 13 in substrate's runbook.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a new round of a document moves the old one and its links.

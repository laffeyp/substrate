---
id: 334
status: pending
phase: 4
pass_kind: docs
---

# Sprint 334 — the runbook's round 7 names the examples

## scope

`RUNBOOK-2026-12-19-substrate-r7.md` is created from round 6. The lines that name the examples give the new folder and its commands, and the line on the current direction points to the refactor's own runbook. Round 6 stays in its place until card 337.

## prerequisites

- 120, 322 (the debate's command and the examples' guide)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `RUNBOOK-2026-12-18-substrate-r6.md`
- `process/WORKING_AGREEMENT.md`, "Documents"

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- Round 6's text does not change.
- No date or output of a run is written that round 6 does not hold.

## artifact contract

### Files created

- `RUNBOOK-2026-12-19-substrate-r7.md`

### Files modified

- none

### Edits

First `cp RUNBOOK-2026-12-18-substrate-r6.md RUNBOOK-2026-12-19-substrate-r7.md`. Every edit below is in the new file. Each old text is a part of a line unless it is a whole one, stands once, and the rest of the line stays.

**1.** Line 3. Old:

```text
*2026-12-18, round 6. Supersedes round 5 (`process/archive/RUNBOOK-2026-12-16-substrate-r5.md`); round 4 is beside it;
```

New:

```text
*2026-12-19, round 7. Supersedes round 6 (`process/archive/RUNBOOK-2026-12-18-substrate-r6.md`); rounds 4 and 5 are beside it;
```

**2.** Line 8. Old:

```text
| Last updated | 2026-12-18 |
```

New:

```text
| Last updated | 2026-12-19 |
```

**3.** The paragraph "What changed from the previous round", the whole line. Old:

```text
**What changed from the previous round.** Pass 1 of the refactor of 2026-12-16 gave the library one layout: every part is a package, `_support/` is gone, the tests mirror the packages, and the commit hook runs the structure test. This round names those paths and points to that refactor. Nothing else was run again: every date and output below is round 5's.
```

New:

```text
**What changed from the previous round.** Pass 4 of the refactor of 2026-12-16 moved the examples out of the package, into the top-level `examples/`, where each runs with `python -m examples.<name>`. This round names that folder and those commands. Nothing else was run again: every date and output below is round 5's.
```

**4.** "The current direction". Old:

```text
Read `DIRECTIONS-2026-12-16.md`, then `PLAN-2026-12-16-refactor-direction-r4.md`, which sets six passes, then `FORM-substrate.md`, which holds the layout pass 1 leaves.
```

New:

```text
Start at its `RUNBOOK.md`, which says where the work stands and what to read; `FORM-substrate.md` beside it holds the layout.
```

**5.** "The code". Old:

```text
`topologies/` (`best_of_n`, `code_review`, `coding_flow`, `tool_loop`), `examples/`. Tests in `tests/`, one folder per package.
```

New:

```text
`topologies/` (`best_of_n`, `code_review`, `coding_flow`, `tool_loop`). The examples are in the top-level `examples/`; `src/substrate/examples/` holds only what substrate-ui still imports. Tests in `tests/`, one folder per package.
```

**6.** "The build system". Old:

```text
the sdist include-list, the eight import-linter contracts)
```

New:

```text
the sdist include-list, the import-linter contracts)
```

**7.** The inventory, a whole line. Old:

```text
| Example topologies | `src/substrate/examples/` (catalogue `src/substrate/examples/README.md`) |
```

New:

```text
| Example topologies | `examples/` (guide `examples/README.md`) |
```

**8.** "Day-to-day development", the first block, whole lines. Old:

```text
uv sync --locked --extra dev
uv run --locked python -m substrate run --topology-module src/substrate/examples/ci_configurations.py:debate --root /tmp/substrate-debate --strict
```

New:

```text
uv sync --locked --extra dev
uv run --locked python -m examples.debate --root /tmp/substrate-debate
```

### Content assertions

- `sh -c '! grep -nE "ci_configurations|src/substrate/examples/README" RUNBOOK-2026-12-19-substrate-r7.md'`
- `sh -c 'test "$(diff RUNBOOK-2026-12-18-substrate-r6.md RUNBOOK-2026-12-19-substrate-r7.md | grep -c "^>")" -eq 8'`
- `git diff --exit-code HEAD -- RUNBOOK-2026-12-18-substrate-r6.md`

### Command exit codes

- `sh -c 'd="$(mktemp -d)/debate" && uv run --locked --extra dev --python 3.12 python -m examples.debate --root "$d" && uv run --locked --extra dev --python 3.12 python -m substrate replay "$d" --level 2'` returns 0

## observation contract

None; documentation.

## rules

- 16: the layout of the refactor is stated in its own folder, and the runbook points there.

## done criteria

Round 7 stands beside round 6 and names only what exists when the pass closes.

## notes

The runbook says of itself: "A wrong or stale runbook is fixed by a new round, not an edit." `process/WORKING_AGREEMENT.md`, "Documents", says the same. Cards 335 and 336 move the two links to it, and card 337 puts round 6 in `process/archive/`.

There are nine import contracts before this pass and ten after it, so the count goes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

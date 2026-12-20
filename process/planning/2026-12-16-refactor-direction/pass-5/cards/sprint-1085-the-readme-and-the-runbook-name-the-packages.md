---
id: 1085
status: pending
phase: 5
pass_kind: docs
---

# Sprint 1085 — the README and the runbook name the packages

## scope

`README.md`, `CONTRIBUTING.md` and the project's runbook name the packages, folders and commands of today. The runbook gets a new round, as it asks of itself, and the old round goes to `process/archive/`.

## prerequisites

- 112, 161, 185 (change lines of the three files)
- 1081 (the old folders are gone)
- 1088, 1089 (the comparison the runbook names; this card is built after them)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The packages that leave" and "The example topologies"
- `README.md`, `CONTRIBUTING.md`
- `RUNBOOK-2026-12-19-substrate-r7.md`, as card 161 leaves it

## signal contract

### Emits

- none; documents only

### Consumes

- the files under `context_files`

### Invariants

- No command a person is told to run changes what it does.
- What the runbook says was run on a date stays as it was said.

## artifact contract

### Files created

- `RUNBOOK-2026-12-20-substrate-r8.md`
- `process/archive/RUNBOOK-2026-12-19-substrate-r7.md`, by `git mv`

### Files modified

- `README.md`, `CONTRIBUTING.md`

### Edits

1. The new round, from the old one:

```
git mv RUNBOOK-2026-12-19-substrate-r7.md process/archive/RUNBOOK-2026-12-19-substrate-r7.md
cp process/archive/RUNBOOK-2026-12-19-substrate-r7.md RUNBOOK-2026-12-20-substrate-r8.md
```

2. **`README.md`**, under "Layout". In the one paragraph there, old:

```
`src/substrate/` is the installed library. Its primitives, `topology/` and `record/` form the computation core; `runtime/` holds deprecated paths; `models/`, `tools/` and `topologies/` are adapters and ready-made topologies around it. `example_topologies/` holds the examples, which are not installed.
```

New:

```
The distribution installs seven packages. `src/substrate/` is the core: the parts, the topology that arranges them, and the run record; its `runtime/` holds deprecated paths. Beside it in `src/` stand `substrate_language_models/`, the adapters for models; `substrate_tools/`, the tools a model may call; `substrate_testing/`, helpers for tests, with the conformance suite; `substrate_command_line/`, the command `substrate`; and `substrate_assays/`, the format of an assay's results. The core imports none of them. `example_topologies/` holds the example topologies.
```

In the same paragraph, old: `RUNBOOK-2026-12-19-substrate-r7.md` — new: `RUNBOOK-2026-12-20-substrate-r8.md`.

3. **`CONTRIBUTING.md`**. Old: `RUNBOOK-2026-12-19-substrate-r7.md` — new: `RUNBOOK-2026-12-20-substrate-r8.md`.

Old:

```
proves that fresh runs still match the committed records of every example, of `code_review` and of `swebench_repair`.
```

New:

```
proves that fresh runs still match the committed records of every example topology and of `swebench_repair`.
```

4. **`RUNBOOK-2026-12-20-substrate-r8.md`**. In its first paragraph, old:

```
*2026-12-19, round 7. Supersedes round 6 (`process/archive/RUNBOOK-2026-12-18-substrate-r6.md`); rounds 4 and 5 are beside it;
```

New:

```
*2026-12-20, round 8. Supersedes round 7 (`process/archive/RUNBOOK-2026-12-19-substrate-r7.md`); rounds 4 to 6 are beside it;
```

Old: `| Last updated | 2026-12-19 |` — new: `| Last updated | 2026-12-20 |`.

The paragraph that begins `**What changed from the previous round.**`, whole. New:

```
**What changed from the previous round.** Pass 5 of the refactor of 2026-12-16 took the packages that are not the core out of `substrate`: they stand beside it in `src/`, and the example topologies in `example_topologies/`, where each runs with `python -m example_topologies.<name>`. This round names those folders and those commands. Nothing else was run again: every date and output below is round 5's.
```

The entry that begins `- **The code.**`, whole. New:

```
- **The code.** `src/substrate/__init__.py` (the public names in `__all__`), the core packages `producer/`, `event/`, `bus/`, `view/`, `predicate/`, `trigger/`, `route/`, `termination/`, `topology/`, `record/`, `runtime/` (deprecated paths alone), and the modules they share (`exceptions.py`, `encoding.py`, `utils.py`). Beside the core in `src/`: `substrate_command_line/` (the CLI; `substrate_command_line:main`), `substrate_language_models/`, `substrate_tools/`, `substrate_testing/` (with `conformance/`) and `substrate_assays/`. The example topologies are in `example_topologies/`. Tests in `tests/`, one folder per package.
```

In "Inventory". Old:

```
| Package source | `src/substrate/` |
| CLI entry | `src/substrate/cli/` (`substrate = "substrate.cli:main"`) |
```

New:

```
| The core's source | `src/substrate/` |
| The packages beside it | `src/substrate_assays/`, `src/substrate_command_line/`, `src/substrate_language_models/`, `src/substrate_testing/`, `src/substrate_tools/` |
| CLI entry | `src/substrate_command_line/` (`substrate = "substrate_command_line:main"`) |
```

Old:

```
| Scripts | `scripts/` (CI, record generation, comment and name gates, agent arena, model evaluation) |
```

New:

```
| Scripts | `scripts/` (CI, record generation, comment and name gates, agent arena, model evaluation, the comparison of what two commits offer) |
```

In "Build and test — local", a paragraph is added under the one that begins `The performance floor is at least`:

```
What a change took away is found by comparing two commits. `uv run --locked --extra dev python scripts/compare_offers.py pass1-before-build HEAD scripts/offer_changes.toml` lists the public names, commands, options, and parts of the example topologies that are gone or renamed, and the defaults that differ, each under the line of the plan that names it, and exits 1 for any that none does.
```

### Content assertions

- `sh -c '! grep -nE "substrate-r7|src/substrate/(cli|models|tools|topologies|conformance|evaluation|testing_support|installation)|substrate\.cli|which are not installed" README.md CONTRIBUTING.md'`
- `sh -c '! grep -nE "src/substrate/(cli|models|tools|topologies|conformance|evaluation|testing_support|installation)|substrate\.cli|python -m examples\." RUNBOOK-2026-12-20-substrate-r8.md'`
- `sh -c 'test ! -e RUNBOOK-2026-12-19-substrate-r7.md && test -f process/archive/RUNBOOK-2026-12-19-substrate-r7.md'`
- Every folder the three name in `src/` is there:

```
sh -c 'for folder in $(grep -ohE "src/substrate[a-z_]*/" README.md CONTRIBUTING.md RUNBOOK-2026-12-20-substrate-r8.md | sort -u); do test -d "$folder" || exit 1; done'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 substrate --help` returns 0
- `uv run --locked --extra dev --python 3.12 python -m example_topologies.debate --help` returns 0
- `sh -c 'test -f scripts/compare_offers.py && test -f scripts/offer_changes.toml'` returns 0

## observation contract

None; the card changes documents. The two commands a reader meets first are run above.

## rules

- 12: `docs/api.md` describes the names and the guide of `example_topologies/` the topologies; the README points to both.

## done criteria

A reader who follows the three documents meets no folder, package or command that is gone.

## notes

The runbook says of itself: "A wrong or stale runbook is fixed by a new round, not an edit." Rounds 4 to 6 are in `process/archive/`.

substrate-ui's runbook names `RUNBOOK-2026-12-19-substrate-r7.md` in two places; `writer-closing-b` has that file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One statement, corrected where it is made, one concept.

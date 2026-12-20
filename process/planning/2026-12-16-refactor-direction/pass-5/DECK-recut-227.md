# Replace card 227 with working stages of the cell runner

E5 replacement after two stops. The first stop lost reproduction projection from the salvage error boundary; corrected 227 restores both outcome-construction boundaries and gives `_Cell` a visible constructor. The second stop followed a command extractor that omitted fenced formatting and regression commands. These cards retain that corrected target and number every executable action, with formatting before checks.

## Source and scope

One source file: `research/assay/run.py`, read whole in `/private/tmp/claude-501/s/501545528651/scratchpad/build/p5/g/substrate` on `pass5-g` at `3f959162`. `git status --short` returned no output. Canonical planning is under `worktrees/pass5/substrate`; the original root working copies were untouched.

Corrected 227 at `c3d24169` is the final target. No target behavior, name, field, signature or default is redesigned. No transition alias or renamed helper is needed. After 1148's ordering and formatter, the source is the same as corrected 227 after its formatter.

## Inventory and coverage

Command run against G:

```sh
rg -n '^(class |async def |def |CellClassifier|OutcomeHook|_ZERO_USAGE)' research/assay/run.py
```

Output and disposition:

| Original line | Definition | Card |
| --- | --- | --- |
| 22 | `UsageTotals` | unchanged; 1148 orders definitions |
| 30 | `_sum_usage` | 1146 uses `Envelope` and descriptive locals |
| 41 | `project_reproduction_for_selected` | 1146 preserves selection/defaults and final empty answer |
| 57 | `CaseResult` | unchanged dataclass; 1148 orders definitions |
| 69 | `run_arm_on_case` | 1146 calls `_graded_record` in a thread |
| 91 | `run_suite` | 1147 uses `_Cell`, `_cells`, `cell_name` |
| 102 | `PerCellBudget` | unchanged |
| 107 | `CellClassifier` | unchanged |
| 109 | `OutcomeHook` | 1148 places after its class, removes the forward-reference quotes |
| 113 | `CellOutcome` | unchanged dataclass |
| 129 | `_ZERO_USAGE` | unchanged |
| 132 | `_default_budget_for_cell` | unchanged |
| 136 | `run_suite_with_salvage` | 1148 extracts the two complete outcome boundaries and task ownership |
| 246 | `_classify_or_halt` | 1148 uses `_halt_on_any_error` and `_failed_outcome` |
| 252 | `verdict_for_outcome` | unchanged |

## Cards

| Card | Slug | Kind | Files | Prerequisite |
| --- | --- | --- | --- | --- |
| 1146 | read-and-grade-a-cell-record | refactor stage | `research/assay/run.py` | 013, 223 |
| 1147 | name-each-cell-of-a-suite | refactor stage | `research/assay/run.py` | 1146 |
| 1148 | settle-salvaged-and-fresh-cells | finish | `research/assay/run.py` | 1147 |

1149–1150 are unused. Build 1146, 1147, 1148 where 227 stood, after 226 and before 228. Each commits separately with the normal hook. Three cards replace one: active count increases by two when the supervisor supersedes 227.

1146's new helper already has its fresh-run consumer. 1147's cell class and enumeration already have their sequential-suite consumer. Neither stage calls helpers first defined in 1148. 1148's alias reorder happens before any command imports the module.

## Preservation and checks

- The two dataclasses retain their fields, ordering, frozen behavior and defaults. `UsageTotals` and `PerCellBudget` remain Structs.
- Sequential suite ordering, cell folder spelling, trial numbering and all public signatures stay. The completed final signature adds only corrected 227's `is_salvageable=Path.exists`.
- Usage conversion, missing estimated flags, last selected slot, last matching test result and empty reproduction values stay.
- Salvage grades the existing record without building an arm, charges zero usage and elapsed time, and uses the old root. Fresh runs carry their own usage, elapsed time, root and reproduction.
- Both complete outcome constructions remain inside `except Exception` boundaries; `_failed_outcome` retains exception identity, reason, halt and budget. No `BaseException` catch is introduced.
- Budget and skip calls retain their arguments; the concurrency floor stays one. Completed outcomes are appended and reported under the lock before a halt. Unfinished cancelled tasks have no invented outcome. TaskGroup ownership and thread grading are corrected 227's intended changes.
- Every stage runs formatter, lint, format check and affected tests in explicit numbered order. 1148 contains every corrected 227 assertion, its malformed-slot continue/halt regression, isolated lint, the same assay/SWE tests and structure check. No full-pass suite or relaxed threshold is added.

C11a: ran corrected 227's absence assertion on actual G, without edits:

```sh
sh -c 'test "$(grep -c "except Exception as" research/assay/run.py)" -eq 2 && ! grep -n "gather" research/assay/run.py'
```

Exit 1, output `242:        await asyncio.gather(*(_one(a, c, t) for a, c, t in todo))`. The assertion detects the old task ownership as intended.

## Exact downstream reference changes for the supervisor

No downstream source old/new block changes: the completed file equals corrected 227. Replace the prerequisite token `227` with `1148` in these cards at their existing prerequisite lines:

| Card | Line | Existing prerequisite fragment |
| --- | --- | --- |
| 228 | 16 | `227 (`CaseResult`)` |
| 230 | 16 | `227 (`CaseResult`)` |
| 232 | 16 | `227 (`project_reproduction_for_selected`)` |
| 235 | 16 | `227 (`run_suite`)` |
| 236 | 16 | `227 (the function it tests)` |
| 241 | 16 | `227, 228 (the run and the report)` |
| 245 | 16 | `223, 224, 227, 228` |
| 246 | 16 | `227, 228, 229` |
| 281 | 17 | `227 (changes `research/assay/run.py`, whose types this card reads)` |
| 287 | 17 | `227 (changes `research/assay/run.py`, which one of the tests reads)` |
| 1086 | 19 | `227, 278, 279, 280, 290` |

In 236 and 245, context line 23 changes `as card 227 leaves it` to `as card 1148 leaves it`. 229 reaches this chain through 228; 237 does not depend on 227 and needs no edit. 239's range prerequisites and 250's group prerequisites must resolve through the revised build order rather than execute superseded 227.

The supervisor updates the research-assay deck's 227 row, coverage, dependency rows and public-helper statements to the three stages. Its historical reading record can keep 227. The research-swebench deck's prerequisite rows for 281 and 287 change to 1148; the closing-a deck's 1086 row changes to 1148. Update BUILD-ORDER, RUNBOOK and execution counts after review. CHUNKS' original allocation table remains history; its execution note points to BUILD-ORDER. The unrelated `pyproject.toml` line number 227 in card 006 stays.

Search used for the reference inventory:

```sh
rg -n '227|research/assay/run.py' process/planning/2026-12-16-refactor-direction/pass-5/cards/sprint-*.md
rg -n 'run.py|research-assay|\b227\b' process/planning/2026-12-16-refactor-direction/pass-5/DECK-*.md
```

The first search found the eleven prerequisite sites and two context sites above, corrected 227 itself, these replacement cards and the unrelated line number in 006. No later card edits run.py.

## Reading and execution record

The first read was all of `standards/python-form.md`, in one `cat`, without a range. Read the runbook, directions, complete plan and process, both forms, all CHUNKS, python-form-template, and every authored text file of sdd-kit-3 excluding `_prior-2026-10-29` and caches. Kit fixture image is binary, not authored text. Read both named decks and matching lines of other decks. Oversized outputs were not counted as complete: recovered omitted planning documents in bounded chunks, TECHNIQUES around 130–180 and then the supervisor-audited 20–90/180–210 spans, ADDENDUMS 115–190, and DIRECTIONS alone in full before writing. No compaction occurred.

Read corrected 227 and earlier 013/223 in full. Read downstream 228–230, 235–237, 245–246 in full; other downstream references were read at the cited facts. Read actual G run.py, suite.py, oracle.py and the five affected assay/SWE test files in full. Read project state: working-agreement source, its relevant registry and SWE boundary rules, current vocabulary and latest blackboard tail/decisions; recovered truncated agreement and vocabulary spans. The broad historical blackboard search was truncated and is not claimed as a full historical read.

No probe, card execution, dry-run, source edit, commit, app action or child agent. Only the absence assertion ran against existing source. All card writes used hand `apply_patch`. The supervisor retains supersession, downstream metadata changes and independent review. No source work or extra card is left unwritten in this assignment.

## Independent review and supervisor integration

2026-12-20: `reviewer_recut_227` passed all three cards with zero findings; report `/private/tmp/pass5-review-recut-227.md`. The supervisor verified first full standard reads, original context recovery before writing, full-access permissions and hand-only card writes from the transcripts. It updated the eleven direct prerequisites, two context references, two enclosing prerequisite ranges, deck rows, BUILD-ORDER and RUNBOOK by hand. Card 227 is superseded; the active count is 636. No replacement code changed after review. The build is the runtime test.

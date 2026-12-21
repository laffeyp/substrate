# Deck: research-assay, cards 221–250

The group is the 51 files `CHUNKS.md` lists under "research-assay", all in substrate. The cards are written against substrate `e4934fd5`, whose source is that of `f26464b2` for these files, and quote each file as cards 001 to 186 leave it. Cards 251–260 are unused, and no row is left unwritten.

All cards are committed in substrate. They run after 185, in the order of their numbers, and before 261 to 289.

E5, 2026-12-20: 227 is superseded by independently reviewed 1146–1148, run in that order between 226 and 228. E5, 2026-12-20: 238 is superseded by independently reviewed 1152–1154, run in that order between 237 and 239. The group has 34 active cards. `DECK-recut-227.md` and `DECK-recut-238.md` record the stages and preservation checks; BUILD-ORDER governs execution.

## Concerns

From the plan, pass 5 and "The code inside the files"; the standard, rules 11 to 21 and "Tooling"; and `CHUNKS.md`:

1. The imports the earlier cards rewrite by command, which these cards find done.
2. Rules 11 to 21 for `research/assay/` and `research/scripts/`, and rule 21 for `research/tests/assay/`.
3. Every code of the standard on for these files, and `"research/**"` narrowed to what `research/swebench/` still breaks.
4. No script loses a flag, a variable, an output or a file it writes, and every report and record on disk still reads.

## Searches

Run from the root of substrate.

### S1. The codes

`ruff check --isolated --line-length 100 --target-version py312 --select <the codes, without INP001> research/assay research/scripts research/tests/assay`: 62 findings.

```
assay/arm_measures.py:13               PLC0415                228
assay/coding.py:52,111,112             ANN401                 223
assay/oracle.py:40,57,81               ANN401                 223
assay/preregistration.py:21,38,42      N818, ANN401           221
assay/report.py:183                    PLC0415                228
assay/statistics.py:181,182            N806                   224
scripts/assay_swebench_confirmatory.py:187,226,226,340,376
                                       PLC0415, PLW0603, ASYNC230        246
scripts/bench_coding.py:103,135,136,137,213,213,294
                                       FBT001, PLC0415, PLW0603, ASYNC230   245
scripts/flask_solve.py:107,109–113     PLC0415                243
scripts/smoke_container_arm_n5.py:56   PLC0415                248
scripts/smoke_shim_under_load.py:87    PLC0415                248
tests/assay/case_results.py:13         FBT001                 230, 233
tests/assay/test_agency.py:53          PLC0415                225
tests/assay/test_assay_cells.py:212,319,335,336,345
                                       PLC0415, N802          234
tests/assay/test_assay_coding.py:50,51,53      PLC0415        1152–1154
tests/assay/test_assay_control_plane.py:135,139,141,143,145   PT011   235
tests/assay/test_assay_preregistration.py:221,234,235,255     PLC0415 222
tests/assay/test_assay_realmodel.py:35         PLC0415        237
tests/assay/test_assay_report_arm_fields.py:183,201   PLC0415, FBT001   231
tests/assay/test_assay_report_reproduction.py:104     PLC0415 232
tests/assay/test_assay_stats.py:31,33,115      PT011, PLC0415 224
tests/assay/test_run_suite_with_salvage.py:132,185,376        N818    236
```

Twelve scripts hold 51 lines with a `noqa: E402`, which ruff does not count (`grep -c "noqa: E402" research/scripts/*.py`): cards 240 to 246, and 249.

### S2. Who reads these files

`git grep -nE 'research\.(assay|scripts)|research/(assay|scripts)'`, without `process/` and the group's own files. Five modules and six tests of `research/swebench/` import `suite`, `oracle` and `run` by name; every name they import stays. `tests/topologies/tool_loop/test_tool_loop.py` imports `score_agency`. Three tests of `research/tests/swebench/` read `assay/run.py` and the confirmatory script as text; cards 227 and 246 say what they ask for. `docs/swebench/attaching-a-topology-to-swebench.md` names the confirmatory script twice, and its command stays.

### S3. What is on disk

`process/runs/assays/` holds eight runs with their cells, meta, sidecar and report, all committed. Today's code builds each report again without a difference, which cards 228 and 229 assert for the new code.

### Found by reading

| Where, at `f26464b2` | What | Card |
| --- | --- | --- |
| `preregistration.py:46` | an `Iterable` of arms is gone through twice | 221 |
| `preregistration.py:75` | one function reads and checks five fields | 221 |
| `statistics.py:56,153` | the bootstrap and the score test each in one body; a normal quantile by Newton's method | 224 |
| `agency.py:86` | one function of 70 lines with ten variables | 225 |
| `control_check.py:24` | every error read as "did not run" | 226 |
| `run.py:136` | one function of 110 lines; tasks nobody waits for when one halts; a record graded on the loop | 227 |
| `report.py:92`, `arm_measures.py:23` | one function of 230 lines, and a class that holds `ArmReport` a second time | 228 |
| `cells.py:92` | three steps in one body | 229 |
| two tests of the report | a private function replaced by its name in a string, which `SLF001` does not see | 231, 234 |
| `test_assay_report_unpublishable.py` | a control without a record, so no arm had a delta at any floor | 233 |
| two tests | the same Topology and suite | 235 |
| `test_assay_control_plane.py:132` | a suite's arguments in the wrong order, unseen behind `ValueError` | 235 |
| `test_run_suite_with_salvage.py` | eight Topologies built by hand, and three factories never called | 236 |
| four scripts | the same choice of instances | 239–241 |
| `assay_container_run.py`, `assay_host_run.py` | one script written twice | 240 |
| `bench_coding.py:250` | a second `run_suite_with_salvage` | 245 |
| `agency_assay.py:48` | the first prompt of `AGENCY_SUITE`, written out again | 244 |
| `assay_swebench_confirmatory.py:225` | one function of 230 lines, and 24 globals | 246 |
| two smoke scripts | the lines of a record's first segment read by hand | 248 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 221 | the-refusal-of-a-registration-is-an-error | finish | `assay/exceptions.py` (new), `preregistration.py`; a name in its test | 164, 166, 178 |
| 222 | a-registration-is-tested-with-imports-at-the-top | finish | `test_assay_preregistration.py` | 221 |
| 223 | a-grader-says-what-it-grades | finish | `oracle.py`, `coding.py` | 013, 113, 162, 163, 166, 168, 182 |
| 224 | the-verdicts-of-a-comparison-are-an-enum | finish | `statistics.py`, its test; two lines of `power_sim.py` | 221 |
| 225 | the-agency-score-names-what-it-looks-for | finish | `agency.py`, its test | 061, 177, 178 |
| 226 | a-control-without-a-record-did-not-run | finish | `control_check.py` | 221 |
| 227 | a-cell-is-run-or-graded-again-in-named-steps | superseded | replaced by 1146–1148 | not built |
| 1146 | read-and-grade-a-cell-record | refactor stage | `run.py` | 013, 223 |
| 1147 | name-each-cell-of-a-suite | refactor stage | `run.py` | 1146 |
| 1148 | settle-salvaged-and-fresh-cells | finish | `run.py` | 1147 |
| 228 | the-report-is-built-from-an-arms-cells | finish | `arm_measures.py`, `report.py` | 013, 224, 1148 |
| 229 | a-suite-is-rebuilt-in-named-steps | finish | `cells.py` | 013, 228 |
| 230 | the-report-tests-share-their-results-and-a-real-record | add | `case_results.py` | 013, 1148 |
| 231 | an-arms-line-of-the-report-is-tested-field-by-field | finish | `test_assay_report_arm_fields.py` | 228, 230 |
| 232 | the-agreement-of-a-reproduction-is-tested-by-its-table | finish | `test_assay_report_reproduction.py` | 1148, 228, 230 |
| 233 | the-floor-of-a-report-is-tested-on-real-records | finish | `test_assay_report_unpublishable.py`, `case_results.py` | 228, 230–232 |
| 234 | the-files-of-a-run-are-written-in-one-place | finish | `test_assay_cells.py` | 013, 229, 230 |
| 235 | two-tests-of-the-control-share-one-demo-suite | finish | `demo_suite.py` (new), two tests | 013, 014, 226, 1148 |
| 236 | a-sweep-is-tested-on-one-echoing-suite | finish | `test_run_suite_with_salvage.py` | 013, 1148 |
| 237 | the-oracles-and-the-live-model-are-tested-by-public-names | finish | two tests | 013, 014, 182, 223 |
| 1152 | test-coding-provenance-by-case | refactor stage | `test_assay_coding.py` | 013, 162, 221, 223, 237 |
| 1153 | test-coding-oracle-attacks-by-case | refactor stage | `test_assay_coding.py` | 1152 |
| 1154 | finish-coding-suite-and-gate-tests | finish | `test_assay_coding.py` | 1153 |
| 239 | what-the-research-scripts-share-stands-once | add | `scripts/utils.py`, its test | 013, 221–229 |
| 240 | two-backends-are-scored-by-one-loop | finish | `assay_container_run.py`, `assay_host_run.py` | 014, 239 |
| 241 | the-matrix-and-the-solver-run-name-their-steps | finish | `assay_matrix_run.py`, `assay_swebench_run.py` | 014, 1148, 228, 239 |
| 242 | two-checks-of-a-workspace-import-at-the-top | finish | `assay_container_smoke.py`, `assay_workspace_gate.py` | 239 |
| 243 | two-solves-of-one-instance-name-their-steps | finish | `solve_instance.py`, `flask_solve.py` | 014, 163, 164, 239 |
| 244 | the-agency-assay-runs-its-cells-in-one-loop | finish | `agency_assay.py`, its test | 014, 061, 178, 179, 225, 239 |
| 245 | the-coding-bench-runs-through-the-sweep | finish | `bench_coding.py` | 013, 223, 224, 1148, 228, 239 |
| 246 | the-confirmatory-run-names-its-steps | finish | `assay_swebench_confirmatory.py`, its test | 013, 221, 1148, 228–229, 239 |
| 247 | the-watchdog-and-the-summary-read-a-sweep-by-parts | finish | `assay_watchdog.py`, `summarize_wire_check.py` | 013 |
| 248 | two-smoke-runs-read-their-cells-from-the-record | finish | `smoke_container_arm_n5.py`, `smoke_shim_under_load.py`; a test of the second | 239, 246 |
| 249 | the-power-simulation-names-its-scenarios | finish | `power_sim.py` | 224 |
| 250 | the-codes-are-on-for-the-assays | finish | `pyproject.toml` | 179, 221–237, 1152–1154, 239–249 |

Three files are changed by two cards, in this order: `test_assay_preregistration.py` by 221 and 222, `case_results.py` by 230 and 233, `power_sim.py` by 224 and 249.

## Coverage of the 51 files

| Files | Card |
| --- | --- |
| `assay/__init__.py`, `assay/suite.py` | no change. Read; they break no code |
| `assay/coding_problems/`, eight files | no change. They hold the texts of the problems, which a run's fingerprint and a model's prompt depend on |
| `assay/`, the other ten | 221, 223 to 229 |
| `scripts/`, sixteen files | 240 to 249 |
| `tests/assay/test_coding_problems.py` | no change but the import card 162 gives it |
| `tests/assay/`, the other fourteen | 222, 224, 225, 230 to 237, 1152–1154 |

No test goes without its assertions. Each card that joins or splits tests names where they are; 232 takes out one line that two other files ask too.

## Cross-package

Files outside the group that a card changes: `pyproject.toml` (250). New files: `assay/exceptions.py`, `scripts/utils.py`, `tests/assay/demo_suite.py`, and `test_utils.py`, `test_agency_assay.py`, `test_confirmatory.py` and `test_smoke_shim.py` in `tests/scripts/`.

Lines of the group that import what another group changes, after it runs:

- **`research-swebench`**: 274 renames `swebench_repair_topology` in `solve_instance.py` and `flask_solve.py` by command, and finds it once as an import and once as a call in each, as 243 leaves them. `scripts/utils.py` imports `interleave_by_repo`, `grade_patch` and `firewall_check`, whose names its cards keep. 281 lists the confirmatory script as a caller of `build_arms_for_mode`: after 246 the call is in `_registered_arms`. 289 takes out the two lines of `pyproject.toml` that 250 writes in the words 289 quotes.
- **`research-swebench`** may name a cell's folder with `cell_name(arm, case_id, trial)` of `assay/run.py`, which 1147 makes.

## Gaps in the plan that were filled

The plan and the forms give `research/` no tree. Where a file had to stand somewhere new, a rule's text gave the place, and nothing was chosen:

| Gap | Filled so | Ground |
| --- | --- | --- |
| The name and home of the error | `PreregistrationViolationError`, in `assay/exceptions.py` | rule 6; the nine names of pass 3 gained `Error` the same way |
| Where helpers of several scripts stand, and their test | `scripts/utils.py`, `tests/scripts/test_utils.py` | rules 7 and 10 |
| The line of twelve scripts that puts the repository on the path | it goes | rule 9; `uv run` installs the project in place and puts the root on the path, which 239 asserts from the folder `/` |
| How `bench_coding.py` keeps its own test of a folder fit to be graded again | `run_suite_with_salvage` takes `is_salvageable`, whose default is what it did | rule 13; a refactor never removes functionality |
| How the error of a halting cell, or of a case that cannot be prepared, comes out of a `TaskGroup` | `first_failure` of `assay/run.py` gives it back, and the caller raises it outside the handler (1148, 246) | a run ends with the error itself, as today |
| How the scripts read their arguments | `argparse`, with the same places and defaults | rule 12 |
| The roles of an arm, the classes of an oracle and the states of the control check | they stay strings | `research/swebench/` imports them by name, and its cards quote its files as they are |
| Names of private steps and of tests | chosen by the cards | a name inside a part is left to the writer |

## What differs for a person at a terminal

- Five scripts that read `sys.argv` by place now have `--help`, and refuse a word that is no number where one is asked for, or one word too many, with the usage (240, 241, 243).

Read side by side with the old scripts, nothing that one measures, counts or records differs. The build and its tests are the proof.

## To report

- **`wall_ms` of an image pull holds the wait for a free place**, because it counts from `ImageRequested`, which is told for every image at once. Kept, with a test (246).
- **A model given twice to `agency_assay.py --suite` shows its second run on both of its lines**, and its first nowhere. Kept, with a test (244).
- **The two smoke scripts read one segment of a record**, whichever the folder names first. A segment without the start of the run is told with `wall=0ms`. Kept, with tests in 239 and 248.
- **`SWEBENCH_INSTANCE_IDS` that holds a comma and no name takes no instance**, and the run then ends with "a Suite needs at least one Case". Kept, with a test (246).
- **`graded_rate` counts a cell that never ran among the graded ones.** Only cells without a verdict are taken away. The committed reports were written so, and the cards keep it (228).
- **`flask_solve.py` prints the paths it touches two characters short**, `c/flask/blueprints.py`. Kept (243).
- **The watchdog does not find a run that a smoke script started**, because they start it as a module. Kept (247).
- **A coding candidate over 16 KiB is on the record as a reference**, and a grade reads the record without resolving it, so its cell fails. It does so today (223).
- **`SWEBENCH_REPRO_K` changes nothing**, as the script's usage says. Kept (246).

## How it was read, and the probes

Every file of the group was read whole with Read, and so were the standard, its template, the runbook, the directions, the plan, the checklist, both forms, the decks of the five substrate groups before this one, and `assay_format.py`. Of the kit, the larger files were read with Read and the rest with `cat`; the head of `README.md` to the middle of `process-not-prompt-summary.md` came in one piece cut at 29,500 characters, and the end of the summary in another. `CHUNKS.md` was read to line 330 and from 1390 to 1500, which hold the table, this group's list and parts of the app's. `DECK-session-events.md` is not a substrate group's and was not read. `DECK-example-topologies.md` was read again after its correction.

Read whole with `cat`: cards 013, 014, 162, 163, 164 and 166, `pyproject.toml`, and the modules of `research/swebench/` these files call. Cards 113 and 178 were read to their rules. Of 061, 167, 168, 177, 179, 180 and 289 only the lines that concern these files were read.

Probes, each on lines typed by the writer in the scratch folder, against today's code:

- The resampling of card 224 gives the interval of today's in 60 bootstraps, its list of rejections in 400, and its verdict of the score test in 10,926.
- A `TaskGroup` gives back the first error with its cause and cancels the rest; a run of a Topology that is cancelled ends its Producer's body first; a damaged record raises a `SubstrateError`, and an absent one reads as empty.
- `across_repos` takes the instances the four scripts took, in 500 random lists.
- The numbers the cards pin were measured on today's code: the four of the bootstrap's test (224), the fingerprint of the confirmatory defaults (246), the summary's hash and the watchdog's line (247), the three rates (249), the tables for a model given twice (244), and the order of the events and the `wall_ms` of three pulls with one place (246).

After the review, 223, 226, 228, 233, 237, 239, 246 and 248 were corrected by hand. 237 quotes `test_assay_oracle.py` as card 182 leaves it, from the text in `DECK-example-topologies.md`.

Two scripts read the cards' code blocks, gave each whole module to ruff on standard input, parsed the 23 inline assertions, and looked each old block up in today's file under its new names. They wrote nothing.

**No card's code has been run.** The earlier groups lifted their modules into a scratch folder and ran their tests there. That was tried here twice and refused both times by the permission check of the session, as a destructive or unwanted action, and it was not tried another way. So the tests these cards write, and the modules they test, meet Python for the first time at the build. No card was applied to any copy of the tree.

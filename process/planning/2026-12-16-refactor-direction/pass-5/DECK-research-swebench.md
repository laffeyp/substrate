# Deck: research-swebench, cards 261–290

The group is the 57 files `CHUNKS.md` lists under "research-swebench" and `research/tests/conftest.py`, all in substrate. The cards are written against substrate `28afd394`, whose source is that of `de6c351f` for these files, and quote each file as the earlier cards leave it. Cards 291–300 are unused, and no row is left unwritten.

All cards are committed in substrate. They run after the cards of `research-assay`, in the order of their numbers.

## Concerns

From the plan, pass 5, the brief, and the lists the earlier decks leave for this group:

1. Rules 11 to 21 for each module of `research/swebench/`, and rule 21 for each of its tests.
2. Every code of the standard on for them. An ignore that lasts names its file and its reason.
3. A topology that a function returns becomes a named class with everything the function takes (comment 31).
4. The bodies that read an input from a dict with defaults read it by its type (deck of `example-topologies`).
5. The errors of the package in its `exceptions.py` (rule 6).

## Searches

Run from the root of the repository.

### S1. The codes

`ruff check --isolated` with the 29 codes of the standard that apply here (not `INP001`), over `research/swebench`, `research/tests/swebench` and `research/tests/conftest.py`: 139 findings, 68 in the source and 71 in the tests.

```
arms.py                     28, 56, 88, 101                        PLC0415           card 279
batch_grade.py              33, 34, 35, 59, 71, 89, 94             PLC0415           card 270
confirmatory.py             88 FBT001; 359, 386 PLC0415                              card 281
errors.py                   28, 32, 36                             N818              card 261
grade_producer.py           41                                     ANN401            card 276
harness.py                  92, 94, 143, 144, 145, 168             PLC0415           card 268
host.py                     46                                     PLC0415           card 283
matrix.py                   60, 86, 140 ANN401; 91 PLC0415                           card 278
oracles.py                  24, 94, 94, 173, 173, 280, 280 ANN401; 119, 305 PLC0415  card 269
predictions.py              62                                     PLC0415           stays: `swebench` is an optional extra
solve_and_grade.py          25, 32 ANN401; 34 PLC0415                                card 277
suite.py                    50, 51, 52, 63, 64, 232                PLC0415           card 280
solver/applier.py           167                                    PLC0415           card 266
solver/assemble.py          86, 87 N806; 122, 140, 169 ANN401; 172, 176 PLC0415      card 274
solver/ci_configuration.py  19                                     PLC0415           card 273
solver/docker_test_runner.py 22, 74, 75, 76, 103                   PLC0415           card 267
solver/firewall.py          11 N818 (261); 19, 20 PLC0415                            card 265
solver/localize.py          58                                     ANN401            card 271
solver/repair.py            50, 74                                 ANN401            card 272
```

Four findings stay: the imports of `swebench` in `harness.py`, `predictions.py` and `docker_test_runner.py`, and of `httpx` in `confirmatory.py`. Card 289 names the four files. `S101`, which is off for `research/**` too, has two `assert`s in the source, both in `confirmatory.py` and none after card 281.

In the tests: 62 of `PLC0415`, four of `N802`, three of `SLF001` and two of `PT011`. Cards 262, 265 to 269, 274 to 280 and 284 to 288.

### S2. Functions that return a Topology

`grep -rnE "^def .*|\) -> Topology" research/swebench`, and a reading of each:

| Function | Becomes | Card |
| --- | --- | --- |
| `swebench_repair_topology` | `SwebenchRepair`, nine parameters | 274 |
| `swebench_solve_and_grade_topology` | `SwebenchSolveAndGrade`, seventeen parameters | 277 |
| `_backend_topology` | `Backend`, one parameter | 278 |
| `_backend_topology_with_grade` | `BackendWithGrade`, nine parameters | 278 |
| `solver_topology_from_payload` | stays: it reads a payload and calls `SwebenchRepair` | 279 |
| `swebench_repair_ci` | stays: a CI configuration, which `gen_topology_records.py` calls | 273 |
| `_build_solver_arm_from_payload` | gone into `build` of `swebench_repair_arm`, its one caller | 278 |

No topology of the group is deprecated.

### S3. Who uses the group from outside

`git grep -nE "research[./]swebench|swebench_(repair|solve)"`, without `process/` and the group: ten scripts of `research/scripts/`, `scripts/gen_topology_records.py`, two scripts of `scripts/_deprecated/`, `pyproject.toml`, and documents. One name they use changes, `swebench_repair_topology`, in `flask_solve.py` and `solve_instance.py`, by the command of card 274. Both calls give every argument by name.

### Found by reading

| Where, at `28afd394` | What | Card |
| --- | --- | --- |
| `harness.py:142`, `suite.py:49`, `docker_test_runner.py:73` | one writer of events on stderr, three times | 263, 267, 268, 280 |
| `firewall.py:22`, `suite.py:42`, `oracles.py:50`; `workspace.py:29`, `select_regression.py:41` | the files of a diff, read in five places | 263 to 265, 269, 280 |
| `applier.py:217`, `workspace.py:57` | the staged diff of a checkout, twice | 264, 266 |
| `harness.py:100`, `batch_grade.py:96` | the call of the harness in this process, twice | 268, 270 |
| `harness.py:329`, `oracles.py:79` | the name of a graded patch's run, twice | 268, 269 |
| `oracles.py` | nine `Result(…)` with the same five arguments; recall measured again beside `localize.py` | 269 |
| `arms.py:58,90`, `matrix.py:191` | the models of an arm, three times | 278, 279 |
| `suite.py:194,224` | the text of one rule, twice | 280 |
| `assemble.py`, `repair.py`, `grade_producer.py` | fifteen fields read with a default no Trigger leaves out | 272, 274, 276 |
| `applier.py:30`, `confirmatory.py:194`, `container_agent.py:70`, `harness.py:155` | functions of 40 to 160 lines | 266, 281, 282, 268 |
| `container_agent.py:25`, `host.py:17` | the type of a model, declared again | 282, 283 |
| `container_agent.py:110` | an edit counts as done if its note holds the word `applied`, also in a file's path | 282 keeps it; see "To report" |
| seven tests | a git repository made by hand; three readers of events | 262 |
| `test_container_events.py:98`, `test_harness_events.py:52` | a test reads the source for the names of events | 267, 268 |
| `test_repo_clone_events.py:31,52` | a private constant replaced by its name in a string, which `SLF001` does not see | 280 |
| `batch_grade.py`, `shape_row`, `build_arms_for_mode`, `preflight_models` | no test runs them | 270, 281 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 261 | the-errors-of-a-benchmark-run-say-they-are-errors | finish | `errors.py`, `firewall.py`; a rename by command | 013, 014, 163, 164 |
| 262 | the-benchmark-tests-share-one-repository | add | `research/tests/conftest.py`, the test of `workspace.py` | none |
| 263 | the-benchmarks-modules-share-their-helpers | add | `research/swebench/utils.py`, its test | 262 |
| 264 | a-patch-is-read-and-cleaned-in-one-place | finish | `workspace.py`, `select_regression.py` | 262, 263 |
| 265 | the-firewall-names-its-steps | finish | `firewall.py`, its test | 261, 263 |
| 266 | an-edit-is-parsed-placed-and-written-in-steps | finish | `applier.py`, its test; its error in `errors.py` | 261, 262, 264 |
| 267 | a-test-container-tells-its-events-in-one-place | finish | `docker_test_runner.py`, its two tests | 262, 263 |
| 268 | a-harness-call-names-its-steps | finish | `harness.py`, its test; a name in another | 262, 263 |
| 269 | the-oracles-read-a-cell-in-one-place | finish | `oracles.py`, one test | 263, 264, 268 |
| 270 | a-batch-of-records-is-graded-in-steps | finish | `batch_grade.py`, a new test | 264, 268, 269 |
| 271 | the-localizer-is-a-body-a-producer-runs | finish | `localize.py`, its test; a line of `assemble.py` | 014, 161 |
| 272 | a-repair-reads-its-inputs-by-type | finish | `repair.py`, its test; two lines of `assemble.py` | 014, 161, 163, 164, 184, 262, 266, 271 |
| 273 | the-fixture-of-the-repair-is-made-in-named-steps | finish | `ci_configuration.py` | 009 |
| 274 | the-repair-is-a-named-class | finish | `assemble.py`, its test; a rename by command | 163, 164, 262, 265, 271 to 273, and 243 |
| 275 | the-repairs-record-is-tested-in-one-file | fold | three tests and a map into one test | 273, 274 |
| 276 | the-grader-is-handed-the-harness | finish | `grade_producer.py`, its test | 013, 268 |
| 277 | solve-and-grade-is-a-named-class | finish | `solve_and_grade.py`, its test; a rename by command | 262, 269, 274, 276 |
| 278 | a-backend-is-a-named-class | finish | `matrix.py`, its test; a rename by command | 014, 265, 274, 276 |
| 279 | the-arms-take-their-models-from-one-place | finish | `arms.py`, its two tests | 262, 277, 278 |
| 280 | a-case-is-prepared-in-named-steps | finish | `suite.py`, its test | 262, 263, 267, 269 |
| 281 | each-set-of-arms-is-built-by-its-function | finish | `confirmatory.py`, a new test | 013, 014, 1148, 261, 265, 278, 279 |
| 282 | the-container-agent-acts-on-a-workspace-it-is-handed | finish | `container_agent.py`, its test | 014, 264 |
| 283 | the-host-backend-names-its-two-questions | finish | `host.py`, its test | 014, 264 to 266 |
| 284 | a-workspace-is-tested-from-its-start | finish | the test of `container.py` | none |
| 285 | the-container-arm-is-tested-by-what-it-declares | finish | two tests of `matrix.py` | 161, 278 |
| 286 | the-firewall-is-tested-in-one-file | finish | two tests | 013, 265, 268, 269 |
| 287 | the-reasons-of-a-failed-cell-are-tested-with-imports-at-the-top | finish | two tests | 013, 1148, 269, 281 |
| 288 | the-harness-binding-asks-for-its-extras-by-name | finish | two tests | 268 |
| 289 | the-codes-are-on-for-the-benchmark | finish | `pyproject.toml` | 250, 261 to 288 |
| 290 | the-errors-of-the-benchmark-are-in-one-module | move | `errors.py` to `exceptions.py`, `firewall.py`, `confirmatory.py`, one test; three importers by command | 261, 265, 266, 274, 278, 281, 286, 289 |

290 runs last, so the cards before it quote `errors.py`, and `FirewallViolationError` in `firewall.py`, as they stand then. No card after it names either old place.

## Coverage of the 58 files

| Files | Card |
| --- | --- |
| `arms.py` | 279 |
| `batch_grade.py` | 270 |
| `confirmatory.py` | 281 |
| `container.py` | no change. Read; it breaks no rule |
| `container_agent.py` | 282 |
| `errors.py` | 261, 266, and 290, which makes it `exceptions.py` |
| `grade_producer.py` | 276 |
| `harness.py` | 268 |
| `host.py` | 283 |
| `matrix.py` | 278 |
| `oracles.py` | 269 |
| `predictions.py` | no change. Read; its one import in a function is that of an extra |
| `solve_and_grade.py` | 277 |
| `suite.py` | 280 |
| `workspace.py` | 264 |
| `solver/__init__.py`, `records.py`, `select_execution.py` | no change. Read; they break no rule |
| `solver/applier.py` | 266 |
| `solver/assemble.py` | 271, 272, 274 |
| `solver/ci_configuration.py` | 273, and the rename of 274 |
| `solver/docker_test_runner.py` | 267 |
| `solver/firewall.py` | 261, 265, 290 |
| `solver/localize.py` | 271 |
| `solver/repair.py` | 272 |
| `solver/select_regression.py` | 264 |
| `tests/conftest.py`, `test_assay_swebench_workspace.py` | 262 |
| `solver/test_bundled_swebench_repair.py`, `test_swebench_repair_declared_384.py`, `test_swebench_repair_topology_dual_mode.py` | 275 |
| `solver/test_container_events.py`, `test_swebench_select_docker.py` | 267 |
| `solver/test_swebench_applier.py` | 266 |
| `solver/test_swebench_firewall_parser.py` | 265, 286 |
| `solver/test_swebench_localize.py` | 271 |
| `solver/test_swebench_repair.py` | 272 |
| `solver/test_swebench_select_exec.py`, `test_swebench_select_regression.py` | no change. They test pure functions by their public names |
| `solver/test_swebench_solver.py` | 274 |
| `test_assay_swebench.py` | 268, 269, 286 |
| `test_assay_swebench_agent.py` | 282 |
| `test_assay_swebench_harness_binding.py`, `test_per_cell_timeout.py` | 288 |
| `test_assay_swebench_host.py` | 283 |
| `test_assay_swebench_matrix.py` | 278 |
| `test_assay_swebench_suite.py`, `test_solve_and_grade_arm_and_suite.py` | 279 |
| `test_confirmatory_runner_exception_scope.py`, `test_log_projection_oracle_producer_failed.py` | 287 |
| `test_container_solve_and_grade_arm.py`, `test_container_solve_and_grade_arm_e2e.py` | 285 |
| `test_container_workspace_quoting.py` | 284 |
| `test_grade_producer.py` | 276 |
| `test_harness_events.py` | 268 |
| `test_image_pull_events.py` | no change. It reads the source of a script; see "To report" |
| `test_repo_clone_events.py` | 280 |
| `test_solve_and_grade_topology.py` | 277 |

No test goes without its assertions. Each card that joins or moves tests names where each one is: 262, 267, 268, 269, 274, 275, 277, 278, 279, 286 and 287.

## Records

No committed record changes. The bodies of the repair keep their qualified names, and cards 271 to 274 compare a fresh run with `solver/records/ci_mode.record`.

## Tests named for the close

They need Docker, the network and the extra `swebench`, and stay:

- `test_assay_swebench_harness_binding.py`: the two that run the harness, and the one of its constants (card 288)
- `test_container_solve_and_grade_arm_e2e.py` (card 285)

```
SWEBENCH_HARNESS_ENABLE=1 uv run --locked --extra dev --extra swebench --python 3.12 pytest research/tests/swebench/test_assay_swebench_harness_binding.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py
```

## Cross-package

Files outside the group that a card changes: `research/scripts/flask_solve.py` and `solve_instance.py`, one name, by the command of 274; `pyproject.toml` (289).

For the groups beside and after:

- **`research-assay`**, card 250 narrows `"research/**"` in `pyproject.toml` and leaves two lines for this group's files, which card 289 quotes and takes out.
- **`research-assay`** imports no error of this group. Its one error goes to `research/assay/exceptions.py` in its card 221, by the same rule.
- **`research-assay`**, card 246 rewrites the confirmatory script. It calls this group's functions as these cards leave them, and keeps the words that `test_image_pull_events.py`, `test_per_cell_timeout.py` and `test_confirmatory_runner_exception_scope.py` look for. Its `_emit_stderr_event` writes the line `BoundaryEvents` writes. The card runs before 263 makes the class, so the two stand side by side.
- **`closing`.** `docs/swebench/attaching-a-topology-to-swebench.md` imports `substrate.assay`, which is gone since the research code left the library. `pyproject.toml` turns a warning of `swebench_solver_topology_with_test_selection` into an error (lines 115 to 123 today); no code of the repository has had that function for some time, and the comment counts tests that are gone.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| The names of the four classes | those of the functions without the word `topology` | cards 164, 166 and 172: `BestOfN`, `CodingFlow`, `CodeReview` |
| Where helpers of several modules go | `research/swebench/utils.py` | rule 7 gives the name and the place. `research-assay` does the same for the scripts, in its card 239 |
| Where fixtures of several tests go | `research/tests/conftest.py` | pytest, "conftest.py: sharing fixtures across multiple files" |
| The instance of the dataset, a mapping that every module reads | stays a mapping | it enters in the scripts, which are not this group's, and they read it by its keys. `Case.ground_truth` is declared in `research/assay/` |
| `PreparedPayload` | stays a `TypedDict` | `Case.payload` is a dict in `research/assay/`, and the sidecar of cases is written from its keys |
| `@dataclass` on `ApplyResult` and `_Block` | stay | direction 27: the ones that stand come out after all the passes |
| Names of private steps and of tests | chosen by the cards | a name inside a part is left to the writer |

## To report

- **A failed edit counts as done when the file's path holds the word `applied`.** The container agent looks for that word in the note of an edit, and the note names the path. So a failed edit of `src/applied.py` opens the file and sets the count of reads since the last edit to 0, where a failed edit of another file does neither. Card 282 keeps this as it is today, and a test shows it.
- **Four texts of a refusal.** `host.py` and `container_agent.py` refuse a leaking instance with a `ValueError` and their own words, `matrix.py` and `assemble.py` with `FirewallViolationError`. The words reach the record and the class of the report's reason, so the cards keep both.
- **`timeout_for_instance` never finds `scikit-learn/scikit-learn`.** It takes the name of the repository up to the first hyphen, as today. The table gives that repository 3600 seconds, which is the default, so nothing differs.
- **Two tests read the source of the confirmatory script** and ask for words in it. The script imports `datasets` at its top, which is not installed where the tests run, so it cannot be called there.
- **`repro_k` is taken and changes nothing**, as before. The usage of the script says so.

## How it was read, and the probes

The 58 files were read whole with Read, and so were the standard and its template, the runbook, the directions, the plan, the checklist, both forms, `CHUNKS.md`, the decks of `core-and-models`, `tools`, `testing-and-commands` and `example-topologies`, and `sdd-kit-3/` without `_prior-2026-10-29/`. Of the earlier cards, read whole: 013, 014, 162, 163, 164, 166, 168, 171 and 178, which are those that change a file of this group or a setting it quotes, and 227, 246 and 250 of `research-assay`. Of its 223, 226, 228, 229, 239, 241 to 243 and 248, the lines that name this group's modules were read. Read whole with `cat`: `pyproject.toml`, `research/assay/suite.py`, `oracle.py` and `run.py`, `assay_format.py`, the confirmatory script, and the two scripts of the records. Of 161 and 184 only their rows in the deck and the files they change were read.

Probes, all in the scratch folder `swebench/`. Scripts lifted the cards' code blocks there and changed no card. A loader gave today's packages the names the earlier cards leave.

- The final modules: ruff finds the three imports of an extra and nothing else, the format holds, and mypy takes the 24 files in strict mode.
- The tests of the group on those modules: 259 passed, and the four that need Docker or the extra were skipped.
- The old loop of the container agent and the new one, given the same 2,000 runs of random replies, send the same prompts, leave the same files and run the same commands. In 210 of the runs an edit of a path that holds `applied` fails.
- The test of the empty patch passes with stand-ins for Docker and both packages and a dataset that cannot be loaded.
- No file of the group holds more abbreviated names than `scripts/baselines/names.json` of substrate-ui allows it, before card 290 and after it.
- 105 of today's tests, unchanged, pass on the new modules.
- Old and new code agree on 1,518 inputs: the arms and parameters of each mode, the reasons of an error, the firewall over every form of a test's id, the grades of each oracle, and 60 random edits on real checkouts, file for file.
- The repair, run on the new class, gives its committed record with no divergence.
- The pieces of text that a card quotes to replace were looked up and followed on scratch copies of the twelve files they stand in. Each stands once. This found an old block in card 287 that ended inside a line.
- The content assertions that `grep` can answer were run on the lifted files, as the last card leaves them. This found one in card 283 that matched a test's name.

- Card 290 was followed on the lifted files after the others: the same tests pass, mypy finds nothing, and `exceptions.py` alone defines an error.

No card was applied to the repository. Not run: the commands of the cards themselves, each state between two cards, card 289, and everything that needs Docker, the network or a model.

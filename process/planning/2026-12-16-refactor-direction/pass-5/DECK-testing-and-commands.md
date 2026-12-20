# Deck: testing-and-commands, cards 111–137 with 116 and 134 replaced by 1124–1127

The group is the 48 files `CHUNKS.md` lists under "testing-and-commands", all in substrate. The cards are written against substrate `5df23986`, whose source is that of `de6c351f` for these files, and quote each file as cards 001 to 085 leave it. substrate-ui was read at `c8944615`. Cards 138–160 are unused.

Cards 111–115, 1124, 1125, 117–133, 1126, 1127 and 135–136 are committed in substrate, and 137 in substrate-ui. They run after 085 in that order. Cards 116 and 134 are superseded under E5; `DECK-recut-116.md` and `DECK-recut-134.md` hold the recuts and independent reviews.

## Concerns

From the plan, pass 5, the form, "What pass 5 changes", and `CHUNKS.md`:

1. `testing_support/` and `conformance/` to `substrate_testing`, with `conformance/` inside it, with every setting that names them and re-exports at the paths substrate-ui imports. `calculator.py` does not go with them.
2. `cli/` to `substrate_command_line`, the same; the command, `python -m substrate`, every verb, option, exit code and text stay.
3. No import on the path of `substrate_command_line.interpreter` reaches pytest.
4. `substrate run --topology-module` makes the package of a module importable, and runs the examples by name.
5. Rules 11 to 21 for each module, rule 21 for each test, and the ruff ignores of these folders out.

## Searches

Run from the root of each repository.

### S1. The three packages in substrate

`git grep -nE 'substrate[./](cli|conformance|testing_support)' -- ':(exclude)process'`.

- `substrate.cli`: `pyproject.toml` 66, 223, 290, 341, 349, 356, 370; `research/assay/coding.py:13`; `scripts/check_string_loads.sh` 2, 10, 16, 19; `src/substrate/__main__.py:5`; the fourteen files of `tests/cli/`; `tests/examples/test_examples_as_commands.py`; `tests/support/python_home.py`; `test_code_review_quorum.py` and `test_coding_gate_python_home.py` of `tests/topologies/`.
- `substrate.conformance`: `pyproject.toml` 167, 224, 288, 334, 341; `cli/conformance.py` 12, 13; `tests/conformance/`; `tests/producer/test_composition.py:321`.
- `substrate.testing_support`: `pyproject.toml` 171, 224, 289, 342; 34 test files, in `tests/cli/`, `tests/examples/`, `tests/models/`, `tests/route/`, `tests/runtime/`, `tests/tools/` and `tests/topologies/`.
- In words only: `docs/specs/`, `docs/cradle-x-substrate/`, `RUNBOOK-2026-12-19-substrate-r7.md` 33 and 42.

`git grep -n 'tests/conformance'` adds `CONTRIBUTING.md:48` and line 92 of the same runbook, two commands, which card 112 corrects. `git grep -n 'import cli'` adds `tests/cli/test_main_module.py:55`.

### S2. What substrate-ui imports

`git grep -hoE '^ *(from|import) substrate\.(cli|conformance|testing_support)[A-Za-z_.]*( import .*)?' -- '*.py'`, without `_deprecated/`, `runs/` and `process/`. Of `cli/`, `interpreter` alone, three times. Of `testing_support/`, all twelve modules; `calculator` 23 times and `responders` 23 times. Nothing of `conformance/`. Every name imported is in the `__all__` of the old path the cards write.

### S3. The codes

`ruff check --isolated` with the 30 codes of the standard, over the three packages, `__main__.py` and the two test folders. 62 findings, 16 of them `INP001`, which does not apply to tests.

```
conformance/performance.py      34, 43                                     ANN401   card 1125
conformance/record_checks.py    50, 101, 186, 189, 189                     ANN401   card 1124
conformance/run_checks.py       50, 64, 68, 116, 181, 285                  ANN401   card 115
testing_support/assertions.py   26, 26, 33, 33, 39, 47, 47                 ANN401   card 118
testing_support/responders.py   12, 25, 38                                 ANN401   card 121
testing_support/runtime_faults.py          17, 40                          SLF001   card 122
testing_support/tool_argument_tables.py    20                              ANN401   card 120
testing_support/tool_arguments.py          25, 25, 37, 37, 54, 61, 79      ANN401   card 119
tests/cli/test_command_line.py             107, 146, 267, 336              PLC0415  cards 127, 129, 132
tests/cli/test_main_module.py              53, 55                          PLC0415  card 1127
tests/cli/test_python_home.py              13                              PLC0415  card 135
tests/cli/test_utils.py                    87, 87                          FBT001   card 136
tests/conformance/test_conformance.py      31, 32, 52, 53                  PLC0415  card 124
```

`cli/` and `__main__.py` have none.

### Found by reading

| Where, at `de6c351f` | What | Card |
| --- | --- | --- |
| `run_checks.py`, `record_checks.py` | each check writes its number and its name two to five times | 114, 115, 1124 |
| `report.py:61–71`, `cli/conformance.py:17` | check 15 is named in three places, twice by its number | 117 |
| `run_checks.py:116`, `record_checks.py:50` | one body that doubles a count, written twice | 115, 1124 |
| `run_checks.py:46` | `FailReason` is declared and not used, and the input it describes is a dict | 115 |
| `record_checks.py:160` | finds the open segment by a pattern, where `hot_segment` finds it | 1124 |
| `assertions.py:26–36` | the search for an event is written twice | 118 |
| `assertions.py:73–89` | `pin_frames` sorts, writes, reads and compares | 118 |
| `tool_arguments.py:25–46` | one walk through a value, written twice | 119 |
| `tool_arguments.py:86–124` | ten bare `assert`s in an installed module | 119 |
| `responders.py` | the usage of an answer is written three times | 121 |
| `runtime_faults.py:12`, `time_budget.py:12` | the deprecated path of `Runtime` | 122 |
| `test_command_line.py` | 27 tests, of eight verbs and of the group, in one file | 125–132 |
| `test_failure_surfacing.py` | nine tests of three verbs | 126, 129, 133 |
| `test_main_module.py:62` | replaces a private function by its name in a string, which `SLF001` does not see | 1127, after replacement coverage in 1126 |
| `test_conformance.py` | runs the suite four times, and puts `replay` back by hand | 124 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 111 | the-calculator-comes-from-the-tools | retarget | two tests | 061, 077, 079 |
| 112 | the-test-helpers-and-the-conformance-suite-are-a-package | move | both folders, their tests, their importers, `pyproject.toml`; a line of the form's tree | 011, 012, 014, 061, 075, 076–080, 082–085, 111 |
| 113 | the-command-line-is-a-package | move | the folder, its tests, its importers, `pyproject.toml`, `check_string_loads.sh`; a line of the form's tree | 011, 012, 112 |
| 114 | a-check-says-its-number-and-name-once | add | `conformance/result.py`, its test | 112 |
| 115 | the-checks-of-a-run-are-built-from-shared-parts | finish | `run_checks.py` | 112, 114 |
| 1124 | the-record-checks-use-shared-parts | finish | `record_checks.py` | 112, 114, 115 |
| 1125 | the-performance-probe-names-its-inputs | finish | `performance.py` | 112, 114, 115, 1124 |
| 117 | the-report-reads-the-name-of-the-skipped-check | finish | `report.py`, the command `conformance.py` | 113, 1124, 1125 |
| 118 | an-assertion-over-a-record-names-its-steps | finish | `assertions.py`, its test | 112 |
| 119 | a-checked-call-says-what-differs | finish | `tool_arguments.py`, its test | 112, 064, 070, 076–080, 083–085 |
| 120 | two-small-helpers-say-what-they-take | finish | `tool_argument_tables.py`, `background_task_start.py` | 112, 066 |
| 121 | a-stand-ins-answer-is-measured-in-one-place | finish | `responders.py`, its test | 112 |
| 122 | a-fault-is-put-in-through-public-names | finish | `runtime_faults.py`, `time_budget.py` | 112 |
| 123 | the-codes-are-on-for-the-testing-package | finish | `pyproject.toml` | 113, 115, 1124, 1125, 117–122 |
| 124 | the-suite-runs-once-for-its-tests | finish | `test_conformance.py` of the suite | 112, 115, 1124, 1125, 117 |
| 125 | validate-is-tested-in-its-own-file | finish | `test_validate.py`, `test_command_line.py` | 113 |
| 126 | run-is-tested-in-its-own-file | finish | `test_run.py`, `test_command_line.py` | 113, 125 |
| 127 | resume-is-tested-in-its-own-file | finish | `test_resume.py`, `test_command_line.py` | 113, 126 |
| 128 | tail-is-tested-in-its-own-file | finish | `test_tail.py`, `test_command_line.py` | 113, 127 |
| 129 | inspect-is-tested-in-its-own-file | finish | `test_inspect.py`, `test_command_line.py` | 113, 128 |
| 130 | replay-is-tested-in-its-own-file | finish | `test_replay.py`, `test_command_line.py` | 113, 129 |
| 131 | the-conformance-command-is-tested-in-its-own-file | add | a new test, `test_command_line.py` | 117, 130 |
| 132 | stats-is-tested-in-its-own-file | add | a new test, `test_command_line.py` | 131 |
| 133 | narrate-is-tested-in-its-own-file | move | `test_failure_surfacing.py` to `test_narrate.py` | 118, 126, 129 |
| 1126 | install-is-tested-through-the-installed-command | finish | `test_install.py` | 113, 133 |
| 1127 | the-module-command-is-tested-with-a-real-record | finish | `test_main_module.py` | 113, 1126 |
| 135 | the-python-home-is-tested-case-by-case | finish | two tests | 113 |
| 136 | a-followed-run-is-tested-with-and-without-its-lifecycle | finish | `test_utils.py` | 113 |
| 137 | the-apps-baselines-follow-the-files-that-moved | finish | two baselines of substrate-ui | every card before it |

`pyproject.toml` is changed by 112, 113 and 123, and `test_command_line.py` by 125 to 132, each in that order.

## Coverage of the 48 files

| File | Card after 112 or 113 |
| --- | --- |
| `cli/conformance.py` | 117 |
| `cli/__init__.py` | its two relative imports, in 113 |
| `cli/`, the other eleven | no change. Pass 4 brought them to the rules; they were read again and break none |
| `conformance/__init__.py` | no change |
| `conformance/performance.py` | 1125 |
| `conformance/record_checks.py` | 1124 |
| `conformance/report.py` | 117 |
| `conformance/result.py` | 114 |
| `conformance/run_checks.py` | 115 |
| `testing_support/__init__.py` | its list, in 112 |
| `testing_support/assertions.py` | 118 |
| `testing_support/background_task_start.py`, `tool_argument_tables.py` | 120 |
| `testing_support/calculator.py` | stays at the old path, in 112, and goes in `closing` |
| `testing_support/claude_harness_lines.py`, `claude_token_texts.py`, `exception_repr_sites.py`, `harness_stream_replay.py` | no change. They hold texts, one loop and one constructor call, and break no rule |
| `testing_support/responders.py` | 121 |
| `testing_support/runtime_faults.py`, `time_budget.py` | 122 |
| `testing_support/tool_arguments.py` | 119 |
| `tests/cli/test_command_line.py` | 125–132 |
| `tests/cli/test_damaged_record.py`, `test_python_home.py` | 135 |
| `tests/cli/test_failure_surfacing.py` | 126, 129, 133 |
| `tests/cli/test_inspect.py` | 129 |
| `tests/cli/test_install.py` | 1126 |
| `tests/cli/test_main_module.py` | 1127 |
| `tests/cli/test_replay.py` | 130 |
| `tests/cli/test_resume.py` | 127 |
| `tests/cli/test_run.py` | 126 |
| `tests/cli/test_tail.py` | 128 |
| `tests/cli/test_utils.py` | 136 |
| `tests/cli/test_validate.py` | 125 |
| `tests/cli/test_version.py` | no change |
| `tests/conformance/test_conformance.py` | 124 |
| `tests/conformance/test_performance.py` | no change |

`src/substrate/__main__.py` is listed under `core-and-models`, whose deck leaves it to this group; its import changes in 113.

No test goes without its assertions: each card that moves or joins tests names where each one is.

## What `closing` removes

Once the group `app-imports` has moved substrate-ui:

- `src/substrate/testing_support/`: `__init__.py` and the twelve modules its face lists
- `src/substrate/cli/`: `__init__.py`, `interpreter.py`
- in `pyproject.toml`, `"substrate.testing_support"` and `"substrate.cli"` from the `forbidden_modules` of the second contract; `"substrate.testing_support"` from "production code imports no test support"; and from the contract "the packages beside the core …" the lines `substrate.cli.* -> substrate_command_line.*`, `substrate.testing_support.* -> substrate_testing.*` and `substrate.testing_support.calculator -> substrate_tools.calculator`. The line `substrate.__main__ -> substrate_command_line` stays
- in the form's tree, the lines `cli/` and `testing_support/`, and in `tests/test_structure.py` the same two names of `OUTSIDE_LIBRARY`

## Cross-package

Files outside the group that a card changes:

- 111: two tests of `tests/topologies/tool_loop/` (`example-topologies`).
- 112 and 113: every importer S1 lists, by the commands of the cards; `CONTRIBUTING.md` and the runbook; `tests/test_structure.py`, one line; `scripts/check_string_loads.sh`.
- 137: two baselines of substrate-ui.

For the groups that follow:

- **`example-topologies`** finds the first layer of the contract "the packages beside the core …" as `"examples | substrate_command_line"`, and the contract "examples do not import CLI" with the new name.
- **`app-imports`**, in `.importlinter` of substrate-ui: `substrate.cli.utils` (line 53) names a module that is gone after 113. import-linter does not say so: it skips a forbidden module it cannot find, as long as its package is one of the roots. The line must become `substrate_command_line.utils`, with `substrate_command_line` among the `root_packages`. `substrate.cli` (74) and `substrate.testing_support` (78) still name the old paths, and become `substrate_command_line` and `substrate_testing` there, as the form asks.
- **`app-imports`** also meets `scripts/gen_ci_records.py:19` and `gen_parked_session_record.py:47`, which take the calculator from `substrate.testing_support`. A command that only changes the name of the package breaks them and 21 tests: its home is `substrate_tools.calculator`.
- **`app-scripts`**: `fetch-python-runtime.sh` 215 and 241 pass over a module named `testing_support`, because it needs pytest. In `substrate_testing` only `runtime_faults` does.
- **`substrate-tests-and-scripts`**: `tests/runtime/test_errors_name_the_value.py:91` asks whether `runtime/execution.py` and `topology/definition.py` write a repr. Since pass 3 both hold re-exports, and the code is in `topology/runtime.py` and `topology/topology.py`. `tests/producer/test_composition.py:321` imports the conformance topology inside a test.
- **`closing`** brings up to date what describes the packages in words: lines 33 and 42 of the runbook, and the rows of `process/WORKING_AGREEMENT.md` for the command line, the suite and the test helpers.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| `conformance/` and `testing_support/` move in one card or in two | one | the structure test compares `substrate_testing` with one tree, which holds both; the brief: a package is made whole in one card |
| Where the calculator's old path comes from | `testing_support/calculator.py` stays where it is | it is a re-export already; substrate-ui imports it 23 times |
| The contract "production code imports no test support", now that the suite is in the testing package | it names the eleven helpers one by one, and the suite is one of its sources | the command line imports the suite; the form, "What each may import" |
| Where the parts of two conformance modules stand | in `run_checks.py`, which `record_checks.py` reads already | the form's tree gives the folder no `utils.py` |
| How a check names itself | a class, `Check`, with an explicit constructor, read-only number and name, and a method for each verdict | rules 15 and 16; E5 correction of card 114 on 2026-12-20; no new `@dataclass` |
| How a fault is put into a run | by `ProducerSupervisor.start` and `restore_run` | rule 15, `SLF001`; both are public and do what the two private methods were patched for |
| Where the tests of one verb stand | one file for each verb | rule 10; seven verbs had a file already |
| Names of private functions and of new test files | chosen by the cards | a name inside a part is left to the writer |

## To report

- **Check 11's cascade ends by accident.** Its Trigger starts the doubling Producer for that Producer's own events. The run stops when the number is too large to record, after 158 Producers. The cards keep it so, because the suite's behavior is to stay.
- **Card 137 also changes lines of other groups' files.** The app's gate on names fails for any file of substrate that moved, so it cannot pass on this group's five lines alone. `private_imports.json:16` names the Ollama adapter that card 014 moves.
- **Between 014 and 137 the app's commit hook fails** on its gates for names and private imports. No card commits in substrate-ui in between; the electron and window groups, which start at once, do. They pass only in a worktree whose sibling `substrate` is the one before 014.

## How it was read, and the probes

Every file of the group was read whole with Read, and so were `pyproject.toml`, `tests/test_structure.py` and `topology/runtime.py`. Read whole with `cat`: cards 004, 006, 010 to 014, 020, 061, 063 and 075 to 085; `producer/supervisor.py`, `start.py`, `producer.py`, `run_start.py`, `conftest.py`, `tests/conftest.py`, the commit hook, `check_string_loads.sh` and the helpers of `tests/support/` these tests use. Read in part: cards 005 and 073; cards 064 and 070, their edits; and the files of substrate-ui. Of cards 001 to 003, 007 to 009, 015 to 019, 021 to 028, 062, 065 to 069, 071, 072 and 074, only their rows in the decks were read; no card here quotes a line they change.

Probes, in the scratch folder `testing-and-commands/`. Scripts lifted the cards' code blocks into modules there and changed no card. Where a package does not exist yet, its name was replaced by today's path.

- The rewritten suite prints the same seventeen lines, status and detail, as the suite at `5df23986`, without its throughput probe; mypy takes it, with the helpers of 118 to 122, in strict mode.
- The tests of 114, 118, 119 and 121 pass on the rewritten modules, and so do the two tests of `runtime_faults`.
- Every test of cards 124 to 136 passes on today's command line, with the suite's own tests on the rewritten suite.
- ruff takes every whole module and every state of `test_command_line.py`, one after each of cards 125 to 131.
- The edits of `pyproject.toml` were followed from card 006 to card 123 on a copy of that one file: each quoted text is found as often as its card says, and the result parses.

No card was applied to any copy of the tree. The moves of 112 and 113, their import contracts, and card 137 have not been run.

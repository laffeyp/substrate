# Deck: command line, cards 041–055

The group is the 19 files `CHUNKS.md` lists: 13 modules in `src/substrate/cli/`, `src/substrate/__main__.py`, and 5 test files in `tests/cli/`. `git ls-files` over the three paths gives the same 19; the writer's brief said 18. The cards are written against `9e291616`. No earlier card of this pass changes a file of the group: `pass-4/cards/` was empty when the inventory was made. Cards 056–080 are unused.

## Concerns

From pass 4 of the plan, the parts that fall in these files:

- "Pass 4 does the same for the examples and the command line": rules 11, 13, 14, 15, 18, 19 and 20. "Code there that nothing calls is used or deleted."
- The gate: `ANN401`, `SLF001` and `FBT001` are on for the command line and find nothing.
- "The CLI's place": `python -m` runs an example, and the verbs read the records it produces. This answers comment 16, which stands in `cli/__init__.py`.
- Pass 3 left the command line on two deprecated forms: `Runtime.run` and the external event of `Runtime.resume`.

## Searches

Run at `9e291616` from the root of the substrate worktree.

### S1. The codes the pass turns on

`uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select <every code of python-form.md, "Tooling"> --output-format concise src/substrate/cli src/substrate/__main__.py tests/cli`: 43 findings, 31 of them in `src/`.

| File | Findings |
| --- | --- |
| `conformance.py` | `FBT001` line 23 |
| `inspect.py` | `FBT001` lines 39, 40 |
| `narrate.py` | `FBT001` line 31, twice |
| `resume.py` | `ANN401` line 32 three times, line 33; `FBT001` line 32 twice, lines 64, 65 |
| `run.py` | `ANN401` line 46 twice, line 47; `FBT001` line 46 twice, lines 74–79 |
| `tail.py` | `FBT001` lines 45, 46 |
| `utils.py` | `ANN401` line 36, line 87 twice; `FBT001` line 87 twice |

`SLF001` finds nothing. The 12 findings in `tests/cli/` are `INP001` and `PLC0415`, which do not apply to tests (`python-form.md`, "Tooling"; `pyproject.toml`, per-file ignores).

### S2. Deprecated forms, the cycle, and the directives

`git grep -nP '\bAny\b|: bool\b|Runtime|runtime\.execution|\.get\(|except |from \. import main|noqa|type: ignore|lambda' 9e291616 -- src/substrate/cli src/substrate/__main__.py`. Beside the lines of S1 it gives:

- `Runtime` from `substrate.runtime.execution`, the old path: `resume.py:15,95`, `run.py:18,100`.
- `from . import main` in all ten commands, and the import of the ten at the bottom of `cli/__init__.py:46`, under `noqa: E402, F401`.
- `noqa: BLE001` at `validate.py:36`; `type: ignore` at `replay.py:36`.
- `.get(` on a frame: `inspect.py:87`, `run.py:38`, `tail.py:52–61,78`, `utils.py:66–75,96`.
- An error caught and dropped: `install.py:23`, `utils.py:112`.

### S3. Users of the package

`git grep -nE 'substrate[./]cli|substrate import cli|tests[./]cli|cli/(utils|run|...)'` over both repositories, outside `process/`, `runs/` and `_deprecated/`. Outside the group: `substrate.cli.interpreter` in `research/assay/coding.py:13`, `tests/support/python_home.py:9`, `tests/topologies/coding_flow/test_coding_gate_python_home.py:12`, and in substrate-ui `daemon/app_state.py:18`, `substrate_boundary.py:38`, `tests/test_language_in_child_722.py:37`; `main` and `EXIT_OK` in `tests/examples/test_examples_through_the_command_line.py:15` and `tests/examples/test_topology_pressure.py:13–14`. All of these names and paths stay.

`git grep -nP` for `_load_attr`, `_producer_label`, `_format_event_line`, `_drive_maybe_tailing` and `_failure_summary` over both repositories finds only `src/substrate/cli/`.

### S4. Found by reading

| Where | What | Rule | Card |
| --- | --- | --- | --- |
| `run.py:94–112`, `resume.py:90–110` | the same four `except` blocks, the same table of statuses, the same three options, written twice | 12 | 043, 045, 046 |
| `utils.py:36` | one function finds a file, loads it and reads an attribute | 14 | 041 |
| `utils.py:43` | a file named twice in one command is loaded twice and gives two classes of one name | 11 | 041 |
| `utils.py:87` | a boolean decides whether the function follows the run at all; two tasks, one cancelled and its cancellation dropped | 14, 20 | 043, 054 |
| names imported across modules with an underscore: `_err`, `_load_attr`, `_producer_label`, `_format_event_line`, `_drive_maybe_tailing` | not internal | 2 | 041–043, 054 |
| `inspect.py:33–91` | five queries in one function; the same `except` twice; `--between 5 2` ends in a traceback, because `decisions_between` raises where nothing catches | 14, 19 | 049 |
| `tail.py:51–72` | two closures over the options | 14 | 048 |
| `narrate.py:31–80` | a summary and a story in one function | 14 | 051 |
| `replay.py:21–54` | five outcomes printed in one function; the levels written out beside `ReplayLevel` | 14, 16 | 050 |
| `conformance.py:33–61` | labels keyed by words, `/17` written out beside the report's own count | 14, 16 | 052 |
| `install.py:45–90` | four steps in one function; the environment read inside the logic | 14, 18 | 053 |
| `cli/__init__.py:18–22` | the version worked out again, as in `substrate/__init__.py` | 12 | 055 |
| `cli/__init__.py:5–6` | comment 16 | — | 055 |
| help texts of eight commands | cite "Wave 14", "F-CLI-1", "§6.4" to a reader who has no spec | 17 | 045–052 |

Instances: 31 by the tool (S1), the five groups of S2, and the 14 rows above. Each module's card mends every instance in that module.

## The cards

| Card | Slug | Kind | Files | After |
| --- | --- | --- | --- | --- |
| 041 | a-command-loads-a-topology-once | add | `cli/utils.py`, new `tests/cli/test_utils.py` | — |
| 042 | an-event-line-reads-an-event | add | `cli/utils.py`, `tests/cli/test_utils.py` | 041 |
| 043 | how-a-command-drives-a-run | add | `cli/utils.py`, `tests/cli/test_utils.py` | 042 |
| 044 | the-group-registers-its-commands | add | `cli/__init__.py` | — |
| 045 | the-run-command-runs-the-topology | finish | `cli/run.py`, new `tests/cli/test_run.py` | 043, 044 |
| 046 | the-resume-command-starts-a-producer | finish | `cli/resume.py`, new `tests/cli/test_resume.py` | 041, 043, 044 |
| 047 | validate-catches-what-a-topology-raises | finish | `cli/validate.py`, new `tests/cli/test_validate.py` | 043, 044 |
| 048 | tail-filters-events | finish | `cli/tail.py`, new `tests/cli/test_tail.py` | 042, 044 |
| 049 | each-inspect-query-is-a-function | finish | `cli/inspect.py`, new `tests/cli/test_inspect.py` | 042, 043, 044 |
| 050 | replay-reports-one-verdict | finish | `cli/replay.py`, new `tests/cli/test_replay.py` | 043, 044 |
| 051 | narrate-tells-or-sums-up | finish | `cli/narrate.py` | 043, 044 |
| 052 | finish-stats-and-conformance | finish | `cli/stats.py`, `cli/conformance.py` | 043, 044 |
| 053 | install-in-named-steps | finish | `cli/install.py`, new `tests/cli/test_install.py` | 044 |
| 054 | the-old-helpers-go | remove | `cli/utils.py` | 045–052 |
| 055 | the-command-says-what-it-is-for | finish | `cli/__init__.py`, new `tests/cli/test_version.py` | 045–053 |

They run in the order of their numbers. Cards 045 to 053 touch no file in common and may run side by side once 043 and 044 are built.

`cli/utils.py` has four cards and `cli/__init__.py` two, where B2 asks for one. Ten modules call the first and are registered by the second, and a card changes at most two files (C3), so the new names stand beside the old ones until the last caller has moved (B3, a chain).

## Files

| File | Cards |
| --- | --- |
| `src/substrate/__main__.py` | none: one import and one call; a package's `__main__.py` carries no `if __name__` guard (docs.python.org, `__main__`) |
| `src/substrate/cli/__init__.py` | 044, 055 |
| `src/substrate/cli/conformance.py` | 052 |
| `src/substrate/cli/inspect.py` | 049 |
| `src/substrate/cli/install.py` | 053 |
| `src/substrate/cli/interpreter.py` | none: no finding; substrate-ui imports its two functions, and the path stays |
| `src/substrate/cli/narrate.py` | 051 |
| `src/substrate/cli/replay.py` | 050 |
| `src/substrate/cli/resume.py` | 046 |
| `src/substrate/cli/run.py` | 045 |
| `src/substrate/cli/stats.py` | 052 |
| `src/substrate/cli/tail.py` | 048 |
| `src/substrate/cli/utils.py` | 041, 042, 043, 054 |
| `src/substrate/cli/validate.py` | 047 |
| `tests/cli/test_command_line.py` | none: every behavior it checks stays; its topologies in the old forms cover those forms until pass 6 |
| `tests/cli/test_damaged_record.py` | none: the line of error for a damaged record stays |
| `tests/cli/test_failure_surfacing.py` | none: the warning, `--strict` and the summary stay |
| `tests/cli/test_main_module.py` | none: `_installed_script`, which it replaces, keeps its name |
| `tests/cli/test_python_home.py` | none: `interpreter.py` does not change |

The plan gives rule 21 for the standing tests, and the codes set aside for `tests/`, to pass 5. The new test files are written to rule 21 now. No test is removed or skipped.

## Gaps in the plan, filled

| Gap | Filled with | Ground |
| --- | --- | --- |
| The plan does not say how `substrate resume` reaches the new form | the function that `--input` names may return an `Initial`, which goes to `Topology.resume`; a function that returns an event works until pass 6 | direction: comment 11, an outside event comes from a Producer; plan, "Parallel change for public names that change" |
| With an `Initial`, a module loaded twice breaks the run | a path is loaded once in a process | a probe: with two loads the run records `substrate.ProducerEmittedInvalidEvent` and stays paused; with one it finalises |
| The plan names no home for what `run` and `resume` share | `cli/utils.py`, which the form lists | rule 7: a helper that several modules of a package call is in its `utils.py` |
| The commands and their group import each other | each command is a `click.command`, and the group is declared with its `commands` | rule 9; click's documentation, `Group(name, commands)` and `Group.add_command` |
| How a followed run is owned | one task, created, waited for and cancelled by `follow_run`; no `TaskGroup` | rule 20, "waits for it or cancels it"; `asyncio.TaskGroup` raises an `ExceptionGroup`, and the exit code is chosen by the class of the error |
| Help texts cite specs and waves | plain sentences; what a command prints for a record stays, word for word | comment 16, "a much better more legible version of itself" |

## What changes for someone who uses the command

- `resume --input` also takes a function that returns an `Initial`.
- An attribute that is no `Topology` gives one `[config]` or `[FAIL]` line and exit 64; `run` and `resume` gave a traceback.
- `inspect --between 5 2` gives one `[config]` line and exit 64, not a traceback.
- `run` without `--topology-module` also prints a record root, as its help says.
- `tail` without `--follow`, when interrupted, exits 130, not 1.
- An error with a cause is printed with its cause (`describe_error`), by `run`, `resume` and `validate`. Where the message already names the cause, the line names it twice.
- `validate` no longer hides an error that is not a refusal.

## Cross-package

- **`closing`**, as `CHUNKS.md` has it: the ignore of `src/substrate/cli/**` leaves `pyproject.toml`. After card 055 nothing in the folder needs it.
- **`closing`**: substrate-ui's `scripts/baselines/names.json` and `private_imports.json` hold counts for these files. The counts fall; no count rises, so the checks pass before they are brought up to date.
- **`closing`**: `process/WORKING_AGREEMENT.md`, the row of the CLI, names eight commands of ten: `narrate` and `install` are missing.
- **`references`**: `docs/walkthroughs/README.md:102–104` says that `substrate resume` "injects an `OperatorOverride`". Card 046 gives the form that starts a Producer for it.
- **Pass 6** takes out the deprecated half of `resume`: the last line of `_resume`, the import of `Runtime`, the words "or, in the deprecated form, an external event", and `test_cli_resume_continues_paused_run`.
- `cli/interpreter.py` is imported by substrate-ui and by `research/`; no card touches it.

## Left as it is

- `stats.py` writes out the place of a sidecar file, which `record/sidecar.py` also knows. `read_sidecar` takes a path, and that module is outside the group.
- `replay --diff` and `inspect --diff` print a difference in different words. Each keeps its own.
- `NarrationSummary` does not give the total of its four failures; `narrate.py` adds them up.

## Checks made

- Every file of the group was read in full. The cards were written from files printed whole with `cat`; afterwards the 12 existing files that a card changes were read again with the Read tool, with no line range, and the cards stood. The seven that no card changes were only printed.
- Probes, in the session's scratch folder: one topology resumed with its module loaded once and twice; a click command with keyword-only parameters, in a group given its commands; `asyncio` and `mypy` on the shape of `follow_run` and `exit_on_failure`; ruff and mypy on lines of the kind the commands need.
- A script read the cards and changed none. It found 25 of the 30 old blocks whole, in the tree or in one earlier card. The other five span text of the tree and of earlier cards, and were compared with both by eye. ruff finds nothing, in form or lint, in the new files and rewritten modules.
- When the cards were first written, none was applied to a copy of the tree, and mypy and their tests had not run.

## After the review

`reviewer-1.md`, findings 1, 2, 4, 5 and 6, and `reviewer-coverage.md`, B2:

| Finding | Card | Correction |
| --- | --- | --- |
| mypy fails from 044 to 052, because the commands are added at the level of the module | 044, 055 | the ten calls are in `_add_commands`, called once below it; 055's old block follows |
| an interrupted run does not print its last events | 043 | `follow_run` prints once more after the run's task has ended, and no longer before it returns; a test interrupts a run and compares what was printed with the record |
| `_read_frames` takes a boolean that switches its job | 048 | the function goes; the command chooses between `read_record` and `attach(root).follow` |
| two cards say the lines on stderr stay, and an error with a cause now prints it | 045, 046 | both cards say so, and 043 says where the change comes from |
| the test of 046 writes a Topology that pauses | 046 | it includes `pause_resume_topology` of `tests/support/pause_resume.py` and adds an input Producer for the event |

The cards were then laid on scratch copies of `27931d79`, one after another, as the supervisor asked:

- At each of the 15 states, 041 to 055: `mypy src/substrate` with a cold cache, `ruff format --check` and `ruff check` on the card's files, and `tests/cli`, `tests/test_structure.py` and `tests/examples/test_examples_through_the_command_line.py`. Every one exits 0: 271 tests pass at 041 and 301 at 055. The test that measures speed was left out of these runs, which went side by side, and passes at 055, run alone.
- The 20 content assertions of the cards pass, each at the state its card leaves.
- At 055, `lint-imports` keeps its 9 contracts, the comment check finds nothing, and `E402`, `ANN401`, `SLF001`, `FBT001`, `BLE001`, `S110` and `F401` find nothing in `src/substrate/cli/` and `__main__.py`.
- The new test of an interrupted run fails on the first form of `follow_run` and passed 25 times out of 25 on the corrected one. `substrate run --tail --verbose`, stopped six times with SIGINT, printed every event in its record and exited 130.

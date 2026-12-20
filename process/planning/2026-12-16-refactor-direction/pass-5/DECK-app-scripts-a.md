# Deck: app-scripts, writer a, cards 851–866

The group is the part of `app-scripts` that goes to `scripts/release/`, `scripts/development/` and `scripts/archive/`, with the two demo files and the moves of every script. `writer-app-scripts-b` has the bodies of `scripts/checks/` and of the rest of `scripts/generate/`, cards 876–887, 889–895 and 900. The cards are written against substrate-ui `c8944615` and quote each file as the earlier cards leave it. Cards 867–875 are unused, and no row is left unwritten.

851 runs first of the whole group, then 852. All are committed in substrate-ui but 853, which is committed in substrate.

## Concerns

1. Each script stands in the folder of its purpose, and everything that names it follows.
2. No source file has over 500 lines: `sync-kernel.sh` becomes a program in modules.
3. Nothing of these files uses a deprecated form of substrate, but for one `baseline`.
4. Rules 11 to 21, descriptions without history, and every code of the standard.
5. Every script keeps its options, its output and its exit codes.

## Searches

Run from the root of substrate-ui at `c8944615`.

**S1. The codes.** `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select <the codes> scripts demo_topologies.py gen_demo_records.py`, without `INP001`: 38 findings. In this writer's files:

```
gen_demo_records.py                 9 ANN401, 1 N806     857
demo_topologies.py                  5 ANN401             865
read_trace.py                       1 ANN401             855
assay_length_drift.py, _report.py   1 D400 each          858
language_crosscheck_textstat.py     1 SLF001             859
language_window_minimums.py         1 FBT001             861
```

The other findings are in `gen_kinds.py` and `gen_parked_session_record.py`, which are writer b's.

**S2. Deprecated forms.** `git grep -nE 'external=|Runtime\(|resume_event=|baseline=' -- scripts '*.py'`, read for these files: `assay_length_drift.py:88,90` (858); `gen_demo_records.py:150,178,200` (857); `gen_demo_records.py:71`, `baseline=`, which stays; `demo_topologies.py:80` (865).

**S3. History.** `git grep -nEi 'sprint|review #|lens audit|§|NOTE' -- scripts gen_demo_records.py`: `gen_demo_records.py` (857), the two assay files (858), the three language studies (859–861), `add_spdx_headers.py` (862), `release.sh`, `fetch-python-runtime.sh` (864), `sync-kernel.sh` (854).

**S4. Size.** `sync-kernel.sh` alone is over 500 lines (854).

**S5. What an installed app runs.** The main process, the server and the packer start no script of the repository. `sync-kernel.sh` is started by a person, and replaces only an app built from that checkout's own commit. The moves break no update.

### Found by running

| Where | What | Card |
| --- | --- | --- |
| `gen_demo_records.py`, `_demo_delegate` | took one argument where a tool is called with two. Both results of `demo_delegate` read `TypeError`, and the record led to no child | 857 |
| `assay_length_drift.py`, `language_drift_table.py`, `language_window_minimums.py`; `language_crosscheck_textstat.py` has the same imports | stop at `No module named 'topologies'`: the root is not on the path | 858–861 |
| `add_spdx_headers.py` | walks into `.venv` and stops at a file that is not UTF-8; without `--check` it would have written into installed packages | 862 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 851 | each-script-stands-in-the-folder-of-its-purpose | moves | every script but the two at the root; settings, hooks, tests | 1143–1145, 402–404, 414, 416, 419, 443, 446, 452, 453, 462, 463, 501–583, 601, 602, 691, 692, 821–823, 825, the cards of `backend` |
| 852 | the-demo-records-are-generated-with-the-rest | moves | `demo_topologies.py`, `gen_demo_records.py` | 413, 419, 851 |
| 853 | substrate-names-the-install-script-where-it-is | fold | three documents of substrate | 851 |
| 854 | an-update-of-the-app-is-a-program-in-modules | finish | `sync-kernel.sh`, `scripts/release/sync_kernel/`, its tests; one line of `smallest_test_set.ts` | 403, 601, 602, 691, 821, 851 |
| 855 | a-launch-is-read-then-ordered-then-listed | finish | `read_trace.py` and its test | 419, 691, 821, 851 |
| 856 | three-scripts-report-a-run-in-one-way | finish | the three `run_*.py`, `scripts/development/utils.py`, a new test | 164, 171, 172, 407, 411, 851 |
| 857 | each-demo-record-is-made-by-a-function | finish | `gen_demo_records.py` | 413, 419, 852 |
| 858 | the-length-assay-resumes-through-the-sessions-input | finish | `assay_length_drift.py`, `assay_length_drift_report.py` | 407, 419, 443, 447, 452, 453, 851 |
| 859 | the-textstat-comparison-reads-a-public-table | finish | `language_crosscheck_textstat.py`, `scripts/archive/utils.py`; by command one name in `measures.py` and its test | 554–557, 559, 851 |
| 860 | the-drift-table-measures-one-setting-at-a-time | finish | `language_drift_table.py` | 558, 851 |
| 861 | each-window-study-gives-a-text-and-a-minimum | finish | `language_window_minimums.py` | 554, 557, 559, 851, 859 |
| 862 | the-license-check-passes-over-the-environment | finish | `add_spdx_headers.py`, `check_layer_plan_rows.py` | 851, 852 |
| 863 | the-shape-check-says-what-it-takes | finish | `check_shape.py` | 419, 821, 823, 825, 851 |
| 864 | the-release-and-the-runtime-say-what-they-do-once | docstring | `release.sh`, `fetch-python-runtime.sh` | 402, 404, 691, 692, 821, 851 |
| 865 | the-demos-approval-comes-from-an-input-producer | finish | `demo_topologies.py` | 413, 419, 852, 857 |
| 866 | the-install-and-the-relaunch-say-what-they-do-once | docstring | `install-local-substrate.sh`, `relaunch.sh` | 381, 1145, 691, 851 |

`scripts/checks/baselines/names.json` is changed by 851, 852, 855, 856, 857, 858, 860, 861 and 865, each at the lines of its own files; `complexity_baseline.json` by 851, 852, 855 and 857; `tests/conftest.py` and `PY_SEARCH_ROOTS` in `smallest_test_set.ts` by 851 and 854, which name the same folders. All of them come before 876, which folds the entries.

## Coverage

| Files | Card |
| --- | --- |
| `sync-kernel.sh` | 854 |
| `release.sh`, `fetch-python-runtime.sh` | 864 |
| `install-local-substrate.sh`, `relaunch.sh` | 866 |
| `read_trace.py` | 855 |
| `run_best_of_n_verified.py`, `run_fanout_review.py`, `run_research_sweep.py` | 856 |
| `gen_demo_records.py` | 857 |
| `assay_length_drift.py`, `assay_length_drift_report.py` | 858 |
| `language_crosscheck_textstat.py`, `language_drift_table.py`, `language_window_minimums.py` | 859, 860, 861 |
| `add_spdx_headers.py`, `check_layer_plan_rows.py` | 862 |
| `check_shape.py` | 863 |
| `demo_topologies.py` | 865 |

The Python inside `install-local-substrate.sh` and `fetch-python-runtime.sh` stays where it is. Cards 1144 and 402 have just rewritten it, the tests cut the import gate out of the shell text, and neither file is near 500 lines.

## What differs

- **Paths.** A script prints its own new path in its usage, and `build_syllables_cmudict.py` writes it into a newly made table.
- **The package** holds `demo_topologies.py` at `scripts/generate/`, where it was at the root.
- **The demo files** come under two import contracts that did not read the root.
- **`KERNEL_SOURCE`**, as an update writes it, keeps the six fields the script writes and no other.
- **`demo_delegate`** holds two answers that name its children, where it held two errors. `RunStarted` of `demo_diff_a` and `demo_diff_b` names the new functions, and that of `demo_resumable` lists the input Producer in place of an event from outside.
- **The three `run_*` scripts** make the folder of a record after they print their first lines.
- **`language_window_minimums.py`** prints its sections once all are measured.
- **The two studies of the recorded replies** name the file that does not hold 300, where the comparison with textstat named the sum of both.
- **`assay_length_drift_report.py`** imports the assay, and so loads the session.
- **`add_spdx_headers.py`** passes over `.venv`.

Nothing else: options, defaults, text, files written, exit codes and environment variables are as today.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| The modules inside `scripts/release/sync_kernel/` | named by the card for what each does | a name inside a part is left to the writer |
| Whether `demo_topologies.py` stays packed, which nothing reads there | it stays | a refactor removes nothing from the app |
| How checks find scripts in folders | `scripts/*/*.py`, and four folders in `.coveragerc` | a code fact: coverage.py does not enter a folder without `__init__.py` |
| Where the three `run_*` scripts, and the two studies of the replies, keep what they share | `scripts/development/utils.py`, `scripts/archive/utils.py` | rule 7 |
| The public name of `_cmu` | `known_syllables` | rule 17; the comparison has to read the table |

## Cross-package

- **`writer-app-scripts-b`**: both demo files are carded here, and their card 888 is withdrawn. Their 876 folds the baseline entries, and their 900 turns the codes on, after every card here. No file here needs a lasting ignore in `ruff.toml`. One import of 854 stands in a function, with its `noqa: PLC0415` and the reason on its line: it needs `packaging`, which an earlier step of the same update installs.
- **`app-tests-daemon`**: `tests/test_api_record_projection.py:67` passes `baseline=`, and `tests/test_server.py:156` asks for the `baseline` of `demo_solo_chat`.
- **`harness`**: `harness/shakeout/fixtures/write_session_shapes.py:134` calls `Runtime.run`.
- **`app-tests-daemon`**: card 975 takes `baseline=` out of `solo_chat_topology`, and gives the test of the route the start of a record that an earlier version wrote.

## For the close of the pass

- `bash scripts/release/fetch-python-runtime.sh`, the packed app, and an update of an installed app with `sync-kernel.sh`. 854 tests the update with made-up programs; no card runs it on a real app.
- The three `run_*` scripts, the assay and the comparison with textstat, with real models or a download, when a person wants them.

## To report

86 files have no license lines at `c8944615`. No check asks for them, and no card writes them.

## How it was read, and the probes

Read whole: the standard and its template, the runbook, the directions, the plan, the process, the app's form, `CHUNKS.md`, sdd-kit-3 but `_prior`, the six decks the brief names, every script of both writers, the two demo files, the settings, hooks and CI, the tests of the scripts, and cards 401–404, 411, 413, 416, 419, 446, 452, 453, 601, 602, 691, 821, 823 and 825. Some of these were printed by `cat` and not opened with Read.

Read in part, at the lines that touch this group: cards 392, 407, 420, 441, 443, 447, 554, 558, 559, 574, 692, 824, 876 and 879; some long rows of `WORKING_AGREEMENT.md`. `FORM-substrate.md` was not opened.

Cards 856 to 865 were first written from a summary of these documents. The standard, the directions, the plan, the checklist, the app's form and three decks were then read again whole with Read, and the ten cards against them. 857 and 865 needed only the eight codes their check left out and a note on committed records; the others were corrected, and 866 was cut from 864.

The review (`reviewer-11`) had eleven findings on these cards. They were corrected by hand in 853 to 861, 864 and 866; 851 and 852 lost one `noqa: E402` each that set nothing aside.

Probes, in the scratch folder `app-scripts-a/`:

- A script read the cards and changed none. It wrote each whole Python file of 854 to 861 to the scratch folder for ruff, the format and the check of names. Those of 854 and 855 went through mypy too.
- The new files of 855, 857, 860, 861 and of the report of 858 were run there, with the names of today's substrate put in. Their output was compared with that of today's scripts: the listings, the tables and the report are the same, and the records differ only as said above.
- The assay ran three turns with a made-up model. The session has no input Producer at `c8944615`, so the probe resumed in the old way: the step through `SESSION_INPUT` has not been run.
- The new file of 865 passed ruff, the format check and the assertion that pauses and resumes the demo. Its tool loop was left out, because the module it imports comes with card 413.
- The new test of 856 ran there and passed. `--help` worked for two of its scripts; the third imports a package that card 411 makes.
- `python -I -B` on a folder of typed modules finds its neighbors and leaves no bytecode.
- The perl of 851 on typed lines, and that of 864 as a filter that only lists what it would take out.

The modules of 854 were not run, nor the new files of 859, 862 and 863 as wholes; one function of 863 was. The scratch files are the cards' own new files, each alone; no card was applied to a copy of the tree. No test of the repository was run, and no source file was changed.

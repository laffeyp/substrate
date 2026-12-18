# Deck: cli-tools, cards 101–121

The 33 files of `src/substrate/cli`, `conformance`, `evaluation`, `installation` and `tools`, read in full on branch `pass1-run2` at `049546fe`. No source file in these folders changed up to `15cc40c8`. Cards 122–140 are unused.

## The concerns, from pass 1 of the plan

- No empty files: every `__init__.py` imports its package's public names and lists them in `__all__`.
- `_support/` goes; each name is imported from the home the form gives it.
- The library's errors are imported from `exceptions.py`; an error of one package lives in that package's `exceptions.py`.
- Imports sit at the top of the module.
- Each module docstring is one plain sentence with no history.

## Every file and its card

| File | Card | What it needs |
| --- | --- | --- |
| `cli/__init__.py` | 102 | `_support` import, `_resolve_version` from `_common.py`, `__all__` |
| `cli/_common.py` | 101, then 102, 105, 106, 121 | the shared helpers become `cli/utils.py`; each helper with one caller leaves with that caller's card; a pure re-export stays after 121 |
| `cli/conformance.py` | 103 | docstring, `_common` import |
| `cli/inspect.py` | 104 | docstring, `_support` import, `_common` import |
| `cli/install.py` | 120 | docstring, import inside a function |
| `cli/interpreter.py` | 120 | docstring |
| `cli/narrate.py` | 105 | docstring, `_common` import, `FAILURE_KINDS` by its own name |
| `cli/replay.py` | 104 | docstring, `_common` import |
| `cli/resume.py` | 121 | docstring, `_support` import, `RegistrationError` import, `_common` import, `_resume_maybe_tailing` |
| `cli/run.py` | 106 | docstring, `_support` import, `RegistrationError` import, `_common` import, `_failure_summary` and `_run_maybe_tailing` |
| `cli/stats.py` | 107 | docstring, `_common` import |
| `cli/tail.py` | 107 | docstring, `_support` import, `_common` import, import inside a function |
| `cli/validate.py` | 103 | docstring, `_common` import |
| `conformance/__init__.py` | 110 | docstring, imports and `__all__` |
| `conformance/performance.py` | 110 | docstring, `NOTE` comment, three `_support` imports |
| `conformance/record_checks.py` | 109 | docstring, two `_support` imports, two imports inside functions |
| `conformance/report.py` | 108 | docstring |
| `conformance/result.py` | 108 | docstring |
| `conformance/run_checks.py` | 109 | docstring, `_support` import |
| `evaluation/__init__.py` | 111 | docstring, imports and `__all__` |
| `evaluation/assay_format.py` | 111 | docstring |
| `installation/__init__.py` | 112 | docstring, imports and `__all__` |
| `installation/home.py` | 112 | docstring |
| `tools/__init__.py` | 118 | docstring, imports and `__all__` |
| `tools/background_tasks.py` | 119 | docstring |
| `tools/file_tools.py` | 115 | docstring, `ToolCancelled` import, argument helpers from `tools/utils.py`, three imports inside functions |
| `tools/image_tools.py` | 115 | docstring, `resolve_path` from `tools/utils.py`, five imports inside functions |
| `tools/record_tools.py` | 117 | docstring, argument helpers from `tools/utils.py` |
| `tools/shell_tool.py` | 119 | docstring, `as_boolean` from `tools/utils.py`, three imports inside functions |
| `tools/suite.py` | 117 | docstring |
| `tools/tool.py` | 113, then 114 | docstring; `ToolCancelled` leaves for `tools/exceptions.py`, the four argument helpers for `tools/utils.py` |
| `tools/tool_arguments.py` | 116 | docstring |
| `tools/web_tools.py` | 116 | docstring |

Three files are new: `cli/utils.py` (101), `tools/exceptions.py` (113) and `tools/utils.py` (114). No file of the group meets the form already.

## Cards and prerequisites

| Card | Slug | Depends on |
| --- | --- | --- |
| 101 | cli-utils | 012 |
| 102 | cli-face | 004, 101 |
| 103 | cli-conformance-and-validate | 101 |
| 104 | cli-inspect-and-replay | 004, 101 |
| 105 | cli-narrate | 101, 102 |
| 106 | cli-run | 004, 031, 101, 105 |
| 107 | cli-stats-and-tail | 012, 101 |
| 108 | conformance-result-and-report | none |
| 109 | conformance-checks | 004, 009, 012, 013 |
| 110 | conformance-face-and-performance | 012, 026, 028, 109 |
| 111 | evaluation | none |
| 112 | installation | none |
| 113 | tools-exceptions-and-tool | none |
| 114 | tools-utils | 113 |
| 115 | tools-file-and-image | 113, 114 |
| 116 | tools-web-and-arguments | none |
| 117 | tools-record-and-suite | 114 |
| 118 | tools-face | 113, 114 |
| 119 | tools-background-tasks-and-shell | 114 |
| 120 | cli-install-and-interpreter | none |
| 121 | cli-resume | 004, 031, 101–104, 106, 107 |

102, 105, 106 and 121 change `cli/_common.py` one after the other, and 113 and 114 change `tools/tool.py`: each chain runs in number order on one branch.

## Other groups that wait on these cards

- Cards 252 (tests-record) and 353 (tests-examples-scripts) import from `substrate.cli.utils`: they wait on card 101.
- Card 312 (tests-agents) imports `ToolCancelled` from `substrate.tools.exceptions`: it waits on card 113, and on card 115, which finishes `tools/file_tools.py`, where the class is raised.
- Card 189 (models-topologies) finishes `topologies/tool_loop/tool_runner.py`, which calls `resolve_path`: once it imports that name from `substrate.tools.utils`, it waits on card 114.
- Card 459 (close) removes `cli/_common.py`: it waits on card 121 as well as 101–107.

## What the closing cards remove

`src/substrate/cli/_common.py`. It is a pure re-export after card 121, and stays because `tests/command_line/test_command_line.py`, `tests/command_line/test_failure_surfacing.py` and `tests/examples/test_topology_pressure.py` import it. Once cards 102–107, 121, 252 and 353 are built nothing imports it. The target tree does not hold it, and `test_module_follows_the_rules[cli/_common.py]` fails until it goes.

`FAILURE_KINDS` in `_support/kinds.py` goes with `_support/`. Nothing in this group reads it after card 101. `_support/kinds.py` cannot re-export it from `cli/utils.py`, because `cli` is the top layer and `_support` is in the bottom one.

## Searches

`F` is the five folders, `RUN` is `uv run --locked --extra dev --python 3.12`.

- `git grep -n "_support" -- F`: 12 import lines in 9 files: `cli/__init__.py`, `_common.py`, `inspect.py`, `resume.py`, `run.py`, `tail.py`; `conformance/performance.py` (3), `record_checks.py` (2), `run_checks.py`.
- `RUN ruff check --config ruff-form.toml F`: 32 findings. 14 files lack a docstring (`D100`, `D104`); 17 imports sit inside functions (`PLC0415`); one is `N818` on `ToolCancelled`.
- `git grep -nE "^[[:space:]]+(from|import) " -- F`: the same 17 lines, in `cli/_common.py` (2), `cli/install.py`, `cli/tail.py`, `conformance/record_checks.py` (2), `tools/file_tools.py` (3), `tools/image_tools.py` (5) and `tools/shell_tool.py` (3).
- `RUN pytest tests/test_structure.py --runxfail -k "cli/ or conformance/ or evaluation/ or installation/ or tools/"`: 29 modules fail, 4 pass (`cli/narrate.py`, `cli/resume.py`, `cli/stats.py`, `tools/record_tools.py`). Reading the four shows each still needs a card: the first three import `_common` and open with a command's name, not a sentence; the fourth opens with two sentences.
- `git grep -nE` over the 30 error class names of the form, in `F`: errors are imported in `cli/__init__.py`, `inspect.py`, `resume.py`, `run.py`, `conformance/record_checks.py` and `tools/file_tools.py`, and defined in `tools/tool.py`. Cards 102, 104, 106, 109, 113, 115 and 121 send each to its home.
- `git grep -nw` for each helper of `cli/_common.py` and `tools/tool.py`, over `src`, `tests`, `research`, `scripts` and substrate-ui: `_resolve_version` is called by `cli/__init__.py` alone, `_failure_summary` and `_run_maybe_tailing` by `cli/run.py` alone, `_resume_maybe_tailing` by `cli/resume.py` alone; `_drive_maybe_tailing` serves the last two. The four argument helpers are called in `tools/file_tools.py`, `image_tools.py`, `record_tools.py`, `shell_tool.py` and `topologies/tool_loop/tool_runner.py`; substrate-ui calls `positive_integer` and `require_argument`.
- An `ast` scan of every tracked Python file of substrate and substrate-ui for names imported from the five packages by code outside them: the source of each `__all__`.
- `git grep -n "monkeypatch"` over `tests` and `research/tests`: the patches on `subprocess.run` and `os.killpg` are set on the modules themselves, so imports at the top see them.

## Settled from the form and the code

- **What each `__all__` holds.** The form ("Package faces") asks for every name that non-test code outside the package imports, the types those names take or return, and the package's own errors. An `ast` scan of the annotations of every listed function, class field and public method finds these types of this repository: `ConformanceReport`, `CheckResult` and `Status` in `conformance`; `ReportFile` in `evaluation`; `Task`, `TaskStatus`, `TaskTable`, `Tool` and `ToolContext` in `tools`; none in `cli` or `installation`. Each is listed. `_ProgressReporter`, the type of `ToolContext.report_progress`, has a leading underscore and is left out. A name that outside its package only tests import is left out too: `measure_append_rate`, `BASIC`, `as_boolean`, the tools' argument types and functions.
- **Helpers with one caller.** They wait in `cli/_common.py`, not in `cli/utils.py`, until the caller's card takes them: going through `utils.py` would need three files in one card, or a second definition.
- **`NOTE` comments.** The one in `conformance/performance.py` goes: the plan gives comment 15 to pass 1 alone. The one in `cli/__init__.py` stays for pass 4 (comment 16), and the one in `evaluation/__init__.py` stays for pass 5 (comment 17).
- **Help texts.** The docstrings of the click command functions cite requirement numbers and sections. They are what `substrate <command> --help` prints, and rule 8 covers module docstrings, so no card changes them.

## The tests today

`tests/command_line`, `tests/conformance`, `tests/agents/tools`, `tests/agents/tool_loop`, the two coding-gate tests, `tests/examples/test_examples_through_the_command_line.py`, `tests/examples/test_topology_pressure.py`, `tests/library/test_composition.py`, `research/tests/assay/test_assay_cells.py`, `research/tests/assay/test_assay_coding.py` and `research/tests/swebench/test_assay_swebench.py`: 486 passed, 1 skipped (`tests/conformance/test_performance.py`, which needs `SUBSTRATE_PERF_GATE=1`). These hold every test the cards run.

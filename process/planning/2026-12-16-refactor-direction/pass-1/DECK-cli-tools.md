# Deck: cli-tools, cards 101–118

The 33 files of `src/substrate/cli`, `conformance`, `evaluation`, `installation` and `tools`, read in full on branch `pass1-run2` at `049546fe`. No source file in these folders changed up to `bdc68750`. Cards 119–140 are unused.

## The concerns, from pass 1 of the plan

- No empty files: every `__init__.py` imports its package's public names and lists them in `__all__`.
- `_support/` goes; each name is imported from the home the form gives it.
- The library's errors are imported from `exceptions.py`; an error of one package lives in that package's `exceptions.py`.
- Imports sit at the top of the module.
- Each module docstring is one plain sentence with no history.

## Every file and its card

| File | Card | What it needs |
| --- | --- | --- |
| `cli/__init__.py` | 102 | `_support` import, `_common` import, `__all__` |
| `cli/_common.py` | 101 | becomes `cli/utils.py`; a pure re-export stays at the old path |
| `cli/conformance.py` | 103 | docstring, `_common` import |
| `cli/inspect.py` | 104 | docstring, `_support` import, `_common` import |
| `cli/install.py` | 105 | docstring, import inside a function |
| `cli/interpreter.py` | 102 | docstring |
| `cli/narrate.py` | 105 | docstring, `_common` import |
| `cli/replay.py` | 104 | docstring, `_common` import |
| `cli/resume.py` | 106 | docstring, `_support` import, `RegistrationError` import, `_common` import |
| `cli/run.py` | 106 | docstring, `_support` import, `RegistrationError` import, `_common` import |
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
| `tools/background_tasks.py` | 114 | docstring |
| `tools/file_tools.py` | 115 | docstring, `ToolCancelled` import, three imports inside functions |
| `tools/image_tools.py` | 115 | docstring, five imports inside functions |
| `tools/record_tools.py` | 117 | docstring |
| `tools/shell_tool.py` | 114 | docstring, three imports inside functions |
| `tools/suite.py` | 117 | docstring |
| `tools/tool.py` | 113 | docstring, `ToolCancelled` leaves for `tools/exceptions.py` |
| `tools/tool_arguments.py` | 116 | docstring |
| `tools/web_tools.py` | 116 | docstring |

Two files are new: `cli/utils.py` (101) and `tools/exceptions.py` (113). No file of the group meets the form already.

## Cards and prerequisites

| Card | Slug | Depends on |
| --- | --- | --- |
| 101 | cli-utils | core: `event/kinds.py` |
| 102 | cli-face-and-interpreter | core: `exceptions.py`; 101 |
| 103 | cli-conformance-and-validate | 101 |
| 104 | cli-inspect-and-replay | core: `exceptions.py`; 101 |
| 105 | cli-install-and-narrate | 101 |
| 106 | cli-run-and-resume | core: `exceptions.py` with `RegistrationError`; 101 |
| 107 | cli-stats-and-tail | core: `event/kinds.py`; 101 |
| 108 | conformance-result-and-report | none |
| 109 | conformance-checks | core: `event/kinds.py`, `encoding.py`, `exceptions.py`, `RunStatus` in `runtime/run_result.py` |
| 110 | conformance-face-and-performance | core: `event/kinds.py`, `ViewName` and `ViewShape` in `view/definition.py`; 109 |
| 111 | evaluation | none |
| 112 | installation | none |
| 113 | tools-exceptions-and-tool | none |
| 114 | tools-background-tasks-and-shell | none |
| 115 | tools-file-and-image | 113 |
| 116 | tools-web-and-arguments | none |
| 117 | tools-record-and-suite | none |
| 118 | tools-face | 113 |

## Other groups that wait on these cards

- Cards 252 (tests-record) and 353 (tests-examples-scripts) import from `substrate.cli.utils`: they wait on card 101.
- Card 312 (tests-agents) imports `ToolCancelled` from `substrate.tools.exceptions`: it waits on card 113, and on card 115, which finishes `tools/file_tools.py`, where the class is raised.

## What the closing cards remove

`src/substrate/cli/_common.py`. Card 101 leaves it as a re-export because `tests/command_line/test_command_line.py`, `tests/command_line/test_failure_surfacing.py` and `tests/examples/test_topology_pressure.py` import it. Once cards 102–107, 252 and 353 are built nothing imports it. The target tree does not hold it, and `test_module_follows_the_rules[cli/_common.py]` fails until it goes.

`FAILURE_KINDS` in `_support/kinds.py` goes with `_support/`. Nothing in this group reads it after card 101. `_support/kinds.py` cannot re-export it from `cli/utils.py`, because `cli` is the top layer and `_support` is in the bottom one.

## Searches

`F` is the five folders, `RUN` is `uv run --locked --extra dev --python 3.12`.

- `git grep -n "_support" -- F`: 12 import lines in 9 files: `cli/__init__.py`, `_common.py`, `inspect.py`, `resume.py`, `run.py`, `tail.py`; `conformance/performance.py` (3), `record_checks.py` (2), `run_checks.py`.
- `RUN ruff check --config ruff-form.toml F`: 32 findings. 14 files lack a docstring (`D100`, `D104`); 17 imports sit inside functions (`PLC0415`); one is `N818` on `ToolCancelled`.
- `git grep -nE "^[[:space:]]+(from|import) " -- F`: the same 17 lines, in `cli/_common.py` (2), `cli/install.py`, `cli/tail.py`, `conformance/record_checks.py` (2), `tools/file_tools.py` (3), `tools/image_tools.py` (5) and `tools/shell_tool.py` (3).
- `RUN pytest tests/test_structure.py --runxfail -k "cli/ or conformance/ or evaluation/ or installation/ or tools/"`: 29 modules fail, 4 pass (`cli/narrate.py`, `cli/resume.py`, `cli/stats.py`, `tools/record_tools.py`). Reading the four shows each still needs a card: the first three import `_common` and open with a command's name, not a sentence; the fourth opens with two sentences.
- `git grep -nE` over the 30 error class names of the form, in `F`: errors are imported in `cli/__init__.py`, `inspect.py`, `resume.py`, `run.py`, `conformance/record_checks.py` and `tools/file_tools.py`, and defined in `tools/tool.py`. Cards 102, 104, 106, 109, 115 and 113 send each to its home.
- An `ast` scan of every tracked Python file of substrate and substrate-ui for names imported from the five packages by code outside them: the source of each `__all__`.
- `git grep -n "monkeypatch"` over `tests` and `research/tests`: the patches on `subprocess.run` and `os.killpg` are set on the modules themselves, so imports at the top see them.

## Settled from the form and the code

- **What each `__all__` holds.** The form asks for the package's public names and does not list them for these five packages. The lists hold the names that non-test code outside the package imports today, with the types those names return and the package's own error.
- **`NOTE` comments.** The one in `conformance/performance.py` goes: the plan gives comment 15 to pass 1 alone. The one in `cli/__init__.py` stays for pass 4 (comment 16), and the one in `evaluation/__init__.py` stays for pass 5 (comment 17).
- **Help texts.** The docstrings of the click command functions cite requirement numbers and sections. They are what `substrate <command> --help` prints, and rule 8 covers module docstrings, so no card changes them.

## Where the form is silent or differs from the code

- "Tooling, as installed" says each remaining `PLC0415` case moves to the top and lists the cases. It does not list `cli/_common.py:137–138`, `cli/install.py:19`, `cli/tail.py:48`, `tools/file_tools.py:91, 92, 109` or `tools/shell_tool.py:42, 43, 64`. All are standard-library imports, so none can close a cycle; cards 101, 105, 107, 114 and 115 move them by the general sentence.
- `cli/__init__.py` imports its command modules at the foot of the file under `# noqa: E402, F401`, because each registers itself on `main`. The form lists no exception for `E402`. Both ruff configurations pass with the `noqa`, and the form names no other home for `main`, so card 102 leaves the import where it is.

## The tests today

`tests/command_line`, `tests/conformance`, `tests/agents/tools`, `tests/agents/tool_loop`, the two coding-gate tests, `tests/examples/test_examples_through_the_command_line.py`, `tests/examples/test_topology_pressure.py`, `tests/library/test_composition.py`, `research/tests/assay/test_assay_cells.py`, `research/tests/assay/test_assay_coding.py` and `research/tests/swebench/test_assay_swebench.py`: 486 passed, 1 skipped (`tests/conformance/test_performance.py`, which needs `SUBSTRATE_PERF_GATE=1`). These hold every test the cards run.

---
id: 1015
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1015 — a session test stands where the code it checks is

*Committed in substrate-ui.*

## scope

Sixteen files of the session's tests held two subjects. Each test of the second subject goes to the folder of the code it checks. No test changes but for one that checked two things, which becomes two.

## prerequisites

- 435, 436, 501, 559, 576, 691, 821 (change the files)
- 941–957 (the folders)
- 961, 962, 965, 967, 969, 971, 972 (change the files)
- 613, 618 (the counts of a stop are attributes; an app has its sessions once it is made)
- 986–1005 (may change `tests/command_line/test_bundle_wizard.py`)
- 1011, 1012, 1013, 1014

## context_files

- `../standards/python-form.md`, rules 8, 10 and 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "Files that hold two subjects"
- `tests/support/record_frames.py`, `frame_fields`
- the files of the table under "Edits"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every test keeps its name, its cases and its assertions. One name is added, for the test that is cut in two.
- A test that goes to `tests/backend/` or to the top of `tests/` keeps the limit of 30 seconds it has today, by a `timeout` mark.

## artifact contract

### Files created

Under `tests/`; `t/s` stands for `topologies/session`:

- `support/run_windows.py`, `support/folder_program.py`, `support/turn_shapes.py`, `support/live_tool_session.py`
- `test_no_attribution_ships.py`
- `backend/applications/test_application_run_folder.py`, `backend/applications/test_application_runs_in_their_windows.py`
- `backend/application_services/test_quit_stops_background_tasks.py`
- `t/s/test_language_events.py`, `t/s/test_run_events.py`
- `t/s/child_session_delegation/test_prefixed_context_slice.py`, `t/s/child_session_delegation/test_delegate_spawn_real_model.py`
- `t/s/language_analysis/test_instrument_digest.py`
- `t/s/prompt_assembly/test_compaction_of_a_measured_prompt.py`
- `t/s/session_management/session_catalog/test_record_status.py`
- `t/s/session_records/test_handoff_measure.py`, `t/s/session_records/test_replies_of_both_shapes.py`
- `t/s/session_vocabulary/test_prompt_sources.py`

### Files modified

- the files in the first column of the table, and `tests/command_line/test_bundle_wizard.py`

### Edits

Run from the root of the repository. First, the names and cases of the tests:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-1015.txt"
test -s "${TMPDIR:-/tmp}/tests-before-1015.txt"
```

A function that moves is taken whole, with its decorators, from the first file and written into the second. It takes with it the imports it uses, and no helper is written twice: a helper both files need is in `tests/support/`, as steps 2 to 6 say.

1. **The moves.**

| From | Tests | To |
| --- | --- | --- |
| `t/s/test_prompt_vocabulary.py` | `test_prompt_source_enum_has_all_v02_plus_interrupt_values`, `test_prompt_source_string_values_are_the_documented_values`, `test_session_open_and_turn_scoped_partition_prompt_sources` | `t/s/session_vocabulary/test_prompt_sources.py` |
| `t/s/views/test_old_style_fragments.py` | `test_parse_prompt_source_maps_the_old_name` | the same |
| `t/s/build_and_review_runs/test_app_cli_folder.py` | `test_best_of_n_roles_run_in_a_run_folder_removed_after` | `backend/applications/test_application_run_folder.py` |
| `t/s/build_and_review_runs/test_runs_in_their_windows.py` | `test_an_application_run_that_gets_its_loop_after_the_stop_began_is_stopped`, `test_an_application_run_is_in_the_table_while_its_check_is_made_and_leaves_it_when_refused`, `test_a_registered_run_is_live_until_its_done_event_is_set_and_is_not_forgotten_before`, with `INPUTS` and `one_shot_runs` | `backend/applications/test_application_runs_in_their_windows.py` |
| `t/s/model_drivers/test_harness_driver_profiles.py` | `test_the_attribution_scan_reads_every_folder_that_ships`, `test_no_email_or_attribution_in_substrate_code_or_texts`, with `KERNEL`, `_EMAIL`, `_SCANNED`, `_SUFFIXES`, `_BAN`, `_files_under`, `_sources` and `_without_the_ban` | `test_no_attribution_ships.py`, at the top of `tests/` |
| `t/s/prompt_assembly/test_handoff_control.py` | `test_topology_calls_are_counted_per_turn_with_the_position`, with `_ev` | `t/s/session_records/test_handoff_measure.py` |
| `t/s/prompt_assembly/test_record_shapes_both_read.py` | `test_both_shapes_yield_the_same_replies`, `test_a_bail_answer_that_differs_from_the_reply_is_the_turns_reply`, `test_both_turn_end_kinds_count` | `t/s/session_records/test_replies_of_both_shapes.py` |
| `t/s/prompt_assembly/guidance_bundles/test_wizard_templates.py` | `test_wizard_writes_valid_bundle_for_each_template` | `command_line/test_bundle_wizard.py`, at its end |
| `t/s/session_records/test_delegate_context_slice.py` | `testprefix_context_slice_wraps_task_with_header`, `test_prefix_returns_task_unchanged_when_slice_is_empty` | `t/s/child_session_delegation/test_prefixed_context_slice.py` |
| `t/s/session_tools/test_sandboxed_tool_spawn_real_model.py` | `test_delegate_child_returns_and_parent_quotes_it` | `t/s/child_session_delegation/test_delegate_spawn_real_model.py` |
| `t/s/session_vocabulary/test_language_vocabulary.py` | `test_the_events_round_trip` | `t/s/test_language_events.py` |
| the same | `test_command_lines_carry_the_same_instrument_digest` | `t/s/language_analysis/test_instrument_digest.py` |
| `t/s/session_vocabulary/test_run_vocabulary.py` | `test_the_events_round_trip` | `t/s/test_run_events.py` |
| `t/s/turn_execution/test_lazy_turn_index.py` | `test_turn_index_scan_redeems_only_user_message_blobs` | `t/s/session_management/session_catalog/test_record_status.py` |
| `t/s/turn_execution/test_session_turn_numbering.py` | `test_the_record_scan_counts_live_messages` | the same |
| `t/s/views/test_harness_prompt_measured.py` | `test_the_reply_carries_it_only_when_reported`, `test_a_harness_session_compacts_when_its_first_call_says_so`, with the three texts of a harness, `_registry` and `_first_reply_usage` | `t/s/prompt_assembly/test_compaction_of_a_measured_prompt.py` |

`test_instrument_digest.py` stands in a folder as deep as the one it leaves, so its path to `fixtures/records/daily/ci_mode.record` does not change.

In `test_no_attribution_ships.py`, `ROOT` is `Path(__file__).resolve().parents[1]`. `ROOT` goes from `test_harness_driver_profiles.py`, which no longer reads it. `_ATTRIBUTION` is also read by `test_a_commit_through_the_claude_driver_has_no_trailer`, so it moves to `tests/support/text.py` as `ATTRIBUTION`, with `import re`, and both files import it from there.

Each new file opens with its two license lines and one sentence. A sentence too long for 100 columns is broken at a word, with the closing quotes after its full stop:

| File | Sentence |
| --- | --- |
| `test_prompt_sources.py` | Checks the sources a prompt is made of: their names, the old name one had, and which of them open a session. |
| `test_application_run_folder.py` | Checks that the roles of an application run in a folder made for the run and removed after it. |
| `test_application_runs_in_their_windows.py` | Checks an application's run in each window a stop can open on it: entered and checked, and entered with no loop yet. |
| `test_no_attribution_ships.py` | Checks that no text the app ships holds an e-mail address or credits a model. |
| `test_handoff_measure.py` | Checks the count of topology calls for each turn, with the position of the handoff setting. |
| `test_replies_of_both_shapes.py` | Checks that the older and the newer way of recording a turn give the same replies. |
| `test_prefixed_context_slice.py` | Checks that a delegated task opens with the slice of its parent's record, when the slice holds anything. |
| `test_delegate_spawn_real_model.py` | A live model delegates a task and tells where the child's record is. |
| `test_language_events.py` | Checks that the events of the language measures are read back as they were written. |
| `test_instrument_digest.py` | Checks that the lines of a record name the instrument the measures come from. |
| `test_run_events.py` | Checks that the events of a run are read back as they were written. |
| `test_record_status.py` | Checks the next turn's index as a scan of the record finds it. |
| `test_compaction_of_a_measured_prompt.py` | Checks that a session compacts its prompt by what the first call of a command-line driver reports. |
| `test_quit_stops_background_tasks.py` | Checks that a quit stops the background tasks of every session. |

The first sentence of a file that lost tests is read against what it still holds, and loses the words for what has gone. In `test_app_cli_folder.py`: "Checks that a build and each reviewer run in their own worktree. The driver is a stand-in that prints where it runs." In `test_background_task_tools.py`: "Checks that a session owns its background tasks, and that a list of tools with `bash` brings the three tools for tasks." In `test_handoff_control.py`: "Checks the handoff setting: the text of each position, what is refused, and a change in a session." In `test_record_shapes_both_read.py`: "Checks that the older and the newer way of recording a turn give the same transcript." In `test_harness_prompt_measured.py`: "Checks that the history's scale comes from what the first model call of a command-line driver reports."

2. **`tests/support/folder_program.py`**, new. The fixture `ran_in` and `WRITES_ITS_FOLDER` leave `test_app_cli_folder.py` for it:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A stand-in for every command-line driver, which writes down the folder it runs in."""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path

import pytest
import server

WRITES_ITS_FOLDER = """
import json, os, sys
with open(sys.argv[1], "a", encoding="utf-8") as folders:
    folders.write(os.getcwd() + "\\n")
print(json.dumps({"type": "result", "result": os.getcwd(), "usage": {}}))
"""


def folders_programs_ran_in(
    app: server.App, folders: Path, monkeypatch: pytest.MonkeyPatch
) -> Callable[[], set[Path]]:
    folders.touch()
    command = [sys.executable, "-c", WRITES_ITS_FOLDER, str(folders)]
    monkeypatch.setattr(app.cli_versions, "command", lambda name, version=None: list(command))
    return lambda: {Path(line) for line in folders.read_text(encoding="utf-8").splitlines()}
```

In both test files the argument `ran_in` goes from the heads, and each test's first line is:

```python
    ran_in = folders_programs_ran_in(app, tmp_path / "folders.txt", monkeypatch)
```

3. **`tests/support/run_windows.py`**, new. It holds `Slept`, `sleeping_topology`, `capture`, `waiting_check` and `held_in_the_check`, each whole as card 1011 leaves it, under this docstring:

```python
"""A run that sleeps, and a check that holds its start, for the windows a stop can open on a run."""
```

Both files of the windows import what they use from it.

4. **`tests/support/turn_shapes.py`**, new. It holds `_USAGE`, `OLD` and `NEW` of `test_record_shapes_both_read.py`, under this docstring, and imports `frame_fields` as that file does:

```python
"""The same two turns recorded in the older shape and in the newer one."""
```

5. **`tests/support/live_tool_session.py`**, new. It holds `_DRIVER` as `DRIVER` and `_open` as `open_tool_session`, each whole, from `test_sandboxed_tool_spawn_real_model.py`, under this docstring:

```python
"""A session in which a live model is given tools and asked to call the right one."""
```

Both files import the two names from it, and `pytestmark` stands in both.

6. **`test_delegate_context_slice.py`** and **`test_prefixed_context_slice.py`**. The function `_envelope` goes. `frame_fields` of `tests/support/record_frames.py`, which card 965 wrote, gives the same mapping and takes the payload's fields by name:

```
perl -pi -e 's/\b_envelope\((\w+), ("\w+"), \{\}\)/frame_fields($1, $2)/g; s/\b_envelope\((\w+), ("\w+"), \{"text": ([^,}]+), "turn_index": i\}\)/frame_fields($1, $2, text=$3, turn_index=i)/g; s/\b_envelope\((\w+), ("\w+"), \{"text": ([^,}]+)\}\)/frame_fields($1, $2, text=$3)/g' tests/topologies/session/session_records/test_delegate_context_slice.py tests/topologies/session/child_session_delegation/test_prefixed_context_slice.py
```

With the imports of each, new:

```python
from support.record_frames import frame_fields
```

7. **`test_background_task_tools.py`**. `test_session_tools_own_tasks_by_session_id_and_quit_stops_them` checks two things. Its first part stays:

```python
def test_session_tools_own_tasks_by_session_id(
    app: server.App, tmp_path: Path, request: pytest.FixtureRequest
) -> None:
    tasks = app.background_work.tasks
    tools = narrowed_suite(_manifest(tmp_path, "s_00000000000000aa", None), tasks)
    request.addfinalizer(lambda: tasks.stop_owner("s_00000000000000aa", "test teardown"))

    started = tools["bash"].run(tools["bash"].args_type("sleep 30", run_in_background=True))

    listed = tools["bash_tasks"].run(tools["bash_tasks"].args_type())
    assert listed[0]["task_id"] == started["task_id"]
    assert tasks.get("s_00000000000000aa", started["task_id"]).poll() == "running"
```

Its second part is `tests/backend/application_services/test_quit_stops_background_tasks.py`:

```python
from __future__ import annotations

from pathlib import Path

import pytest
import server
from substrate_testing.tool_arguments import positional
from substrate_tools.shell_tool import Bash, bash


@pytest.mark.timeout(30)
def test_a_quit_stops_the_background_tasks(
    app: server.App, tmp_path: Path, request: pytest.FixtureRequest
) -> None:
    tasks = app.background_work.tasks
    owner = "s_00000000000000aa"
    request.addfinalizer(lambda: tasks.stop_owner(owner, "test teardown"))
    started = bash(tmp_path, owner, tasks, positional(Bash, ["sleep 30", None, True]))
    task = tasks.get(owner, started["task_id"])

    outcome = app.program_stop.end_all_runs(per_session_timeout=5.0)

    assert outcome.background_stopped >= 1
    assert task.poll() == "stopped" and task.stopped_because == "the app quit"
```

8. The limits. `LIMITED_FOLDERS` of `tests/conftest.py` names `backend/applications`, `command_line` and `topologies`, so the tests that go there have their 30 seconds. `test_no_attribution_ships.py` stands in none of them and gets, below its imports:

```python
pytestmark = pytest.mark.timeout(30)
```

9. The imports nothing reads any more, and the format:

```
git add -A tests
git diff HEAD --name-only -z --diff-filter=AMR -- tests | xargs -0 uv run --project . ruff check --select F401 --fix --quiet
git diff HEAD --name-only -z --diff-filter=AMR -- tests | xargs -0 uv run --project . ruff format
git add -A tests
```

10. What names a moved test by its file: `git grep -nE 'test_(harness_driver_profiles|app_cli_folder|runs_in_their_windows|wizard_templates|background_task_tools)\.py' -- WORKING_AGREEMENT.md scripts harness`. A row that names one for a test that has moved names the new file. Rows that open with a date are history and stay.

### Content assertions

- The same tests and cases are collected, with the one cut in two:

```
bash -c '
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort > "${TMPDIR:-/tmp}/tests-after-1015.txt"
changed=$(diff "${TMPDIR:-/tmp}/tests-before-1015.txt" "${TMPDIR:-/tmp}/tests-after-1015.txt" | grep "^[<>]" | sort)
test "$changed" = "< test_session_tools_own_tasks_by_session_id_and_quit_stops_them
> test_a_quit_stops_the_background_tasks
> test_session_tools_own_tasks_by_session_id"
'
```

- No two test files have one name: `test -z "$(git ls-files 'tests/*.py' | xargs -n1 basename | grep -v '^conftest.py$' | sort | uniq -d)"`
- `uv run --project . ruff check --isolated --select F811,F821,F401 tests` returns 0
- Both files of the context slice write their events with `frame_fields`: `sh -c '! git grep -n "_envelope" -- tests/topologies/session/session_records/test_delegate_context_slice.py tests/topologies/session/child_session_delegation/test_prefixed_context_slice.py'`
- No session test starts an application by itself any more: `sh -c '! git grep -n "backend.applications" -- tests/topologies/session/build_and_review_runs'`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest -k "not real_model" -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior of the app. The last command runs every test of every file that was cut or made, but those with a live model, which are collected here and run at the close of the pass.

## rules

- 10: a test stands in the folder of the module whose behavior it checks.
- 12: `frame_fields` exists, so neither file of the context slice keeps `_envelope`.
- 21: a test checks one behavior, so the one that checked two is two.

## done criteria

Every test of the session stands in the folder of the code it checks.

## notes

`test_no_attribution_ships.py` stands at the top of `tests/`, beside `test_substrate_import_boundary.py`, because it reads every folder that ships and belongs to none of them.

`RUNBOOK.md` names `test_harness_driver_profiles.py` for its tests with a live driver. They stay in it.

In the test of the quit the task is started by `bash` itself, as `test_background_work.py` starts one. The sweep stops what is in the table, and the table is the app's in both.

`test_no_email_or_attribution_in_substrate_code_or_texts` scans the folders that ship and no test, so its own pattern in `tests/support/text.py` is not read by it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One kind of change, a test that goes to its folder: one concept.

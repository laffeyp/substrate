---
id: 1013
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1013 — a helper of the session tests is written once

*Committed in substrate-ui.*

## scope

Each helper or fixture that two or more test files of the session write again stands once: the wait for a run's end, the workspace of a standing session, the session with one turn behind it, the task tables that are stopped after a test, the events of a written turn, the events that move a turn, a person's bundle, and the pieces of a streamed frame.

## prerequisites

- 383, 390, 463, 470 (change the files)
- 941–957 (the places of the files)
- 961, 962, 965, 971 (change the files; 965 gives `tests/support/record_frames.py` its readers)
- 986–1005 (may change `tests/support/registry_build.py` and `tests/support/record_frames.py`)
- 1011, 1012

## context_files

- `../standards/python-form.md`, rules 7, 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `tests/support/registry_build.py`, `tests/support/record_frames.py`, `tests/topologies/session/conftest.py`
- the seventeen test files under "Files modified"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name, and each keeps its assertions.
- Every helper does what its copies did.

## artifact contract

### Files created

- `tests/topologies/session/build_and_review_runs/run_waits.py`
- `tests/topologies/session/language_analysis/written_turns.py`
- `tests/topologies/session/views/turn_events.py`
- `tests/topologies/session/prompt_assembly/user_bundles.py`

### Files modified

- `tests/support/registry_build.py`, `tests/support/record_frames.py`, `tests/topologies/session/conftest.py`
- in `tests/topologies/session/`: `test_background_notice.py`, `test_harness_reasoning_frames.py`
- in `build_and_review_runs/`: `test_callers_hold.py`, `test_review.py`, `test_run_table_ownership.py`
- in `child_session_delegation/`: `test_delegate_reaches_an_ended_or_vanished_session.py`, `test_delegate_via_standing_session.py`
- in `language_analysis/`: `test_final_reply_rule.py`, `test_language_lines_record_order.py`
- in `model_drivers/`: `test_respond_streaming_frames.py`
- in `prompt_assembly/`: `test_changes_reach_next_prompt.py`, `test_reminder_line_and_session_changed.py`
- in `session_management/`: `test_task_table_owner.py`, `session_catalog/test_boot_scan_restart.py`, `session_catalog/test_name_collision.py`
- in `views/`: `test_turn_state_advance.py`, `test_turn_state_view.py`

### Edits

Run from the root of the repository. The names of the tests, before anything changes:

```
uv run --project . python -m pytest tests/topologies/session --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-1013.txt"
test -s "${TMPDIR:-/tmp}/tests-before-1013.txt"
```

1. **`build_and_review_runs/run_waits.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The wait of a test for a run that a caller holds."""

from __future__ import annotations

import time

from topologies.session.build_and_review_runs.run_table import RunTable
from topologies.session.session_records.run_lineage.run_record import ParentLink


def wait_until_ended(
    table: RunTable, parent: ParentLink, run_id: str, timeout: float = 60
) -> None:
    deadline = time.monotonic() + timeout
    while table.running(parent, run_id):
        assert time.monotonic() < deadline, "the run did not end"
        time.sleep(0.05)
```

In `test_callers_hold.py`, `test_review.py` and `test_run_table_ownership.py` the function `_wait` goes, and its calls take the new name:

```
perl -0777 -pi -e 's/def _wait\(.*?time\.sleep\(0\.05\)\n\n\n//s; s/\b_wait\(/wait_until_ended(/g' tests/topologies/session/build_and_review_runs/test_callers_hold.py tests/topologies/session/build_and_review_runs/test_review.py tests/topologies/session/build_and_review_runs/test_run_table_ownership.py
```

With the imports of each, new:

```python
from run_waits import wait_until_ended
```

2. **`tests/support/registry_build.py`**, at its end, new:

```python


def scratch_ws(name: str) -> str:
    return os.path.join(os.environ["SUBSTRATE_HOME"], "workspaces", name)


def open_with_one_turn(registry: Sessions, workspace: Path, session_id: str) -> None:
    registry.catalog.create(
        session_id=session_id,
        name=None,
        driver="deterministic",
        workspace=str(workspace),
        workspace_shape="flat",
        bundle=None,
        seed="",
    )
    message = UserMessage(text="hi", turn_index=0, assembled_prompt="hi", slash_source="user")
    registry.dispatcher.turn_sync(session_id, message)
```

With its imports, `import os`, new.

3. The function `scratch_ws` goes from `test_delegate_reaches_an_ended_or_vanished_session.py`, `test_delegate_via_standing_session.py`, `test_boot_scan_restart.py` and `test_name_collision.py`. The line of each that imports from `support.registry_build` takes `scratch_ws` too.

4. The function `_open` goes from `test_run_table_ownership.py` and `test_task_table_owner.py`. Its calls take the new name:

```
perl -pi -e 's/\b_open\((reg\w*), tmp_path, sid\)/open_with_one_turn($1, tmp_path, sid)/' tests/topologies/session/build_and_review_runs/test_run_table_ownership.py tests/topologies/session/session_management/test_task_table_owner.py
```

The line of each that imports from `support.registry_build` takes `open_with_one_turn` too.

5. **`tests/topologies/session/conftest.py`**, at its end, new:

```python


@pytest.fixture
def new_task_table() -> Iterator[Callable[[], TaskTable]]:
    tables: list[TaskTable] = []

    def new() -> TaskTable:
        tables.append(TaskTable(substrate_home() / "bash"))
        return tables[-1]

    yield new
    for table in tables:
        table.stop_all("test teardown")
```

With its imports, new, each line it has already left out:

```python
from collections.abc import Callable, Iterator

from substrate import substrate_home
from substrate_tools.background_tasks import TaskTable
```

6. **`session_management/test_task_table_owner.py`**. `_TABLES` and the fixture `_cleanup` go. In `_registry`. Old:

```python
def _registry(
    tmp_path: Path, name: str, suites: dict[str, dict[str, Any]]
) -> tuple[Sessions, TaskTable]:
    tasks = TaskTable(substrate_home() / "bash")

```

New:

```python
def _registry(base: Path, tasks: TaskTable, suites: dict[str, dict[str, Any]]) -> Sessions:
```

Old:

```python
    reg = make_registry(base=tmp_path / name, session_topology_factory=factory)
    reg.end_callbacks.register(lambda sid, because: tasks.stop_owner(sid, because))
    _TABLES.append(tasks)
    return reg, tasks
```

New:

```python
    reg = make_registry(base=base, session_topology_factory=factory)
    reg.end_callbacks.register(lambda sid, because: tasks.stop_owner(sid, because))
    return reg
```

The three tests with one registry take `new_task_table: Callable[[], TaskTable]` after `tmp_path`. Old, in each:

```python
    reg, tasks = _registry(tmp_path, "sessions", suites)
```

New:

```python
    tasks = new_task_table()
    reg = _registry(tmp_path / "sessions", tasks, suites)
```

`test_two_registries_hold_independent_tables` takes the same argument. Old:

```python
    reg_a, tasks_a = _registry(tmp_path, "a", suites_a)
    reg_b, tasks_b = _registry(tmp_path, "b", suites_b)
```

New:

```python
    tasks_a, tasks_b = new_task_table(), new_task_table()
    reg_a = _registry(tmp_path / "a", tasks_a, suites_a)
    reg_b = _registry(tmp_path / "b", tasks_b, suites_b)
```

With its imports, `from collections.abc import Callable`, new.

7. **`test_background_notice.py`**. `_TABLES` and the fixture `_cleanup` go. `_registry` takes `tasks: TaskTable` after `tmp_path` and gives the `Sessions` alone: its first line, `tasks = TaskTable(substrate_home() / "bash")`, and the line `_TABLES.append(tasks)` go, its last line is `return reg`, and its head gives `Sessions`.

Each of the three tests takes `new_task_table: Callable[[], TaskTable]` after `tmp_path`, and opens so. Old:

```python
    reg, tasks = _registry(tmp_path, DeterministicResponder(seed=0), script=script)
```

New:

```python
    reg = _registry(tmp_path, new_task_table(), DeterministicResponder(seed=0), script=script)
```

Old:

```python
    reg, tasks = _registry(tmp_path, responder)
```

New:

```python
    tasks = new_task_table()
    reg = _registry(tmp_path, tasks, responder)
```

Old:

```python
    reg, tasks = _registry(tmp_path, DeterministicResponder(seed=0))
```

New:

```python
    tasks = new_task_table()
    reg = _registry(tmp_path, tasks, DeterministicResponder(seed=0))
```

With its imports, `from collections.abc import Callable`, new.

8. **`language_analysis/written_turns.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The events of a turn as a record holds them, written by hand for a reader of records."""

from __future__ import annotations

from typing import Any


def _event(seq: int, kind: str, payload: dict[str, Any]) -> dict[str, Any]:
    return {"seq": seq, "t": float(seq), "kind": kind, "payload": payload}


def user_message(seq: int, turn: int, text: str) -> dict[str, Any]:
    return _event(
        seq, "UserMessage", {"text": text, "turn_index": turn, "slash_source": "user"}
    )


def model_reply(
    seq: int, turn: int, text: str, stop_reason: str = "end_turn", step: int = 0
) -> dict[str, Any]:
    payload = {
        "text": text,
        "stop_reason": stop_reason,
        "usage": {},
        "turn_index": turn,
        "step": step,
    }
    return _event(seq, "ModelReply", payload)
```

In `test_final_reply_rule.py` the functions `_envelope`, `_message` and `_reply` go, and in `test_language_lines_record_order.py` the functions `_env`, `_message` and `_reply`. Their calls take the new names:

```
perl -pi -e 's/\b_message\(/user_message(/g; s/\b_reply\(/model_reply(/g' tests/topologies/session/language_analysis/test_final_reply_rule.py tests/topologies/session/language_analysis/test_language_lines_record_order.py
```

With the imports of each, new:

```python
from written_turns import model_reply, user_message
```

9. **`views/turn_events.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The events that move a turn from one state to the next, built for a test that has no run."""

from __future__ import annotations

from substrate import Event


def turn_event(kind: str, **payload: object) -> Event:
    return Event(seq=0, kind=kind, schema="", producer=None, t=0.0, payload=payload)


def lifecycle_event(kind: str, producer_kind: str) -> Event:
    producer = {"kind": producer_kind, "instance": "i", "parent": None}
    return turn_event(kind, producer=producer)
```

In `test_turn_state_advance.py` the functions `_ev`, `_started` and `_lifecycle` go, and in `test_turn_state_view.py` the functions `_event` and `_lifecycle`. Their calls take the new names:

```
perl -pi -e 's/\b_started\(/lifecycle_event(PRODUCER_STARTED, /g; s/\b_lifecycle\(/lifecycle_event(/g; s/\b_ev\(/turn_event(/g; s/\b_event\(/turn_event(/g' tests/topologies/session/views/test_turn_state_advance.py tests/topologies/session/views/test_turn_state_view.py
```

With the imports of each, new:

```python
from turn_events import lifecycle_event, turn_event
```

10. **`prompt_assembly/user_bundles.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A guidance bundle of a person's own, written into the state folder of a test."""

from __future__ import annotations

from pathlib import Path


def write_bundle(home: Path, name: str, per_turn: str, methodology: str) -> None:
    folder = home / "bundles" / name
    folder.mkdir(parents=True)
    (folder / "bundle.toml").write_text(f'[bundle]\nname = "{name}"\n', encoding="utf-8")
    (folder / "per-turn.md").write_text(per_turn, encoding="utf-8")
    (folder / "methodology.md").write_text(methodology, encoding="utf-8")
```

In `test_changes_reach_next_prompt.py` and `test_reminder_line_and_session_changed.py` the function `_bundle` goes, and its calls take the new name:

```
perl -pi -e 's/\b_bundle\(tmp_path/write_bundle(tmp_path/g' tests/topologies/session/prompt_assembly/test_changes_reach_next_prompt.py tests/topologies/session/prompt_assembly/test_reminder_line_and_session_changed.py
```

With the imports of each, new:

```python
from user_bundles import write_bundle
```

11. **`tests/support/record_frames.py`**, at its end, new:

```python


def streamed_pieces(frames: list[dict[str, Any]]) -> list[tuple[str, int, bool]]:
    payloads = [recorded["payload"] for recorded in frames]
    return [(payload["chunk"], payload["offset"], payload["eof"]) for payload in payloads]
```

In `test_harness_reasoning_frames.py` and `test_respond_streaming_frames.py` the function `_shape` goes, and its calls take the new name:

```
perl -pi -e 's/\b_shape\(/streamed_pieces(/g' tests/topologies/session/test_harness_reasoning_frames.py tests/topologies/session/model_drivers/test_respond_streaming_frames.py
```

The line of each that imports from `support.record_frames` takes `streamed_pieces` too.

12. The imports nothing reads any more, and the format:

```
git add -A tests
git diff HEAD --name-only -z --diff-filter=AMR -- tests | xargs -0 uv run --project . ruff check --select F401 --fix --quiet
git diff HEAD --name-only -z --diff-filter=AMR -- tests | xargs -0 uv run --project . ruff format
git add -A tests
```

### Content assertions

- No file holds the copy that was taken from it:

```
sh -c '! grep -nE "^def _wait\(" tests/topologies/session/build_and_review_runs/test_callers_hold.py tests/topologies/session/build_and_review_runs/test_review.py tests/topologies/session/build_and_review_runs/test_run_table_ownership.py'
sh -c '! grep -nE "^def _shape\(" tests/topologies/session/test_harness_reasoning_frames.py tests/topologies/session/model_drivers/test_respond_streaming_frames.py'
sh -c '! grep -nE "^def _cleanup\(|^_TABLES\b" tests/topologies/session/test_background_notice.py tests/topologies/session/session_management/test_task_table_owner.py'
sh -c '! grep -nE "^def scratch_ws\(" tests/topologies/session/child_session_delegation/test_delegate_reaches_an_ended_or_vanished_session.py tests/topologies/session/child_session_delegation/test_delegate_via_standing_session.py tests/topologies/session/session_management/session_catalog/test_boot_scan_restart.py tests/topologies/session/session_management/session_catalog/test_name_collision.py'
sh -c '! grep -nE "^def (_open|_envelope|_env|_message|_reply|_ev|_event|_started|_lifecycle|_bundle)\(" tests/topologies/session/build_and_review_runs/test_run_table_ownership.py tests/topologies/session/session_management/test_task_table_owner.py tests/topologies/session/language_analysis/test_final_reply_rule.py tests/topologies/session/language_analysis/test_language_lines_record_order.py tests/topologies/session/views/test_turn_state_advance.py tests/topologies/session/views/test_turn_state_view.py tests/topologies/session/prompt_assembly/test_changes_reach_next_prompt.py tests/topologies/session/prompt_assembly/test_reminder_line_and_session_changed.py'
```

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests/topologies/session --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-1013.txt" -'
```

- `uv run --project . ruff check --isolated --select F811,F821,F401,F823 tests` returns 0

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest -k "not real_model" -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior of the app. The last command runs every test that lost a copy.

## rules

- 7: `tests/support/` is for helpers several folders share, and a fixture stands in the `conftest.py` of the folder whose tests take it. A helper of one folder stands in a module beside its tests.
- 12: the copies change for the same reason.
- 18: no list at the top of a file gathers what a test must clean up.

## done criteria

A change to how the session's tests wait for a run, open a session or write an event is made in one place.

## notes

`scratch_ws` of `support/serving.py` gives another folder, under `HOME`, for the tests of the server. The two stay apart, because the folders differ.

The fixture `_cleanup` of `test_run_table_ownership.py` stays: it stops runs and no other file has it.

`_shape` of `test_session_topology_order.py` stays: it gives the parts of a topology, and has only its name in common with the other two.

`_bundle` of `test_system_channel.py` writes a style and no reminder line, and stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Copies of a helper that go to one home: one concept.

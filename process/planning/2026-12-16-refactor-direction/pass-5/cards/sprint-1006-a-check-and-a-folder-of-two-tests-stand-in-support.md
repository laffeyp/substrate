---
id: 1006
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1006 — a check and a folder that two tests write stand in support

*Committed in substrate-ui. It is built after 1017 and before 1018.*

## scope

A test of the session routes and a test of the delegation each write the same check, that the turns of a record stand one after the other. A test of the session routes and a test of the sessions each make the same folder of repositories. Each helper gets one home in `tests/support/`, and the four tests import it.

## prerequisites

- 945, 952, 953 (the places of the four tests)
- 961, 962, 965, 971 (change the four tests)
- 1012 (changes `tests/support/session_turns.py`)
- 1013 (changes `test_delegate_via_standing_session.py`), 1014 (changes `test_plain_folder.py`)
- 1011, 1015, 1016, 1017 (this card runs after 1017, and takes the two files under `topologies/session/` as cards 1011 to 1017 leave them)
- 986–1005 (the check of the codes reads what they leave)

## context_files

- `../standards/python-form.md`, rules 7, 11, 12 and 16
- `../sdd-kit-3/AGENTS.md`
- `tests/support/session_turns.py`, as card 1012 leaves it
- `tests/backend/sessions/test_server_session_turn.py`, `tests/backend/sessions/test_create_in_a_plain_folder.py`
- `tests/topologies/session/child_session_delegation/test_delegate_via_standing_session.py`, as card 1013 leaves it
- `tests/topologies/session/session_management/test_plain_folder.py`, as card 1014 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name and by case.
- The check asks what both copies ask, and the folder holds what both copies write.

## artifact contract

### Files created

- `tests/support/workspace_folders.py`

### Files modified

- `tests/support/session_turns.py`
- the four tests under `context_files`

### Edits

Run from the root of the repository.

1. The names and cases of the tests, before anything changes:

```
uv run --project . python -m pytest tests/backend/sessions tests/topologies/session --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-1006.txt"
test -s "${TMPDIR:-/tmp}/tests-before-1006.txt"
```

2. **`tests/support/session_turns.py`**, at its end, new:

```python


def assert_turns_serialized(events: list[dict[str, Any]], turns: int) -> None:
    marks = [event for event in events if event["kind"] in ("UserMessage", "Returned")]
    kinds = [mark["kind"] for mark in marks]
    assert kinds == ["UserMessage", "Returned"] * turns, kinds
    indexes = [mark["payload"]["turn_index"] for mark in marks if mark["kind"] == "UserMessage"]
    assert indexes == list(range(indexes[0], indexes[0] + turns)), indexes
```

3. **`tests/support/workspace_folders.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Makes the folders a session is given as its workspace."""

from __future__ import annotations

from pathlib import Path


def folder_of_repositories(tmp_path: Path) -> Path:
    root = tmp_path / "projects"
    (root / "one" / ".git").mkdir(parents=True)
    (root / "notes.md").write_text("loose material\n")
    return root
```

4. **`tests/backend/sessions/test_server_session_turn.py`** and **`tests/topologies/session/child_session_delegation/test_delegate_via_standing_session.py`**. In both the function `_assert_turns_serialized` goes, whole. With the imports of both, new, joined to the line of `support.session_turns` where the file has one:

```python
from support.session_turns import assert_turns_serialized
```

5. **`tests/backend/sessions/test_create_in_a_plain_folder.py`** and **`tests/topologies/session/session_management/test_plain_folder.py`**. In both the function `_folder_of_repositories` goes, whole. With the imports of both, new:

```python
from support.workspace_folders import folder_of_repositories
```

6. The calls, the imports left over, the format, the new file known to git:

```
FILES="tests/backend/sessions/test_server_session_turn.py tests/backend/sessions/test_create_in_a_plain_folder.py tests/topologies/session/child_session_delegation/test_delegate_via_standing_session.py tests/topologies/session/session_management/test_plain_folder.py"
perl -pi -e 's/\b_(assert_turns_serialized|folder_of_repositories)\(/$1(/g' $(echo $FILES)
uv run --project . ruff check --select F401 --fix --quiet $(echo $FILES)
uv run --project . ruff format $(echo $FILES) tests/support/session_turns.py tests/support/workspace_folders.py
git add tests/support/workspace_folders.py
```

### Content assertions

- Each helper is written once: `test "$(git grep -nE 'def _?(assert_turns_serialized|folder_of_repositories)\(' -- tests | wc -l)" -eq 2`
- Four tests import them: `test "$(git grep -lE '^from support\.(session_turns import .*assert_turns_serialized|workspace_folders import folder_of_repositories)' -- tests | wc -l)" -eq 4`
- The same tests and cases are collected:

```
bash -c 'uv run --project . python -m pytest tests/backend/sessions tests/topologies/session --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-1006.txt" -'
```

- No test of the server, the command line or the scripts, and no helper or fixture, breaks one of the five codes card 1018 turns on: `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select S110,BLE001,N806,ANN401,SLF001 tests/support tests/fixtures tests/command_line tests/backend tests/scripts` returns 0
- An ignore of one of the five in these folders has its reason on its line, but for the two that get theirs in 1018:

```
test "$(git grep -lE 'noqa: [A-Z0-9, ]*(S110|BLE001|N806|ANN401|SLF001)[A-Z0-9, ]*$' -- tests/support tests/fixtures tests/command_line tests/backend tests/scripts | sort | tr '\n' ' ')" = "tests/backend/sessions/test_server_session_sse.py tests/support/run_windows.py "
```

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/sessions/test_server_session_turn.py tests/backend/sessions/test_create_in_a_plain_folder.py tests/topologies/session/child_session_delegation/test_delegate_via_standing_session.py tests/topologies/session/session_management/test_plain_folder.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app.

## rules

- 7: `tests/support/` is for helpers that several folders share, and each module is named for what it holds.
- 12: both copies of each helper have the same body, and change for the same reason.
- 16: the events have the type that the readers of a record give them.

## done criteria

Each of the two helpers stands once, and no file of these five folders breaks `S110`, `BLE001`, `N806`, `ANN401` or `SLF001`.

## notes

Cards 1011, 1012, 1013 and 1015 ask for 986 to 1005 before them. This card comes after them, because it changes files that 1012, 1013 and 1014 change, and before 1018, which asks for it.

`build_workspace_of_repositories` of `tests/fixtures/workspace_builder.py` makes another folder: a repository with a commit and a change. The two tests need one that only looks like a repository, and they name what stands in it.

If ruff names a file of the five folders, an earlier card left a finding. The builder stops there, as checklist E4 says.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two helpers that go to their shared home: one concept.

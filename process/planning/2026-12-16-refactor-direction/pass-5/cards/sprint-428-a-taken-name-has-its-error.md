---
id: 428
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 428 — a taken name has its error

*Committed in substrate-ui.*

## scope

`topologies/session/session_management/session_catalog/exceptions.py` holds `NameCollisionError`, with the name, the session that has it, and its text. `name_index.py` defines no error, and the three routes and four tests that read it follow.

## prerequisites

- 419, 425 (change `daemon/sessions/routes_agent.py`)
- 427 (changes `daemon/sessions/routes_edit.py`, `.importlinter` and `tests/orchestration/test_modules_import_alone.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Errors, internal code, tooling"
- `topologies/session/session_management/session_catalog/name_index.py`
- `daemon/sessions/routes_agent.py`, `routes_edit.py`, `routes_open.py`
- `.importlinter`, the contracts `session-layers` and `members-topologies-session-session_management-session_catalog`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `name`, `existing_session_id` and the text stay.
- Both routes that answer a taken name still answer 409 with `existing_session_id`, and `/api/agent` still turns to the session that has the name.

## artifact contract

### Files created

- `topologies/session/session_management/session_catalog/exceptions.py`

### Files modified

- `topologies/session/session_management/session_catalog/name_index.py`
- by the command: `daemon/sessions/routes_agent.py`, `routes_edit.py`, `routes_open.py`, and in `tests/orchestration/registry/` `test_catalog.py`, `test_name_collision.py`, `test_name_index.py`, `test_registry_core.py`
- `.importlinter`, two lines
- `tests/orchestration/test_modules_import_alone.py`, one line of its list
- `WORKING_AGREEMENT.md`, one row and a new one

### Edits

1. **`exceptions.py`** of the package, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error of a session's name that another session has."""

from __future__ import annotations


class NameCollisionError(Exception):
    def __init__(self, name: str, existing_session_id: str) -> None:
        super().__init__(f"session name {name!r} already taken by {existing_session_id!r}")
        self.name = name
        self.existing_session_id = existing_session_id
```

2. **`name_index.py`**, line 14. Old:

```python
from topologies.session.session_management.session_catalog.manifest_file import atomic_write_json
```

New:

```python
from topologies.session.session_management.session_catalog.exceptions import NameCollisionError
from topologies.session.session_management.session_catalog.manifest_file import atomic_write_json
```

Lines 20–26. The class goes:

```python
class NameCollision(Exception):
    def __init__(self, name: str, existing_session_id: str) -> None:
        super().__init__(f"session name {name!r} already taken by {existing_session_id!r}")
        self.name = name
        self.existing_session_id = existing_session_id


```

3. The readers and the name:

```
git grep -lzP '\bNameCollision\b' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' |
  xargs -0 perl -pi -e 's/\bsession_catalog\.name_index import NameCollision\b/session_catalog.exceptions import NameCollisionError/; s/\bNameCollision\b/NameCollisionError/g'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
```

4. **`.importlinter`**. In `session-layers`. Old:

```ini
session_management.session_catalog.end_callbacks : session_management.session_catalog.manifest :
```

New:

```ini
session_management.session_catalog.end_callbacks : session_management.session_catalog.exceptions : session_management.session_catalog.manifest :
```

In the contract of the members. Old:

```ini
	catalog : end_callbacks : manifest : manifest_edits : manifest_file : name_index : record_status : status_buckets
```

New:

```ini
	catalog : end_callbacks : exceptions : manifest : manifest_edits : manifest_file : name_index : record_status : status_buckets
```

5. **`tests/orchestration/test_modules_import_alone.py`**. Old:

```python
        "topologies.session.session_management.session_catalog.end_callbacks",
```

New:

```python
        "topologies.session.session_management.session_catalog.end_callbacks",
        "topologies.session.session_management.session_catalog.exceptions",
```

6. **`WORKING_AGREEMENT.md`**, the row of the name index. Old:

```
| `NameIndex`, `NameCollision`: the name index
```

New:

```
| `NameIndex`: the name index
```

In the same row. Old:

```
a taken name raises `NameCollision` naming the first session.
```

New:

```
a taken name raises `NameCollisionError` naming the first session.
```

Below that row, a new one:

```
| The error of a name that is taken: `NameCollisionError` | `topologies/session/session_management/session_catalog/exceptions.py` | Carries the `name` and the `existing_session_id` that has it, which the routes put in their 409. Writes no state. |
```

### Content assertions

- `sh -c '! git grep -nP "\bNameCollision\b" -- "*.py" WORKING_AGREEMENT.md ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! git grep -nE "name_index import NameCollisionError" -- "*.py"'`
- `sh -c '! grep -nE "^class .*(Exception|Error)\)" topologies/session/session_management/session_catalog/name_index.py'`

### Command exit codes

- `uv run --project . ruff check topologies daemon tests/orchestration` returns 0
- `uv run --project . ruff format --check topologies daemon tests/orchestration` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400 topologies/session/session_management/session_catalog/exceptions.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/session_catalog/exceptions.py topologies/session/session_management/session_catalog/name_index.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/registry tests/test_server_session_by_name.py tests/test_server_session_create.py tests/test_server_session_patch.py tests/test_server_agent_compat.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_name_collision.py` starts ten threads for one name, and reads in nine of the errors the session that won.

## rules

- 6: the package's error stands in its errors module, and its name ends in `Error`.
- 9: the module is in the layer of the one it leaves.

## done criteria

`session_catalog/` defines its error in `exceptions.py` and nowhere else.

## notes

The entry of `scripts/dead_code_baseline.json` for `name_index.py` is of `__exit__`, which stays. `session_patch` catches every exception to find this one; `backend` has its body.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One home and its old place, seven readers by one command, one concept.

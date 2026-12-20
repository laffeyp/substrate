---
id: 429
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 429 — the errors of a turn have their module

*Committed in substrate-ui.*

## scope

`topologies/session/turn_execution/exceptions.py` holds the four errors of a turn: `SessionEndedMidTurnError`, `SessionBusyError`, `FreshSessionRequiresUserMessageError` and `TornRecordOnResumeError`. `dispatcher.py` defines none, and every importer follows.

## prerequisites

- 408, 419, 422, 425, 428 (change the importers)
- 428 (changes `.importlinter` and `tests/orchestration/test_modules_import_alone.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Errors, internal code, tooling"
- `topologies/session/turn_execution/dispatcher.py`
- `topologies/session/session_records/damage.py`
- `.importlinter`, the contracts `session-layers` and `members-topologies-session-turn_execution`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `SessionBusyError` stays a `TimeoutError`.
- `TornRecordOnResumeError` keeps `session_id`, `record_root`, `cause` and its text.
- `refuse_torn_record` stays in `dispatcher.py`: it changes the catalog and builds the error.

## artifact contract

### Files created

- `topologies/session/turn_execution/exceptions.py`

### Files modified

- `topologies/session/turn_execution/dispatcher.py`
- by the command, every `.py` file that names one of the four: `daemon/application_services/shutdown.py`, `daemon/sessions/routes_agent.py`, `daemon/sessions/routes_turn.py`, `daemon/workspace/routes_write.py`, `topologies/session/child_session_delegation/delegate_tool.py`, `topologies/session/session_management/ending.py`, and in `tests/` `test_delegate_reaches_an_ended_or_vanished_session.py`, `test_registry_consolidated.py`, `test_turn_lock_timeout.py`, `test_session_ending.py`, `test_program_stop.py`, `test_dispatcher.py`, `test_server_shutdown_skips_fresh_sessions.py` and `test_session_registry_first_turn_uses_run.py`
- `.importlinter`, two lines
- `tests/orchestration/test_modules_import_alone.py`, one line of its list
- `WORKING_AGREEMENT.md`, two rows and a new one

### Edits

1. **`exceptions.py`** of the package, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors a turn ends in: the session went, is busy, is new, or has a damaged record."""

from __future__ import annotations

from pathlib import Path

from topologies.session.session_records.damage import damage_words


class SessionEndedMidTurnError(Exception):
    pass


class SessionBusyError(TimeoutError):
    pass


class FreshSessionRequiresUserMessageError(Exception):
    pass


class TornRecordOnResumeError(Exception):
    def __init__(self, session_id: str, record_root: Path, cause: BaseException) -> None:
        super().__init__(
            f"{damage_words(cause)} Nothing was written to it. "
            f"A new session can be opened; this one can be deleted."
        )
        self.session_id = session_id
        self.record_root = record_root
        self.cause = cause
```

2. **`dispatcher.py`**, its docstring. Old:

```python
"""A turn on a session: first turn or later, the torn-record refusal, the status flips and the
topology factory, with the four exceptions a turn raises."""
```

New:

```python
"""A turn on a session: first turn or later, the torn-record refusal, the status flips and the
topology factory."""
```

Line 18. The import goes:

```python
from topologies.session.session_records.damage import damage_words
```

Line 21. Old:

```python
from topologies.session.turn_execution import threads
```

New:

```python
from topologies.session.turn_execution import threads
from topologies.session.turn_execution.exceptions import (
    FreshSessionRequiresUserMessageError,
    SessionBusyError,
    SessionEndedMidTurnError,
    TornRecordOnResumeError,
)
```

Lines 34–55. The four classes go:

```python
class SessionEndedMidTurn(Exception):
    pass


class SessionBusy(TimeoutError):
    pass


class FreshSessionRequiresUserMessage(Exception):
    pass


class TornRecordOnResume(Exception):
    def __init__(self, session_id: str, record_root: Path, cause: BaseException) -> None:
        super().__init__(
            f"{damage_words(cause)} Nothing was written to it. "
            f"A new session can be opened; this one can be deleted."
        )
        self.session_id = session_id
        self.record_root = record_root
        self.cause = cause


```

3. **`WORKING_AGREEMENT.md`**, the row of `TurnDispatcher`. Old:

```
`SessionTopologyFactory`, and the four exceptions of a turn `SessionEndedMidTurn`, `SessionBusy`, `FreshSessionRequiresUserMessage`, `TornRecordOnResume` |
```

New:

```
`SessionTopologyFactory`, and `refuse_torn_record` |
```

Below that row, a new one:

```
| The errors of a turn: `SessionEndedMidTurnError`, `SessionBusyError`, `FreshSessionRequiresUserMessageError`, `TornRecordOnResumeError` | `topologies/session/turn_execution/exceptions.py` | The session went while the turn waited; another turn held its lock past the limit; a first turn that is no message; a damaged record, with the words `damage_words` gives it. Writes no state. |
```

4. The names, in the code and in the two rows:

```
git grep -lzP '\b(SessionEndedMidTurn|SessionBusy|FreshSessionRequiresUserMessage|TornRecordOnResume)\b' -- '*.py' WORKING_AGREEMENT.md ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' |
  xargs -0 perl -pi -e 's/\bturn_execution\.dispatcher import (?=(?:SessionEndedMidTurn|SessionBusy|FreshSessionRequiresUserMessage|TornRecordOnResume)\b)/turn_execution.exceptions import /; s/\b(SessionEndedMidTurn|SessionBusy|FreshSessionRequiresUserMessage|TornRecordOnResume)\b/$1Error/g'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
```

5. **`.importlinter`**. In `session-layers`. Old:

```ini
	turn_execution.dispatcher : turn_execution.handles : turn_execution.queue : turn_execution.threads
```

New:

```ini
	turn_execution.dispatcher : turn_execution.exceptions : turn_execution.handles : turn_execution.queue : turn_execution.threads
```

In the contract of the members. Old:

```ini
	dispatcher : handles : queue : runtime_setup : threads
```

New:

```ini
	dispatcher : exceptions : handles : queue : runtime_setup : threads
```

6. **`tests/orchestration/test_modules_import_alone.py`**. Old:

```python
        "topologies.session.turn_execution.dispatcher",
```

New:

```python
        "topologies.session.turn_execution.dispatcher",
        "topologies.session.turn_execution.exceptions",
```

### Content assertions

- `sh -c '! git grep -nP "\b(SessionEndedMidTurn|SessionBusy|FreshSessionRequiresUserMessage|TornRecordOnResume)\b" -- "*.py" WORKING_AGREEMENT.md ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! git grep -nP "turn_execution\.dispatcher import \w+Error" -- "*.py"'`
- `sh -c '! grep -nE "^class .*(Exception|Error)\)|damage_words" topologies/session/turn_execution/dispatcher.py'`

### Command exit codes

- `uv run --project . ruff check daemon topologies tests` returns 0
- `uv run --project . ruff format --check daemon topologies tests` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400 topologies/session/turn_execution/exceptions.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/turn_execution/exceptions.py topologies/session/turn_execution/dispatcher.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest tests/test_damage_inside_a_record.py tests/test_server_session_end.py tests/test_server_session_turn.py tests/test_file_written_route.py tests/test_server_agent_compat.py tests/orchestration/registry/test_append_event.py -q -p no:cacheprovider'` returns 0

## observation contract

`test_damage_inside_a_record.py` damages a record and reads the words of the 410 a turn, an end and a save answer. `test_program_stop.py` sorts a busy and a fresh session into their counts.

## rules

- 6: the package's errors stand in its errors module, and each name ends in `Error`.
- 9: the module reads `damage_words`, so it stands in the layer of the dispatcher, above `session_records.damage`, and not in the layer of the session's own errors.

## done criteria

`turn_execution/` defines its errors in `exceptions.py` and nowhere else.

## notes

Three docstrings of tests name a class and take its new name with the rest. Their tales of sprints wait for `app-tests-session` and `app-tests-daemon`.

`SESSION_ENDED_MID_TURN`, the word a route answers with, is a constant of `daemon/sessions/lifecycle.py` and stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One home and its old place, the readers by one command, one concept.

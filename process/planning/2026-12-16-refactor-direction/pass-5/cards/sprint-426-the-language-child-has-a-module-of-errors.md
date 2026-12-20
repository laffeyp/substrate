---
id: 426
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 426 — the language child has a module of errors

*Committed in substrate-ui.*

## scope

`topologies/session/language_analysis/exceptions.py` holds `ChildAbandonedError`, `ChildrenStoppedError` and `ChildDiedError`. `child_process.py` defines none, `views_cache.py` and the language route follow, and the test that reads the text of a fault reads the new name.

## prerequisites

- 410, 419 (change `tests/test_language_in_child_722.py` and the list of modules)
- 425 (changes `.importlinter` and `tests/orchestration/test_modules_import_alone.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Errors, internal code, tooling"
- `topologies/session/language_analysis/child_process.py`, `views_cache.py`
- `daemon/sessions/language.py`
- `tests/test_language_in_child_722.py`
- `.importlinter`, every contract that names `language_analysis`

## signal contract

### Emits

- `SERVER_FAULTED` with `error_type` `ChildDiedError` or `ChildrenStoppedError`, where it said `ChildDied` or `ChildrenStopped`. The tag and its fields do not change.

### Consumes

- the files under `context_files`

### Invariants

- A request that is gone gets no answer, as today. A child that dies, and a daemon that stops, answer 500.
- The words after the name of the class do not change.

## artifact contract

### Files created

- `topologies/session/language_analysis/exceptions.py`

### Files modified

- `topologies/session/language_analysis/child_process.py`
- by the command: `views_cache.py`, `daemon/sessions/language.py`, `tests/test_language_in_child_722.py`
- `.importlinter`, five places
- `tests/orchestration/test_modules_import_alone.py`, one line of its list
- `WORKING_AGREEMENT.md`, one row and a new one

### Edits

1. **`topologies/session/language_analysis/exceptions.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors of a language view: its request is gone, the daemon is stopping, or its child died."""

from __future__ import annotations


class ChildAbandonedError(Exception):
    pass


class ChildrenStoppedError(Exception):
    pass


class ChildDiedError(Exception):
    pass
```

2. **`child_process.py`**, line 40. Old:

```python
from topologies.session.language_analysis.view import language_view
```

New:

```python
from topologies.session.language_analysis.exceptions import (
    ChildAbandonedError,
    ChildDiedError,
    ChildrenStoppedError,
)
from topologies.session.language_analysis.view import language_view
```

Lines 54–64. The three classes go, with their two `noqa`:

```python
class ChildAbandoned(Exception):  # noqa: N818 — a signal to the caller, not an error to report
    pass


class ChildrenStopped(Exception):  # noqa: N818 — as above: the daemon is stopping
    pass


class ChildDied(Exception):
    pass


```

3. The importers and the names:

```
perl -pi -e 's/\blanguage_analysis\.child_process import ChildAbandoned\b/language_analysis.exceptions import ChildAbandonedError/; s/\b(ChildAbandoned|ChildrenStopped|ChildDied)\b/$1Error/g' topologies/session/language_analysis/child_process.py topologies/session/language_analysis/views_cache.py daemon/sessions/language.py tests/test_language_in_child_722.py
uv run --project . ruff format topologies/session/language_analysis daemon/sessions/language.py tests/test_language_in_child_722.py
```

4. **`.importlinter`**. In `session-layers`. Old:

```ini
	language_analysis.child_process : language_analysis.lines :
```

New:

```ini
	language_analysis.child_process : language_analysis.exceptions : language_analysis.lines :
```

In `session-language-layers`. Old:

```ini
	producer : view : lines : settings : views_cache : child_process
```

New:

```ini
	producer : view : lines : settings : views_cache : child_process : exceptions
```

In `members-topologies-session-language_analysis`. Old:

```ini
	child_process : lines : producer : settings : text_measurement : view : views_cache
```

New:

```ini
	child_process : exceptions : lines : producer : settings : text_measurement : view : views_cache
```

In the two contracts that name each module of the integration, `language-integration-not-peer-capabilities` and `peer-capabilities-not-language-integration`:

```
perl -pi -e 's/^(\ttopologies\.session\.language_analysis\.)child_process$/$1child_process\n$1exceptions/' .importlinter
```

5. **`tests/orchestration/test_modules_import_alone.py`**. Old:

```python
        "topologies.session.language_analysis.child_process",
```

New:

```python
        "topologies.session.language_analysis.child_process",
        "topologies.session.language_analysis.exceptions",
```

6. **`WORKING_AGREEMENT.md`**, the row of `views_cache.py`. Old:

```
raises `ChildAbandoned` when the request is gone and `ChildrenStopped` when the daemon stops.
```

New:

```
raises `ChildAbandonedError` when the request is gone and `ChildrenStoppedError` when the daemon stops.
```

Below that row, a new one:

```
| The errors of a language view: `ChildAbandonedError`, `ChildrenStoppedError`, `ChildDiedError` | `topologies/session/language_analysis/exceptions.py` | The request is gone and gets no answer; the daemon is stopping; the child ended with neither a view nor an error. Writes no state. |
```

### Content assertions

- `sh -c '! git grep -nP "\b(ChildAbandoned|ChildrenStopped|ChildDied)\b" -- "*.py" WORKING_AGREEMENT.md ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! git grep -n "noqa: N818" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c 'test "$(grep -c "language_analysis.exceptions" .importlinter)" -eq 3'`
- `grep -q 'startswith("ChildDiedError: the language child ended with code 3")' tests/test_language_in_child_722.py`

### Command exit codes

- `uv run --project . ruff check topologies daemon tests/test_language_in_child_722.py tests/orchestration/test_modules_import_alone.py` returns 0
- `uv run --project . ruff format --check topologies daemon tests/test_language_in_child_722.py tests/orchestration/test_modules_import_alone.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400 topologies/session/language_analysis/exceptions.py topologies/session/language_analysis/child_process.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/language_analysis/exceptions.py topologies/session/language_analysis/child_process.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_language_in_child_722.py tests/test_language_route_168.py tests/test_language_shift_route_172.py tests/test_session_language_single_flight.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_language_in_child_722.py` starts real children on a served daemon: one that ends with code 3 answers 500 with `ChildDiedError: the language child ended with code 3`, one whose request hangs up is killed, and one that runs when the daemon stops answers 500.

## rules

- 6: the package's errors stand in its errors module, and each name ends in `Error`.
- 9: the module stands beside `child_process` in both contracts, as the form says.

## done criteria

`language_analysis/` defines its errors in `exceptions.py` and nowhere else, and no `noqa` keeps a name without `Error`.

## notes

No code of the app looks for a class by its name in an answer: a search of `web/`, `electron/` and `harness/` finds none of the three.

The two forbidden contracts name each module of the integration so that none is left out; the errors were in one of them before, so the new module joins both lists.

`ChildDied` and `ChildrenStopped` are also the names old traces hold; a trace is read by its tag, and the old ones stay as they are.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One home and its old place, three readers by one command, one concept.

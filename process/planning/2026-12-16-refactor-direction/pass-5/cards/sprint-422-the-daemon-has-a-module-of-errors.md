---
id: 422
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 422 — the daemon has a module of errors

*Committed in substrate-ui.*

## scope

`daemon/exceptions.py` holds the two errors a request's body raises, `BodyTooLargeError` and `BadContentLengthError`. `exchange.py` defines none, and the two route modules that catch one import it from there.

## prerequisites

- 415, 419 (change `daemon/exchange.py` and `daemon/workspace/routes_write.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Errors, internal code, tooling"
- `daemon/exchange.py`
- `daemon/workspace/routes_search.py`, `daemon/workspace/routes_write.py`
- `.importlinter`, the contract `daemon-layers`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both errors stay a `ValueError`, so a caller that catches that still does.
- A body over the cap answers 413, and a `Content-Length` that is no integer answers 400 with the same words.

## artifact contract

### Files created

- `daemon/exceptions.py`

### Files modified

- `daemon/exchange.py`
- by the command: `daemon/workspace/routes_search.py`, `daemon/workspace/routes_write.py`
- `.importlinter`, one line
- `WORKING_AGREEMENT.md`, one row and a new one

### Edits

**`daemon/exceptions.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors a request's body raises: it is too large, or its length is not a number."""

from __future__ import annotations


class BodyTooLargeError(ValueError):
    pass


class BadContentLengthError(ValueError):
    pass
```

**`daemon/exchange.py`**, as cards 415 and 419 leave it. The two classes go:

```python
class BodyTooLarge(ValueError):
    pass


class BadContentLength(ValueError):
    pass


```

Line 21 of `c8944615`. Old:

```python
from daemon import waits
from daemon.paths import WEB
```

New:

```python
from daemon import waits
from daemon.exceptions import BadContentLengthError, BodyTooLargeError
from daemon.paths import WEB
```

**The importers and the names:**

```
perl -pi -e 's/^from daemon\.exchange import BodyTooLarge, Exchange$/from daemon.exceptions import BodyTooLargeError\nfrom daemon.exchange import Exchange/; s/\b(BodyTooLarge|BadContentLength)\b/$1Error/g' daemon/exchange.py daemon/workspace/routes_search.py daemon/workspace/routes_write.py
uv run --project . ruff format daemon/exceptions.py daemon/exchange.py daemon/workspace/routes_search.py daemon/workspace/routes_write.py
```

**`.importlinter`**, the last line of `daemon-layers`. Old:

```ini
	(trace) | (paths) | (text_forms) | (waits)
```

New:

```ini
	(trace) | (paths) | (text_forms) | (waits) | (exceptions)
```

**`WORKING_AGREEMENT.md`**, the row of `daemon/exchange.py`. Old:

```
Interface: `BodyTooLarge`, `Exchange` (the members
```

New:

```
Interface: `Exchange` (the members
```

Below that row, a new one:

```
| The daemon: the errors of a request's body: `BodyTooLargeError`, `BadContentLengthError` | `daemon/exceptions.py` | `Exchange.read_json_body` and `declared_length` raise them; the routes answer 413 and 400. Writes no state. |
```

### Content assertions

- `sh -c '! git grep -nP "\b(BodyTooLarge|BadContentLength)\b" -- "*.py" WORKING_AGREEMENT.md ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! grep -nE "^class .*(Exception|Error)\)" daemon/exchange.py'`
- `grep -q '^from daemon.exceptions import BodyTooLargeError$' daemon/workspace/routes_search.py`
- `grep -q '^from daemon.exceptions import BodyTooLargeError$' daemon/workspace/routes_write.py`

### Command exit codes

- `uv run --project . ruff check daemon` returns 0
- `uv run --project . ruff format --check daemon` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400 daemon/exceptions.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check daemon/exceptions.py daemon/exchange.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_server_security_boundary_110.py tests/test_handler_dispatch.py tests/test_server_faults.py tests/test_file_routes_search.py tests/test_file_routes_write.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The tests ask a served daemon for each answer.

## rules

- 6: the package's errors stand in its errors module, and each name ends in `Error`.
- 9: the module is in the lowest layer of the daemon, for it imports none of the others.

## done criteria

The modules of `daemon/` outside `workspace/` define no error but in `exceptions.py`.

## notes

The form names two contracts that list every module of the session. `daemon-layers` names each module of the daemon too, so the new one gets its place there: below `exchange`, which imports it.

`git add daemon/exceptions.py` before the gates that list tracked files.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One home and its old place, two importers by one command, one concept.

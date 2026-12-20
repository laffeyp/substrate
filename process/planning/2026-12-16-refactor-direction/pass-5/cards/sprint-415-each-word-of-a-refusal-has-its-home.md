---
id: 415
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 415 — each word of a refusal has its home

*Committed in substrate-ui.*

## scope

`daemon/exchange.py` defines `RECORD_TORN`, and `daemon/sessions/lifecycle.py` defines `SESSION_DELETED`, `SESSION_ENDED_MID_TURN` and `FRESH_SESSION_NEVER_OPENED`. `session_errors.py` takes the four from there until its importers have moved.

## prerequisites

- 1145 (the app's commit hook and mypy read the installed packages)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, the row of `session_errors.py`
- `session_errors.py`
- `daemon/exchange.py`
- `daemon/sessions/lifecycle.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The four strings are those of today, because the window compares them: `"record_torn"`, `"session_deleted"`, `"session_ended_mid_turn"`, `"fresh_session_never_opened"`.
- Every importer of `session_errors` still finds the five names.

## artifact contract

### Files created

- none

### Files modified

- `daemon/exchange.py`, `daemon/sessions/lifecycle.py`
- `session_errors.py`, reduced to its re-export

### Edits

Line numbers are those of `c8944615`.

**`daemon/exchange.py`**, lines 16–19. Old:

```python
import msgspec
from session_errors import RECORD_TORN
from signals_gen import Signal
from substrate_boundary import api
```

New:

```python
import msgspec
from signals_gen import Signal
from substrate_boundary import api
```

Line 30. Old:

```python
_MAX_BODY_BYTES = 4 * 1024 * 1024
```

New:

```python
_MAX_BODY_BYTES = 4 * 1024 * 1024
RECORD_TORN = "record_torn"
```

**`daemon/sessions/lifecycle.py`**, line 3. Old:

```python
"""The daemon's config."""
```

New:

```python
"""The daemon's config, and the words its session routes answer an ended or deleted session with."""
```

Line 10. Old:

```python
from substrate_boundary import api
```

New:

```python
from substrate_boundary import api

SESSION_DELETED = "session_deleted"
SESSION_ENDED_MID_TURN = "session_ended_mid_turn"
FRESH_SESSION_NEVER_OPENED = "fresh_session_never_opened"
```

**`session_errors.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of the words the session routes answer with, kept for the modules that import it."""

from __future__ import annotations

from daemon.exchange import RECORD_TORN
from daemon.sessions.lifecycle import (
    FRESH_SESSION_NEVER_OPENED,
    SESSION_DELETED,
    SESSION_ENDED_MID_TURN,
)
from substrate_boundary import SESSION_ENDED_MID_DELEGATE

__all__ = [
    "FRESH_SESSION_NEVER_OPENED",
    "RECORD_TORN",
    "SESSION_DELETED",
    "SESSION_ENDED_MID_DELEGATE",
    "SESSION_ENDED_MID_TURN",
]
```

### Content assertions

- `uv run --project . python -c 'import session_errors as words; from daemon.exchange import RECORD_TORN; from daemon.sessions import lifecycle; assert (RECORD_TORN, lifecycle.SESSION_DELETED, lifecycle.SESSION_ENDED_MID_TURN, lifecycle.FRESH_SESSION_NEVER_OPENED) == ("record_torn", "session_deleted", "session_ended_mid_turn", "fresh_session_never_opened"); assert len(words.__all__) == 5 and all(isinstance(getattr(words, name), str) for name in words.__all__)'`

### Command exit codes

- `uv run --project . ruff check daemon/exchange.py daemon/sessions/lifecycle.py session_errors.py` returns 0
- `uv run --project . ruff format --check daemon/exchange.py daemon/sessions/lifecycle.py session_errors.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check daemon/exchange.py daemon/sessions/lifecycle.py session_errors.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_server_session_410_after_end.py tests/test_damage_inside_a_record.py tests/test_server_session_delete.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_damage_inside_a_record.py` and `test_server_session_410_after_end.py` read the words in the answers of a running daemon.

## rules

- 7: a constant is in the module it configures. `exchange.py` writes `RECORD_TORN`; the three words of `lifecycle.py` are answered by several route modules.
- 16: each word is written once.

## done criteria

Each of the four words is defined in the daemon, where the form puts it.

## notes

The form gives every place. The old docstring told each side to add a word to `session_errors.py`; nothing of it is left to say.

Three files change, as a move changes them: the two homes, and the old place reduced to its re-export (checklist B3).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two homes and the old place, one concept.

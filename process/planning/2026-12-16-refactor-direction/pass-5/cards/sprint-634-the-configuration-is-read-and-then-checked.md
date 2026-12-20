---
id: 634
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 634 — the configuration is read and then checked

*Committed in substrate-ui.*

## scope

In `backend/sessions/lifecycle.py` one function reads the `[session]` section of the configuration and another takes the queue's cap from it. `backend/sessions/language.py` names its exchange in full and has no branch for an app without sessions.

## prerequisites

- 415, 419 (change `lifecycle.py`)
- 426 (changes `language.py`)
- 616 (changes the call in `server.py`), 618 (an app always has its sessions)
- 633 (changes `scripts/baselines/names.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/sessions/lifecycle.py`, as card 419 leaves it
- `backend/sessions/language.py`, as card 426 leaves it
- `server.py`, its call of `load_daemon_config`
- `tests/test_server_session_queue_cap.py`, `tests/test_language_in_child_722.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `load_daemon_config` gives `{"turn_queue_cap": <a number>}`, 4 when no file, no section or no whole number of 1 or more says another.
- A file that cannot be read or parsed prints the line it prints today.
- The language route answers 404, 410 and the two views as before, and writes nothing to a client that is gone.

## artifact contract

### Files created

- none

### Files modified

- `backend/sessions/lifecycle.py`, `backend/sessions/language.py`, each whole
- `scripts/baselines/names.json`; `WORKING_AGREEMENT.md`, one row

### Edits

1. **`backend/sessions/lifecycle.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The daemon's config, and the words its session routes answer an ended or deleted session with."""

from __future__ import annotations

import tomllib
from pathlib import Path

from substrate import describe_error, substrate_home

SESSION_DELETED = "session_deleted"
SESSION_ENDED_MID_TURN = "session_ended_mid_turn"
FRESH_SESSION_NEVER_OPENED = "fresh_session_never_opened"

_DEFAULT_TURN_QUEUE_CAP = 4


def _session_section(path: Path) -> dict[str, object]:
    if not path.exists():
        return {}
    try:
        with path.open("rb") as file:
            section = tomllib.load(file).get("session")
    except (OSError, tomllib.TOMLDecodeError) as exc:
        print(f"daemon config at {path}: {describe_error(exc)}; using defaults", flush=True)
        return {}
    return section if isinstance(section, dict) else {}


def load_daemon_config(config_path: Path | None = None) -> dict[str, int]:
    path = config_path if config_path is not None else substrate_home() / "config.toml"
    cap = _session_section(path).get("turn_queue_cap")
    if isinstance(cap, int) and cap >= 1:
        return {"turn_queue_cap": cap}
    return {"turn_queue_cap": _DEFAULT_TURN_QUEUE_CAP}
```

2. **`backend/sessions/language.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The language view's route: the answers a session's language request gets."""

from __future__ import annotations

from pathlib import Path

from substrate import CRCMismatchError, RecordGapError

from backend.exchange import Exchange
from topologies.session.language_analysis.exceptions import ChildAbandonedError
from topologies.session.language_analysis.views_cache import empty_language_view
from topologies.session.session_records.damage import damage_words

LANGUAGE_WAIT_S = 0.25


def session_language(exchange: Exchange, session_id: str) -> None:
    manifest = exchange.app.sessions.catalog.get(session_id)
    if manifest is None:
        exchange.error(404, f"unknown session_id {session_id!r}")
        return
    if not manifest.language:
        exchange.json(empty_language_view())
        return
    try:
        view = exchange.app.language_views.view(
            Path(manifest.record_root), exchange.client_hung_up, LANGUAGE_WAIT_S
        )
    except ChildAbandonedError:
        return
    except (RecordGapError, CRCMismatchError) as exc:
        exchange.record_torn(damage_words(exc))
        return
    exchange.json(view)
```

3. The baseline:

```
perl -ni -e 'print unless m{"substrate-ui/backend/sessions/language\.py"}' scripts/baselines/names.json
```

4. **`WORKING_AGREEMENT.md`**, the row of `backend/sessions/language.py`. Old:

```
it keeps the 503, the 404 and the language-off answer,
```

New:

```
it keeps the 404 and the language-off answer,
```

### Content assertions

- `sh -c '! grep -nE "\bAny\b|^    import " backend/sessions/lifecycle.py'`
- `uv run --project . python -c 'from pathlib import Path; from backend.sessions.lifecycle import load_daemon_config as load; assert load(Path("no/such.toml")) == {"turn_queue_cap": 4}'`

### Command exit codes

- `uv run --project . ruff check backend/sessions` returns 0
- `uv run --project . ruff format --check backend/sessions` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/sessions/lifecycle.py backend/sessions/language.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/sessions/lifecycle.py backend/sessions/language.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_server_session_queue_cap.py tests/test_language_in_child_722.py tests/test_reread_language_characterization.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_server_session_queue_cap.py` reads a configuration with a cap, without one and with a wrong one.

## rules

- 18: the file is read in one function, and the number is checked in another.
- 9: `tomllib` is imported at the top.
- 16: the configuration is a dict of whole numbers.

## done criteria

`load_daemon_config` changes no dict it has made.

## notes

The answer stays a dict with the key `turn_queue_cap`, which `server.py` and the test read.

The language route answered 503 for an app without sessions. Card 618 makes the sessions with the app and took the test of that answer, so the branch goes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files.

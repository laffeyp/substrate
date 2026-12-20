---
id: 440
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 440 — a session's row and its age are found in one place

*Committed in substrate-ui.*

## scope

In `command_line/session.py` one function gets the sessions from the daemon or ends the command, one draws a row, and one finds when a session was made. `handoff.py` imports at its top. With this card the package breaks none of the codes of the standard.

## prerequisites

- 421 (changes `command_line/session.py`)
- 431–439 (finish the other modules of the package)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `command_line/session.py`, as card 421 leaves it
- `command_line/handoff.py`, `command_line/language.py`, `command_line/console.py`, `command_line/__main__.py`
- `tests/orchestration/command_line/test_session_verbs.py`, `test_handoff_verb.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each subverb keeps its help, its options, its printed texts and its exit codes.
- `ls` prints the buckets in the order live, parked, interrupted, ended.
- `rm` without `--force` refuses a session made in the last 24 hours, and deletes one the daemon does not list.

## artifact contract

### Files created

- none

### Files modified

- `command_line/session.py`
- `command_line/handoff.py`
- `scripts/baselines/names.json`, the entry of `session.py`

### Edits

1. **`command_line/session.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The `session` verb and its subverbs."""

from __future__ import annotations

import time
from typing import Any

import click

from command_line import daemon_client
from command_line.console import EXIT_CONFIG, EXIT_FAILED, console
from command_line.exceptions import DaemonError, DaemonNotRunningError

_RECENT_ACTIVE_SECONDS = 24 * 60 * 60
_BUCKETS = ("live", "parked", "interrupted", "ended")


def _id_of(name_or_id: str) -> str:
    if name_or_id.startswith("s_"):
        return name_or_id
    try:
        session = daemon_client.by_name(name_or_id)
    except DaemonNotRunningError as exc:
        console.print(f"[config] daemon unreachable: {exc}")
        raise SystemExit(EXIT_CONFIG) from exc
    if session is None:
        console.print(f"[config] no session named {name_or_id!r}")
        raise SystemExit(EXIT_CONFIG)
    return str(session["session_id"])


def _sessions_by_bucket() -> dict[str, list[dict[str, Any]]]:
    try:
        return daemon_client.list_sessions()
    except DaemonNotRunningError as exc:
        console.print(f"[config] daemon unreachable: {exc}")
        raise SystemExit(EXIT_CONFIG) from exc


def _row(session: dict[str, Any], bucket: str, now: float) -> str:
    elapsed = int(now - float(session.get("created_at", now)))
    return (
        f"{(session.get('name') or '-')!s:<24} "
        f"{session['session_id']:<28} "
        f"{session.get('driver', '-'):<20} "
        f"{bucket:<12} "
        f"{session.get('workspace_shape', '-'):<10} "
        f"{elapsed}s ago"
    )


def _created_at(session_id: str) -> float | None:
    for sessions in _sessions_by_bucket().values():
        for session in sessions:
            if session["session_id"] == session_id:
                return float(session.get("created_at", 0.0))
    return None


def _refuse_recent(name_or_id: str, session_id: str) -> None:
    created_at = _created_at(session_id)
    if created_at is None:
        return
    elapsed = time.time() - created_at
    if elapsed < _RECENT_ACTIVE_SECONDS:
        console.print(
            f"[session] {name_or_id} was active {int(elapsed / 3600)}h ago (< 24h). "
            f"Pass --force to delete anyway."
        )
        raise SystemExit(EXIT_CONFIG)


@click.group("session", help="Session-scoped subverbs: `ls`, `end`, `rm`, `set-name`.")
def session_group() -> None:
    pass


@session_group.command("ls", help="List every session bucketed by status. One row per session.")
def session_ls() -> None:
    buckets = _sessions_by_bucket()
    header = f"{'name':<24} {'session_id':<28} {'driver':<20} {'status':<12} {'shape':<10}"
    click.echo(header)
    click.echo("-" * len(header))
    now = time.time()
    for bucket in _BUCKETS:
        for session in buckets.get(bucket, []):
            click.echo(_row(session, bucket, now))


@session_group.command(
    "end", help="End a session — inject SessionEndRequested{user_end} via POST /end."
)
@click.argument("name_or_id")
def session_end(name_or_id: str) -> None:
    session_id = _id_of(name_or_id)
    try:
        daemon_client.end_session(session_id, source="user_end")
    except DaemonError as exc:
        console.print(f"[session] end failed: HTTP {exc.status}: {exc.body}")
        raise SystemExit(EXIT_FAILED) from exc
    console.print(f"[session] {name_or_id} ended")


@session_group.command(
    "rm",
    help="Delete a session (`DELETE /api/session/<id>`).\n\n"
    "Refuses if the session's `created_at` is within the last 24 hours "
    "without `--force`. Rule 12 preserves the record dir on disk; only "
    "the manifest + by-name entry are dropped.",
)
@click.argument("name_or_id")
@click.option("--force", is_flag=True, help="Delete even if session was active in the last 24h.")
def session_rm(name_or_id: str, *, force: bool) -> None:
    session_id = _id_of(name_or_id)
    if not force:
        _refuse_recent(name_or_id, session_id)
    try:
        daemon_client.delete_session(session_id)
    except DaemonError as exc:
        console.print(f"[session] rm failed: HTTP {exc.status}: {exc.body}")
        raise SystemExit(EXIT_FAILED) from exc
    console.print(f"[session] {name_or_id} removed (record dir preserved on disk)")


@session_group.command(
    "set-name",
    help="Rename a session in the by-name.json index (PATCH /api/session/<id>).",
)
@click.argument("session_id")
@click.argument("new_name")
def session_set_name(session_id: str, new_name: str) -> None:
    try:
        daemon_client.patch_session(session_id, name=new_name)
    except DaemonError as exc:
        console.print(f"[session] rename failed: HTTP {exc.status}: {exc.body}")
        raise SystemExit(EXIT_FAILED) from exc
    console.print(f"[session] {session_id} renamed to {new_name}")
```

2. **`command_line/handoff.py`**, lines 5–9. Old:

```python
from __future__ import annotations

from pathlib import Path
```

New:

```python
from __future__ import annotations

import json
from pathlib import Path
```

Lines 22–27. Old:

```python
def handoff(root: str) -> None:
    import json as _json

    rows = handoff_calls(read_record(Path(root), resolve_blobs=True))
    for row in rows:
        click.echo(_json.dumps(row, separators=(",", ":")))
```

New:

```python
def handoff(root: str) -> None:
    rows = handoff_calls(read_record(Path(root), resolve_blobs=True))
    for row in rows:
        click.echo(json.dumps(row, separators=(",", ":")))
```

Line 29. Old:

```python
        total = sum(r["calls"] for r in rows)
```

New:

```python
        total = sum(row["calls"] for row in rows)
```

3. The baseline:

```
perl -ni -e 'print unless m{"substrate-ui/command_line/session\.py"}' scripts/baselines/names.json
```

### Content assertions

- `sh -c '! grep -nE "substrate-ui/command_line/" scripts/baselines/names.json'`
- `python3 -c 'import json; json.load(open("scripts/baselines/names.json"))'`
- The whole package meets the codes of the standard. The two lines of `chat.py` that catch every error say why, and keep their `noqa`:

```
uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,INP001,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 command_line
```

### Command exit codes

- `uv run --project . ruff check command_line` returns 0
- `uv run --project . ruff format --check command_line` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check command_line/session.py command_line/handoff.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/command_line tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_session_verbs.py` runs each subverb on a served daemon: a session made now is refused by `rm`, goes with `--force`, ends, and takes another name. `test_handoff_verb.py` reads the line of a real record.

## rules

- 12: the line for a daemon that does not answer is written once for the two that list sessions.
- 14: `rm` names its steps. The refusal, the search for the date and the row are each one function.
- 19: each `try` holds the one call that can fail, and the line that says it worked stands after it.

## done criteria

The codes of the standard find nothing in `command_line/`.

## notes

`language.py`, `console.py` and `__main__.py` were read against rules 11 to 21 and need no change.

`end` and `rm` of a session named by its id let `DaemonNotRunningError` through when no daemon answers, as they do today. `set-name` prints that it renamed a session when the daemon answered 409, also as today: `patch_session` accepts that status. Both are behavior, and no card of this pass was asked to change it.

The three entries of `scripts/dead_code_baseline.json` are of three subverbs, which keep their names.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept: the verbs that print rows.

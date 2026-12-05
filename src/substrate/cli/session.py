# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate session` subverbs."""

from __future__ import annotations

from typing import Any

import click

from substrate import app

from . import main
from ._common import (
    EXIT_CONFIG,
    EXIT_FAILED,
    _err,
)

_RECENT_ACTIVE_SECONDS = 24 * 60 * 60  # `session rm` --force threshold


def _resolve_session(name_or_id: str) -> dict[str, Any]:
    """Resolve a `<name>` or `<session_id>` to a session dict from the daemon.

    Session ids start with `s_`; anything else routes through the by-name
    index. Raises SystemExit(EXIT_CONFIG) with a message if the name misses
    or the daemon is unreachable.
    """

    try:
        if name_or_id.startswith("s_"):
            return {"session_id": name_or_id}
        record = app.daemon_client.by_name(name_or_id)
        if record is None:
            _err.print(f"[config] no session named {name_or_id!r}")
            raise SystemExit(EXIT_CONFIG)
        return record
    except app.daemon_client.DaemonNotRunning as exc:
        _err.print(f"[config] daemon unreachable: {exc}")
        raise SystemExit(EXIT_CONFIG) from exc


@main.group("session")
def session_group() -> None:
    """Session-scoped subverbs: `ls`, `end`, `rm`, `set-name`."""


@session_group.command("ls")
def session_ls() -> None:
    """List every session bucketed by status. One row per session."""

    try:
        buckets = app.daemon_client.list_sessions()
    except app.daemon_client.DaemonNotRunning as exc:
        _err.print(f"[config] daemon unreachable: {exc}")
        raise SystemExit(EXIT_CONFIG) from exc
    header = f"{'name':<24} {'session_id':<28} {'driver':<20} {'status':<12} {'shape':<10}"
    click.echo(header)
    click.echo("-" * len(header))
    import time as _time

    now = _time.time()
    for bucket_name in ("live", "parked", "interrupted", "ended"):
        for entry in buckets.get(bucket_name, []):
            elapsed = int(now - float(entry.get("created_at", now)))
            row = (
                f"{(entry.get('name') or '-')!s:<24} "
                f"{entry['session_id']:<28} "
                f"{entry.get('driver', '-'):<20} "
                f"{bucket_name:<12} "
                f"{entry.get('workspace_shape', '-'):<10} "
                f"{elapsed}s ago"
            )
            click.echo(row)


@session_group.command("end")
@click.argument("name_or_id")
def session_end(name_or_id: str) -> None:
    """End a session — inject SessionEndRequested{user_end} via POST /end."""

    resolved = _resolve_session(name_or_id)
    sid = resolved["session_id"]
    try:
        app.daemon_client.end_session(sid, source="user_end")
        _err.print(f"[session] {name_or_id} ended")
    except app.daemon_client.DaemonError as exc:
        _err.print(f"[session] end failed: HTTP {exc.status}: {exc.body}")
        raise SystemExit(EXIT_FAILED) from exc


@session_group.command("rm")
@click.argument("name_or_id")
@click.option("--force", is_flag=True, help="Delete even if session was active in the last 24h.")
def session_rm(name_or_id: str, force: bool) -> None:
    """Delete a session (`DELETE /api/session/<id>`).

    Refuses if the session's `created_at` is within the last 24 hours
    without `--force`. Rule 12 preserves the record dir on disk; only
    the manifest + by-name entry are dropped.
    """
    import time as _time

    resolved = _resolve_session(name_or_id)
    sid = resolved["session_id"]
    if not force:
        try:
            buckets = app.daemon_client.list_sessions()
        except app.daemon_client.DaemonNotRunning as exc:
            _err.print(f"[config] daemon unreachable: {exc}")
            raise SystemExit(EXIT_CONFIG) from exc
        created_at: float | None = None
        for entries in buckets.values():
            for entry in entries:
                if entry["session_id"] == sid:
                    created_at = float(entry.get("created_at", 0.0))
                    break
            if created_at is not None:
                break
        if created_at is not None and _time.time() - created_at < _RECENT_ACTIVE_SECONDS:
            hours = int((_time.time() - created_at) / 3600)
            _err.print(
                f"[session] {name_or_id} was active {hours}h ago (< 24h). "
                f"Pass --force to delete anyway."
            )
            raise SystemExit(EXIT_CONFIG)
    try:
        app.daemon_client.delete_session(sid)
        _err.print(f"[session] {name_or_id} removed (record dir preserved on disk)")
    except app.daemon_client.DaemonError as exc:
        _err.print(f"[session] rm failed: HTTP {exc.status}: {exc.body}")
        raise SystemExit(EXIT_FAILED) from exc


@session_group.command("set-name")
@click.argument("session_id")
@click.argument("new_name")
def session_set_name(session_id: str, new_name: str) -> None:
    """Rename a session in the by-name.json index (PATCH /api/session/<id>)."""

    try:
        app.daemon_client.patch_session(session_id, name=new_name)
        _err.print(f"[session] {session_id} renamed to {new_name}")
    except app.daemon_client.DaemonError as exc:
        _err.print(f"[session] rename failed: HTTP {exc.status}: {exc.body}")
        raise SystemExit(EXIT_FAILED) from exc

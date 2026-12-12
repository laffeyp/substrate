# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What the model reads when a background task or a run it started ends, and the history line each
ended event renders as."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import msgspec

from substrate.agents.tools.background_tasks import TaskStatus
from substrate.tools import TOOL_NAME_BUILD, TOOL_NAME_REVIEW
from .structs import BackgroundTaskEnded, TopologyRunEnded
from .vocabulary import RunOutcome


def background_notice(e: BackgroundTaskEnded) -> str:
    """The one line the model reads about an ended task."""
    how = (
        f"exited {e.exit}"
        if e.status == TaskStatus.EXITED
        else f"was stopped ({e.stopped_because})"
    )
    tail = (e.stdout_tail + e.stderr_tail).strip()[-300:]
    last = f"; last output: {tail}" if tail else ""
    return f"[background task {e.task_id} ({e.command[:120]}) {how} after {e.runtime_s:g} s{last}]"


# A run's words can be its whole output (a review), so the notice carries them up to this length;
# past it, the notice says how to read the rest.
_NOTICE_CAP_CHARS = 4000


def run_notice(e: TopologyRunEnded) -> str:
    """What the caller's model reads about an ended run: its outcome and what it said."""
    said = ""
    if e.report is not None:
        said = e.report.reply.strip()
    if len(said) > _NOTICE_CAP_CHARS:
        said = (
            said[:_NOTICE_CAP_CHARS]
            + f"\n[cut at {_NOTICE_CAP_CHARS:,} characters; run(run_id={e.run_id!r}, "
            "action='events') reads the report]"
        )
    tail = f": {said}" if said else ""
    return f"[run {e.run_id} ({e.topology}) ended {e.outcome.value}{tail}]{_next_moves(e)}"


def _next_moves(e: TopologyRunEnded) -> str:
    """What the caller can do with what an ended run left: a build's branch, a review's findings."""
    if e.report is None or e.outcome is not RunOutcome.DONE:
        return ""
    if e.topology == TOOL_NAME_BUILD and e.report.branch:
        b = e.report.branch
        return (
            f"\nThe branch {b} is not merged. `git diff HEAD...{b}` shows it; "
            f"review(target={b!r}) has it reviewed; `git merge {b}` takes it."
        )
    if e.topology == TOOL_NAME_REVIEW:
        return (
            "\nFor each finding: fix it yourself, build(task=…) a fix on its own branch, "
            "or say why it does not apply."
        )
    return ""


def ended_task_line(payload: Mapping[str, Any]) -> str:
    try:
        return background_notice(BackgroundTaskEnded(**payload))
    except TypeError:
        return f"[background task {payload.get('task_id', '?')} ended]"


def ended_run_line(payload: Mapping[str, Any]) -> str:
    try:
        return run_notice(msgspec.convert(payload, TopologyRunEnded))
    except (msgspec.ValidationError, TypeError):
        return f"[run {payload.get('run_id', '?')} ended]"

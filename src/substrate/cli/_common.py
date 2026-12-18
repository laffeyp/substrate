# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.cli.utils` by its old name and keeps the helpers of single commands."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version
from pathlib import Path
from typing import Any

from substrate.record.record_reader import read_record

from .utils import (
    EXIT_CONFIG,
    EXIT_FAILED,
    EXIT_LOCKED,
    EXIT_OK,
    EXIT_PAUSED,
    EXIT_SIGINT,
    FAILURE_KINDS,
    _drive_maybe_tailing,
    _err,
    _format_event_line,
    _load_attr,
    _producer_label,
)
from .utils import FAILURE_KINDS as _FAILURE_KINDS

__all__ = [
    "EXIT_CONFIG",
    "EXIT_FAILED",
    "EXIT_LOCKED",
    "EXIT_OK",
    "EXIT_PAUSED",
    "EXIT_SIGINT",
    "_FAILURE_KINDS",
    "_err",
    "_failure_summary",
    "_format_event_line",
    "_load_attr",
    "_producer_label",
    "_resolve_version",
    "_resume_maybe_tailing",
    "_run_maybe_tailing",
]


def _failure_summary(root: Path) -> tuple[dict[str, int], int]:
    counts: dict[str, int] = {}
    for env in read_record(root):
        kind = str(env.get("kind", ""))
        if kind in FAILURE_KINDS:
            short = kind.removeprefix("substrate.")
            counts[short] = counts.get(short, 0) + 1
    return counts, sum(counts.values())


async def _run_maybe_tailing(
    rt: Any, topology: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(rt.run(topology), record_root, tail_live, verbose)


async def _resume_maybe_tailing(
    rt: Any, topology: Any, resume_event: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(
        rt.resume(topology, resume_event=resume_event), record_root, tail_live, verbose
    )


def _resolve_version() -> str:
    try:
        return _dist_version("substrate-kernel")
    except PackageNotFoundError:  # pragma: no cover — bare source tree, no installed metadata
        return "0.0.0"

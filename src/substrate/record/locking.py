# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The exclusive advisory lock on a run record's root: taking it, and releasing it."""

from __future__ import annotations

import json
import os
import socket
import sys
from pathlib import Path

from ..exceptions import BusLockedError, UnsupportedPlatformError

try:
    import fcntl
except ImportError:  # pragma: no cover - Windows
    fcntl = None  # type: ignore[assignment]


def acquire_lock(root: Path, *, start_time: float) -> int:
    if sys.platform == "win32":  # pragma: no cover - exercised on Windows CI only
        raise UnsupportedPlatformError(
            "persistent buses are unsupported on Windows in v1.0 (N-PORT-1)"
        )
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    lock_path = root / ".lock"
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        advisory = _read_advisory(lock_path)
        os.close(fd)
        raise BusLockedError(
            f"persistent-bus root {root} is locked by another runtime", advisory
        ) from exc
    os.ftruncate(fd, 0)
    os.write(
        fd,
        json.dumps(
            {"pid": os.getpid(), "hostname": socket.gethostname(), "start_time": start_time}
        ).encode(),
    )
    os.fsync(fd)
    return fd


def release_lock(fd: int) -> None:
    try:
        fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


def _read_advisory(lock_path: Path) -> dict[str, object]:
    try:
        with open(lock_path, "rb") as fh:
            data = fh.read()
        parsed = json.loads(data) if data else {}
        return parsed if isinstance(parsed, dict) else {}
    except (OSError, ValueError):
        return {}

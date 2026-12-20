# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Keeps the name and the flags of each segment of a run record that is opened."""

from __future__ import annotations

import os
from pathlib import Path

import pytest


class OpenedSegment:
    def __init__(self, name: str, flags: int) -> None:
        self._name = name
        self._flags = flags

    @property
    def name(self) -> str:
        return self._name

    @property
    def flags(self) -> int:
        return self._flags


def keep_opened_segments(monkeypatch: pytest.MonkeyPatch) -> list[OpenedSegment]:
    opened: list[OpenedSegment] = []
    open_file = os.open

    def open_and_keep(
        path: str | bytes | os.PathLike[str],
        flags: int,
        mode: int = 0o777,
        *,
        dir_fd: int | None = None,
    ) -> int:
        name = Path(os.fsdecode(path)).name
        if name.startswith("events-"):
            opened.append(OpenedSegment(name, flags))
        return open_file(path, flags, mode, dir_fd=dir_fd)

    monkeypatch.setattr(os, "open", open_and_keep)
    return opened

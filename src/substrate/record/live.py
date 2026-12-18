# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A read-only follower that reads a run record while its writer may still be appending."""

from __future__ import annotations

import os
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

from ..event.kinds import RUN_FINALISED
from . import framing
from .exceptions import SegmentDamagedError
from .record_reader import hot_segment, resolve_blob_payload, sealed_segments, segment_index
from .utils import read_all

POLL_INTERVAL_MS = 100


class LiveRecord:
    def __init__(
        self, root: Path | str, *, poll_ms: int = POLL_INTERVAL_MS, resolve_blobs: bool = False
    ) -> None:
        self.root = Path(root)
        self._poll_s = poll_ms / 1000.0
        self._resolve_blobs = resolve_blobs
        self._cursors: dict[int, int] = {}
        self._lines: dict[int, int] = {}
        self._next_seq = 0
        self.damage: str | None = None
        self.runs_seen = 0
        self.last_kind: str | None = None

    def _read_segment_new(self, path: Path, *, sealed: bool) -> Iterator[dict[str, Any]]:
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        try:
            fd = os.open(path, flags)
        except FileNotFoundError:
            return
        idx = segment_index(path)
        start = self._cursors.get(idx, 0)
        try:
            size = os.fstat(fd).st_size
            if start >= size:
                return
            os.lseek(fd, start, os.SEEK_SET)
            window = read_all(fd)
        finally:
            os.close(fd)
        read_so_far = self._lines.get(idx, 0)
        try:
            frames, consumed = framing.recover(
                window, segment=path.name, first_line=read_so_far, first_seq=self._next_seq
            )
        except SegmentDamagedError as damaged:
            frames, consumed = damaged.frames, damaged.cut
            self.damage = str(damaged)
        if sealed and self.damage is None and consumed < len(window):
            self.damage = framing.sealed_damage_message(
                path.name, read_so_far + len(frames), self._next_seq + len(frames)
            )
        self._cursors[idx] = start + consumed
        self._lines[idx] = read_so_far + len(frames)
        if frames:
            self._next_seq = int(frames[-1].get("seq", -1)) + 1
        yield from frames

    def _redeem(self, env: dict[str, Any]) -> dict[str, Any]:
        payload = env.get("payload")
        resolved = resolve_blob_payload(payload, self.root)
        return env if resolved is payload else {**env, "payload": resolved}

    def read_new(self) -> list[dict[str, Any]]:
        self.damage = None
        out: list[dict[str, Any]] = []
        for seg in sealed_segments(self.root):
            out.extend(self._read_segment_new(seg, sealed=True))
            if self.damage is not None:
                break
        hot = hot_segment(self.root) if self.damage is None else None
        if hot is not None:
            out.extend(self._read_segment_new(hot, sealed=False))
        for env in out:
            self.last_kind = env.get("kind")
            if self.last_kind == RUN_FINALISED:
                self.runs_seen += 1
        if self._resolve_blobs:
            out = [self._redeem(env) for env in out]
        return out

    def follow(
        self, *, until: Callable[[dict[str, Any]], bool] | None = None
    ) -> Iterator[dict[str, Any]]:
        while True:
            new = self.read_new()
            for env in new:
                yield env
                if until is not None and until(env):
                    return
            time.sleep(self._poll_s)


def attach(
    root: Path | str, *, poll_ms: int = POLL_INTERVAL_MS, resolve_blobs: bool = False
) -> LiveRecord:
    return LiveRecord(root, poll_ms=poll_ms, resolve_blobs=resolve_blobs)

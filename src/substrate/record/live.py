# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Live attach — the read-only follower (technical §13, F-PERS-4).

`attach(root)` opens a run record that may still be growing and lets a reader follow it
as the writer appends. The follower's contract is satisfied BY CONSTRUCTION (F-PERS-4):

  - it NEVER opens any file for writing (read-only file modes only),
  - it NEVER takes the persistent-bus lock,
  - it NEVER signals the writer.

Sealed segments are read in full (immutable forever). A line in one that is cut short or fails its
checksum is damage wherever it stands, the last line too. The hot (`.open`) segment is
tailed: read complete newline-terminated lines, CRC-verify each (the same §3.3 check as
recovery), and IGNORE the trailing partial line (a frame the writer has not finished).
A complete line that fails its checksum with a good line after it is damage, never a line
still being written: the follower gives the frames before it and sets `damage` to the
message; a bad last line with nothing after it waits, as a torn tail does. At damage the follower
stops: it gives no later frame or segment, and every later read names the same line.
Change detection is polling: the hot segment is append-only, so `stat().st_size` growth
is a complete signal that there is more to read (`POLL_INTERVAL_MS`, default 100).

This module is the read path under `substrate tail` (F-CLI-5) and the live inspection
surfaces; it emits nothing to the bus (F-OBS-6) and mutates nothing on disk.
"""

from __future__ import annotations

import os
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

from .._support.limits import POLL_INTERVAL_MS
from .._support.errors import SegmentDamagedError
from .._support.kinds import RUN_FINALISED
from . import framing
from .record_reader import hot_segment, resolve_blob_payload, sealed_segments, segment_index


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
            window = _read_all(fd)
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


def _read_all(fd: int) -> bytes:
    chunks: list[bytes] = []
    while True:
        chunk = os.read(fd, 1 << 20)
        if not chunk:
            return b"".join(chunks)
        chunks.append(chunk)

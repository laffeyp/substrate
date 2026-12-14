# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The run record's writer: the segment files, the fsync policies, and the manifest
(technical spec §3, §5).

Directory layout (§3.1):

    <run-root>/
      manifest.json            advisory index; rebuildable from segments
      events-000001.jsonl      sealed segment — immutable forever
      events-000002.open.jsonl hot segment — append-only, exactly one
      blobs/sha256/...         content-addressed payloads
      sidecar/                 off-bus diagnostics / writer stats

Sealing happens on ROLL (a segment exceeding SEGMENT_MAX_BYTES), not on close: a
COMPLETE record is signalled by a terminal `substrate.RunFinalised` frame, and
recovery always runs on the single `.open` segment. (Reconciliation: design spec
§3.2 shows a finalised single-segment record whose hot segment is still `.open`;
technical §2 prose says "seal on finalise". We follow the design-spec invariant —
seal-on-roll only — because it keeps "completeness == terminal RunFinalised" and
"recovery operates on the .open segment" both true. Logged in BLACKBOARD.)
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

from msgspec import Struct

from .._support.limits import SEGMENT_MAX_BYTES
from .._support.errors import FsyncError
from ..event import BlobRef
from . import framing
from .blobstore import BlobStore, fsync_dir
from .record_reader import hot_segment, sealed_segments, segment_index


class NoFsync(Struct, frozen=True):
    pass


class Interval(Struct, frozen=True):
    milliseconds: int = 100


class Always(Struct, frozen=True):
    pass


FsyncPolicy = NoFsync | Interval | Always


def _fullfsync_const() -> int | None:
    try:
        import fcntl
    except ImportError:  # pragma: no cover - Windows
        return None
    const = getattr(fcntl, "F_FULLFSYNC", None)
    return const if isinstance(const, int) else None


class RecordWriter:
    def __init__(
        self,
        root: Path | str,
        *,
        fsync: FsyncPolicy = Interval(100),
        durable: bool | None = None,
        resume: bool = False,
    ) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "sidecar").mkdir(exist_ok=True)
        self.blobs = BlobStore(self.root)
        self._fsync = fsync
        self._durable = isinstance(fsync, Always) if durable is None else durable
        self._last_fsync = time.monotonic()
        self._first_seq: int | None = None
        self._last_seq: int | None = None
        self._sealed: list[dict[str, Any]] = []
        self._manifest_ceiling = "3a"
        self._manifest_extra: dict[str, Any] = {}
        if resume:
            self._load_manifest_fields()
        existing_hot = hot_segment(self.root) if resume else None
        if existing_hot is not None:
            self._seg_index = segment_index(existing_hot)
            self._open_path = existing_hot
            self._seg_bytes = existing_hot.stat().st_size
            for seg in sealed_segments(self.root):
                self._sealed.append({"file": seg.name})
        else:
            self._seg_index = 1
            self._open_path = self._segment_path(self._seg_index, hot=True)
            self._seg_bytes = 0
        self._fd = os.open(self._open_path, os.O_CREAT | os.O_WRONLY | os.O_APPEND, 0o644)
        fsync_dir(self.root)

    def _load_manifest_fields(self) -> None:
        path = self.root / "manifest.json"
        if not path.is_file():
            return
        try:
            data = json.loads(path.read_bytes())
        except (OSError, ValueError):
            return
        if isinstance(data, dict):
            self._manifest_ceiling = str(data.get("replay_ceiling", "3a"))
            self._manifest_extra = {
                k: v
                for k, v in data.items()
                if k not in ("sealed_segments", "hot_segment", "replay_ceiling")
            }

    def _segment_path(self, index: int, *, hot: bool) -> Path:
        infix = ".open" if hot else ""
        return self.root / f"events-{index:06d}{infix}.jsonl"

    def put_blob(self, data: bytes) -> BlobRef:
        return self.blobs.put(data)

    def append(self, envelope: dict[str, Any]) -> None:
        line = framing.frame(envelope)
        os.write(self._fd, line)
        self._seg_bytes += len(line)
        seq = envelope.get("seq")
        if isinstance(seq, int):
            if self._first_seq is None:
                self._first_seq = seq
            self._last_seq = seq
        self._maybe_fsync()
        if self._seg_bytes > SEGMENT_MAX_BYTES:
            self._seal_and_roll()

    def _maybe_fsync(self) -> None:
        if isinstance(self._fsync, Always):
            self._do_fsync()
        elif isinstance(self._fsync, Interval):
            now = time.monotonic()
            if (now - self._last_fsync) * 1000.0 >= self._fsync.milliseconds:
                self._do_fsync()
                self._last_fsync = now

    def _do_fsync(self) -> None:
        try:
            full = _fullfsync_const() if self._durable else None
            if full is not None:
                import fcntl

                fcntl.fcntl(self._fd, full)
            else:
                os.fsync(self._fd)
        except OSError as exc:
            try:
                os.close(self._fd)
            except OSError:
                pass
            raise FsyncError(f"fsync failed on {self._open_path}: {exc}") from exc

    def _seal_and_roll(self) -> None:
        self._do_fsync()
        os.close(self._fd)
        sealed_path = self._segment_path(self._seg_index, hot=False)
        os.replace(self._open_path, sealed_path)
        fsync_dir(self.root)
        self._sealed.append(
            {"file": sealed_path.name, "first_seq": self._first_seq, "last_seq": self._last_seq}
        )
        self._seg_index += 1
        self._open_path = self._segment_path(self._seg_index, hot=True)
        self._fd = os.open(self._open_path, os.O_CREAT | os.O_WRONLY | os.O_APPEND, 0o644)
        fsync_dir(self.root)
        self._seg_bytes = 0
        self._first_seq = None
        self._last_seq = None
        self._write_manifest()

    def write_manifest(
        self, *, replay_ceiling: str | None = None, extra: dict[str, Any] | None = None
    ) -> None:
        if replay_ceiling is not None:
            self._manifest_ceiling = replay_ceiling
        if extra:
            self._manifest_extra.update(extra)
        self._write_manifest()

    def _write_manifest(self) -> None:
        manifest: dict[str, Any] = {
            **self._manifest_extra,
            "sealed_segments": self._sealed,
            "hot_segment": self._open_path.name,
            "replay_ceiling": self._manifest_ceiling,
        }
        temporary_path = self.root / "manifest.json.tmp"
        temporary_path.write_bytes(json.dumps(manifest, sort_keys=True).encode())
        os.replace(temporary_path, self.root / "manifest.json")
        fsync_dir(self.root)

    def close(self) -> None:
        self._do_fsync()
        self._write_manifest()
        os.close(self._fd)

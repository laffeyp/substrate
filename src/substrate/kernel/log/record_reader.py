# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The run record's reader: reading, recovery, and the hot segment's truncation
(technical spec §3, §5).

The manifest is ADVISORY; segments are AUTHORITATIVE. Every reader operates with the
manifest missing or stale (§3.5): the segment list is recoverable by globbing.
"""

from __future__ import annotations

import json
import os
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

from ..errors import CRCMismatchError, RecordGapError, TornFrameError
from ...kernel.envelope import BlobRef
from . import framing
from .blobstore import BlobStore, fsync_dir


def sealed_segments(root: Path) -> list[Path]:
    return sorted(p for p in root.glob("events-*.jsonl") if not p.name.endswith(".open.jsonl"))


def hot_segment(root: Path) -> Path | None:
    hot = sorted(root.glob("events-*.open.jsonl"))
    return hot[-1] if hot else None


def segment_index(path: Path) -> int:
    return int(path.name.split("-", 1)[1].split(".", 1)[0])


def _read_bytes_nofollow(path: Path) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags)
    try:
        chunks: list[bytes] = []
        while True:
            chunk = os.read(fd, 1 << 20)
            if not chunk:
                return b"".join(chunks)
            chunks.append(chunk)
    finally:
        os.close(fd)


def load_envelopes(record: Any, *, resolve_blobs: bool = False) -> list[dict[str, Any]]:
    if isinstance(record, (str, Path)):
        return list(read_record(record, resolve_blobs=resolve_blobs))
    if isinstance(record, Iterable):
        return list(record)
    raise TypeError(
        f"expected a record root path or an iterable of envelopes, got {type(record)!r}"
    )


def has_torn_tail(root: Path | str) -> bool:
    hot = hot_segment(Path(root))
    if hot is None:
        return False
    data = _read_bytes_nofollow(hot)
    return bool(data) and not data.endswith(b"\n")


def read_first_envelope(root: Path | str) -> dict[str, Any] | None:
    root = Path(root)
    segs = sealed_segments(root)
    first = segs[0] if segs else hot_segment(root)
    if first is None:
        return None
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(first, flags)
    except OSError:
        return None
    with os.fdopen(fd, "rb") as f:
        line = f.readline()
    if not line.endswith(b"\n"):
        return None
    try:
        envelope = framing.verify_line(line[:-1])
    except (CRCMismatchError, TornFrameError):
        return None
    return envelope if int(envelope.get("seq", -1)) == 0 else None


def read_last_envelope(root: Path | str) -> dict[str, Any] | None:
    root = Path(root)
    segments = sorted(sealed_segments(root), key=segment_index)
    hot = hot_segment(root)
    if hot is not None:
        segments.append(hot)
    for seg in reversed(segments):
        line = _last_complete_line(seg)
        if line is None:
            continue
        try:
            return framing.verify_line(line)
        except (CRCMismatchError, TornFrameError):
            return None
    return None


def _last_complete_line(path: Path) -> bytes | None:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
    except OSError:
        return None
    with os.fdopen(fd, "rb") as f:
        size = f.seek(0, os.SEEK_END)
        window = 64 * 1024
        while True:
            start = max(0, size - window)
            f.seek(start)
            data = f.read(size - start)
            end = data.rfind(b"\n")
            if end == -1:
                if start == 0:
                    return None
                window *= 2
                continue
            begin = data.rfind(b"\n", 0, end)
            if begin == -1 and start > 0:
                window *= 2
                continue
            return data[begin + 1 : end]


def _is_blob_stub(payload: Any) -> bool:
    return isinstance(payload, dict) and set(payload) == {"$blob", "bytes"}


def resolve_blob_payload(payload: Any, root: Path | str) -> Any:
    if not _is_blob_stub(payload):
        return payload
    blob_reference = BlobRef(sha256=str(payload["$blob"]), bytes=int(payload["bytes"]))
    return json.loads(BlobStore(Path(root)).get(blob_reference))


def _resolved(envelope: dict[str, Any], root: Path) -> dict[str, Any]:
    payload = envelope.get("payload")
    if not _is_blob_stub(payload):
        return envelope
    return {**envelope, "payload": resolve_blob_payload(payload, root)}


def read_record(root: Path | str, *, resolve_blobs: bool = False) -> Iterator[dict[str, Any]]:
    if not resolve_blobs:
        yield from _read_record_raw(root)
        return
    root = Path(root)
    for envelope in _read_record_raw(root):
        yield _resolved(envelope, root)


def _read_record_raw(
    root: Path | str, *, hot_frames: list[dict[str, Any]] | None = None
) -> Iterator[dict[str, Any]]:
    root = Path(root)
    expected = 0

    def _checked(envelope: dict[str, Any]) -> dict[str, Any]:
        nonlocal expected
        seq = int(envelope.get("seq", -1))
        if seq != expected:
            raise RecordGapError(
                f"seq gap: expected {expected}, got {seq} — a sealed segment was lost or truncated "
                f"(data loss; per §3.6 a gap proves it)"
            )
        expected += 1
        return envelope

    for seg in sealed_segments(root):
        data = _read_bytes_nofollow(seg)
        if data and not data.endswith(b"\n"):
            raise RecordGapError(
                f"sealed segment {seg.name} has a torn tail — its last frame was truncated (data "
                f"loss). A sealed segment must be complete; only the hot segment may have a torn tail."
            )
        for offset, line in enumerate(data.splitlines(keepends=True)):
            if line.endswith(b"\n"):
                try:
                    envelope = framing.verify_line(line[:-1])
                except (CRCMismatchError, TornFrameError) as exc:
                    raise CRCMismatchError(
                        f"corruption in sealed segment {seg.name} at line {offset}: {exc}"
                    ) from exc
                yield _checked(envelope)
    if hot_frames is None:
        hot = hot_segment(root)
        hot_frames = (
            framing.recover(_read_bytes_nofollow(hot), segment=hot.name, first_seq=expected)[0]
            if hot is not None
            else []
        )
    for envelope in hot_frames:
        yield _checked(envelope)


def read_range(
    root: Path | str, from_seq: int, to_seq: int, *, resolve_blobs: bool = False
) -> Iterator[dict[str, Any]]:
    root = Path(root)
    bounds: dict[str, tuple[int, int]] = {}
    try:
        manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        for entry in manifest.get("sealed_segments", []):
            if isinstance(entry, dict) and "first_seq" in entry and "last_seq" in entry:
                bounds[str(entry["file"])] = (int(entry["first_seq"]), int(entry["last_seq"]))
    except (OSError, ValueError):
        pass
    expected = from_seq

    def _frames() -> Iterator[dict[str, Any]]:
        for seg in sealed_segments(root):
            span = bounds.get(seg.name)
            if span is not None and span[1] < from_seq:
                continue
            if span is not None and span[0] > to_seq:
                return
            data = _read_bytes_nofollow(seg)
            if data and not data.endswith(b"\n"):
                raise RecordGapError(f"sealed segment {seg.name} has a torn tail (data loss)")
            for offset, line in enumerate(data.splitlines(keepends=True)):
                try:
                    yield framing.verify_line(line[:-1])
                except (CRCMismatchError, TornFrameError) as exc:
                    raise CRCMismatchError(
                        f"corruption in sealed segment {seg.name} at line {offset}: {exc}"
                    ) from exc
        hot = hot_segment(root)
        if hot is not None:
            yield from _hot_tail_frames(hot, from_seq)

    for envelope in _frames():
        seq = int(envelope.get("seq", -1))
        if seq < from_seq:
            continue
        if seq != expected:
            raise RecordGapError(
                f"seq gap in range {from_seq}..{to_seq}: expected {expected}, got {seq}"
            )
        yield _resolved(envelope, root) if resolve_blobs else envelope
        expected += 1
        if expected > to_seq:
            return
    if expected <= to_seq:
        raise RecordGapError(f"seqs {expected}..{to_seq} are not on the record")


_TAIL_BLOCK = 256 * 1024


def _hot_tail_frames(path: Path, from_seq: int) -> list[dict[str, Any]]:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags)
    try:
        pos = os.fstat(fd).st_size
        buffer = b""
        while pos > 0:
            step = min(_TAIL_BLOCK, pos)
            pos -= step
            os.lseek(fd, pos, os.SEEK_SET)
            buffer = os.read(fd, step) + buffer
            start = 0 if pos == 0 else buffer.find(b"\n") + 1
            if start == 0 and pos > 0:
                continue
            nl = buffer.find(b"\n", start)
            if nl < 0:
                continue
            try:
                first = framing.verify_line(buffer[start:nl])
            except (CRCMismatchError, TornFrameError):
                if pos == 0:
                    return []
                continue
            if int(first.get("seq", -1)) <= from_seq:
                buffer = buffer[start:]
                break
            if pos == 0:
                break
        return framing.recover(buffer, segment=path.name, first_line=None)[0]
    finally:
        os.close(fd)


def _hot_first_seq(root: Path) -> int | None:
    sealed = sealed_segments(root)
    if not sealed:
        return 0
    line = _last_complete_line(sealed[-1])
    if line is None:
        return None
    try:
        return int(framing.verify_line(line).get("seq", -1)) + 1
    except (CRCMismatchError, TornFrameError):
        return None


def _recover_hot(root: Path) -> list[dict[str, Any]] | None:
    hot = hot_segment(root)
    if hot is None:
        return None
    data = _read_bytes_nofollow(hot)
    frames, cut = framing.recover(data, segment=hot.name, first_seq=_hot_first_seq(root))
    if cut < len(data):
        fd = os.open(hot, os.O_RDWR)
        try:
            os.ftruncate(fd, cut)
            os.fsync(fd)
        finally:
            os.close(fd)
        fsync_dir(root)
    return frames


def recover_open_segment(root: Path | str) -> int:
    frames = _recover_hot(Path(root))
    return len(frames) if frames is not None else 0


def recover_and_read(root: Path | str, *, resolve_blobs: bool = False) -> list[dict[str, Any]]:
    root = Path(root)
    envs = list(_read_record_raw(root, hot_frames=_recover_hot(root) or []))
    return [_resolved(e, root) for e in envs] if resolve_blobs else envs

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The frame format and torn-tail recovery (technical spec §3.3).

One event = one frame = one line. Two canonical forms exist per event and MUST be
kept distinct (§3.3):

  B_hash  — canonical bytes of the envelope WITHOUT `crc`. What content hashes and
            the crc are computed over.
  B_disk  — canonical bytes of the envelope WITH `crc` added. What lands on disk,
            what readers see, what `tail` displays. Under JCS key ordering `crc`
            lands at a deterministic position.

CRC32 (zlib polynomial, 8 lowercase hex digits) is a torn-write integrity check,
NOT authenticity; content hashes (sha256) do identity work. Recovery proves each
line independently. The first line that is unterminated, unparseable, or crc-mismatched
is the cut point, and everything before it is intact by construction, when no complete
line after it passes its checksum: a crash cut the last write short and nothing follows.
A bad line with a good line after it is damage, not a torn tail; recovery raises
SegmentDamagedError and cuts nothing.
"""

from __future__ import annotations

import json
import zlib
from typing import Any

import rfc8785

from .._support.limits import FRAME_MAX_BYTES
from .._support.encoding import to_canonical_builtins
from .._support.errors import (
    CRCMismatchError,
    FrameTooLargeError,
    SegmentDamagedError,
    TornFrameError,
)


def _crc8(data: bytes) -> str:
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


def frame(envelope: dict[str, Any]) -> bytes:
    if "crc" in envelope:
        raise ValueError("frame() expects an envelope WITHOUT a crc field (§3.3)")
    builtins = to_canonical_builtins(envelope)
    bad = [k for k in builtins if str(k) < "crc"]
    if bad:
        raise ValueError(
            f"frame() crc-splice precondition violated: top-level envelope key(s) {bad} sort "
            f"before 'crc' under JCS — the splice would emit non-canonical bytes. A new "
            f"envelope key sorting before 'crc' must use a full re-encode, not the splice."
        )
    b_hash = rfc8785.dumps(builtins)
    crc = _crc8(b_hash)
    b_disk = b'{"crc":"' + crc.encode("ascii") + b'",' + b_hash[1:]
    line = b_disk + b"\n"
    if len(line) > FRAME_MAX_BYTES:
        raise FrameTooLargeError(
            f"frame is {len(line)} bytes > FRAME_MAX_BYTES ({FRAME_MAX_BYTES}); "
            f"oversized payloads belong in the blob store (§3.7)"
        )
    return line


def _reject_constant(name: str) -> Any:
    raise ValueError(f"non-JSON constant {name} in a frame")


def verify_line(line: bytes) -> dict[str, Any]:
    try:
        obj = json.loads(line, parse_constant=_reject_constant)
    except (json.JSONDecodeError, ValueError) as exc:
        raise TornFrameError(f"unparseable frame line: {exc}") from exc
    if not isinstance(obj, dict) or "crc" not in obj:
        raise TornFrameError("frame line is not an object or has no crc field")
    stored_crc = obj["crc"]
    rest = {k: v for k, v in obj.items() if k != "crc"}
    recomputed = _crc8(rfc8785.dumps(to_canonical_builtins(rest)))
    if recomputed != stored_crc:
        raise CRCMismatchError(f"crc mismatch: stored {stored_crc!r}, recomputed {recomputed!r}")
    return rest


def _good_line_follows(data: bytes, start: int) -> bool:
    while True:
        newline = data.find(b"\n", start)
        if newline == -1:
            return False
        try:
            verify_line(data[start:newline])
        except (TornFrameError, CRCMismatchError):
            start = newline + 1
        else:
            return True


def _damage_message(segment: str, line: int | None, expected_seq: int | None) -> str:
    where = segment or "the open segment"
    at_line = f" at line {line}" if line is not None else ""
    expecting = f"; expected seq {expected_seq}" if expected_seq is not None else ""
    return (
        f"damage in {where}{at_line}: a line that fails its checksum has a good line after it, "
        f"so it is not a torn tail{expecting}. The file is left as it is."
    )


def sealed_damage_message(segment: str, line: int, expected_seq: int) -> str:
    return (
        f"damage in {segment} at line {line}: a sealed segment holds a line that is cut short or "
        f"fails its checksum; expected seq {expected_seq}. The file is left as it is."
    )


def recover(
    data: bytes,
    *,
    segment: str = "",
    first_line: int | None = 0,
    first_seq: int | None = None,
) -> tuple[list[dict[str, Any]], int]:
    frames: list[dict[str, Any]] = []
    offset = 0
    n = len(data)
    while offset < n:
        nl = data.find(b"\n", offset)
        if nl == -1:
            break
        try:
            frames.append(verify_line(data[offset:nl]))
        except (TornFrameError, CRCMismatchError):
            if _good_line_follows(data, nl + 1):
                expected = int(frames[-1].get("seq", -1)) + 1 if frames else first_seq
                line = first_line + len(frames) if first_line is not None else None
                raise SegmentDamagedError(
                    _damage_message(segment, line, expected),
                    frames=frames,
                    cut=offset,
                    segment=segment,
                    line=line,
                    expected_seq=expected,
                ) from None
            break
        offset = nl + 1
    return frames, offset

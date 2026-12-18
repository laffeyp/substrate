# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""One frame per line of the run record: its CRC, its check, and torn-tail recovery."""

from __future__ import annotations

import json
import zlib
from typing import Any, NoReturn, cast

import rfc8785

from ..encoding import CanonicalValue, to_canonical_builtins
from ..event import Event
from ..exceptions import CRCMismatchError
from .exceptions import FrameTooLargeError, SegmentDamagedError, TornFrameError

FRAME_MAX_BYTES = 1 * 1024 * 1024


def _crc8(data: bytes) -> str:
    return format(zlib.crc32(data) & 0xFFFFFFFF, "08x")


def _refuse_fields_the_crc_cannot_precede(fields: dict[str, CanonicalValue]) -> None:
    if "crc" in fields:
        raise ValueError("frame() expects an envelope WITHOUT a crc field (§3.3)")
    bad = [name for name in fields if name < "crc"]
    if bad:
        raise ValueError(
            f"frame() crc-splice precondition violated: top-level envelope key(s) {bad} sort "
            f"before 'crc' under JCS — the splice would emit non-canonical bytes. A new "
            f"envelope key sorting before 'crc' must use a full re-encode, not the splice."
        )


def frame(event: Event | dict[str, Any]) -> bytes:
    fields = cast("dict[str, CanonicalValue]", to_canonical_builtins(event))
    _refuse_fields_the_crc_cannot_precede(fields)
    hashed = rfc8785.dumps(fields)
    line = b'{"crc":"' + _crc8(hashed).encode("ascii") + b'",' + hashed[1:] + b"\n"
    if len(line) > FRAME_MAX_BYTES:
        raise FrameTooLargeError(
            f"frame is {len(line)} bytes > FRAME_MAX_BYTES ({FRAME_MAX_BYTES}); "
            f"oversized payloads belong in the blob store (§3.7)"
        )
    return line


def _reject_constant(name: str) -> NoReturn:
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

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
line independently: the first line that is unterminated, unparseable, or
crc-mismatched is the cut point, and everything before it is intact by construction.
"""

from __future__ import annotations

import json
import zlib
from typing import Any

import rfc8785

from ..constants import FRAME_MAX_BYTES
from ..encoding import to_canonical_builtins
from ..errors import CRCMismatchError, FrameTooLargeError, TornFrameError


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


def recover(data: bytes) -> tuple[list[dict[str, Any]], int]:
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
            break
        offset = nl + 1
    return frames, offset

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Typed exceptions raised before/around a run (design spec §6.3).

Things that happen *during* a run land on the log as events; these are the
small set of conditions the bus itself can't carry (registration, file/lock,
fsync, reentrancy). All carry the same kind of typed fields the log events would.
"""

from __future__ import annotations

from typing import Any

from ..utils import describe_error

__all__ = [
    "BusLockedError",
    "CRCMismatchError",
    "FrameTooLargeError",
    "FsyncError",
    "InputTypeError",
    "ProducerNotFound",
    "RecordGapError",
    "RecordIncompleteError",
    "ReentrantAppendError",
    "SegmentDamagedError",
    "SequenceOutOfRange",
    "SubstrateError",
    "TornFrameError",
    "UnsupportedFrameVersion",
    "UnsupportedPlatformError",
    "describe_error",
]


class SubstrateError(Exception):
    pass


class FrameTooLargeError(SubstrateError):
    pass


class TornFrameError(SubstrateError):
    pass


class CRCMismatchError(SubstrateError):
    pass


class SegmentDamagedError(CRCMismatchError):
    def __init__(
        self,
        message: str,
        *,
        frames: list[dict[str, Any]],
        cut: int,
        segment: str,
        line: int | None,
        expected_seq: int | None,
    ) -> None:
        super().__init__(message)
        self.frames = frames
        self.cut = cut
        self.segment = segment
        self.line = line
        self.expected_seq = expected_seq


class RecordIncompleteError(SubstrateError):
    pass


class RecordGapError(SubstrateError):
    pass


class UnsupportedFrameVersion(SubstrateError):
    def __init__(self, kind: str, version: int, supported: int) -> None:
        self.kind = kind
        self.version = version
        self.supported = supported
        super().__init__(
            f"{kind}@{version}: this reader supports {kind} up to version {supported}; "
            f"the record was written by a newer substrate"
        )


class FsyncError(SubstrateError):
    pass


class BusLockedError(SubstrateError):
    def __init__(self, message: str, advisory: dict[str, object] | None = None) -> None:
        super().__init__(message)
        self.advisory = advisory or {}


class UnsupportedPlatformError(SubstrateError):
    pass


class ReentrantAppendError(SubstrateError):
    pass


class InputTypeError(SubstrateError):
    pass


class ProducerNotFound(SubstrateError):
    pass


class SequenceOutOfRange(SubstrateError):
    pass

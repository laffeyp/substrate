# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Typed exceptions raised before/around a run (design spec §6.3).

Things that happen *during* a run land on the log as events; these are the
small set of conditions the bus itself can't carry (registration, file/lock,
fsync, reentrancy). All carry the same kind of typed fields the log events would.
"""

from __future__ import annotations

from ..exceptions import (
    BusLockedError,
    CRCMismatchError,
    FsyncError,
    InputTypeError,
    ProducerNotFound,
    RecordGapError,
    SequenceOutOfRange,
    SubstrateError,
    UnsupportedPlatformError,
)
from ..record.exceptions import (
    FrameTooLargeError,
    RecordIncompleteError,
    SegmentDamagedError,
    TornFrameError,
    UnsupportedFrameVersion,
)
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


class ReentrantAppendError(SubstrateError):
    pass

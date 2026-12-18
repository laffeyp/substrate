# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports the errors from their homes; `ReentrantAppendError` loads when read."""

from __future__ import annotations

from typing import TYPE_CHECKING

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

if TYPE_CHECKING:
    from ..bus.exceptions import ReentrantAppendError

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


def __getattr__(name: str) -> type[SubstrateError]:
    if name != "ReentrantAppendError":
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from ..bus import exceptions

    return exceptions.ReentrantAppendError

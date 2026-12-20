# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors only the run record raises and catches."""

from __future__ import annotations

from typing import Any

from ..exceptions import CRCMismatchError, SubstrateError


class FrameTooLargeError(SubstrateError):
    pass


class TornFrameError(SubstrateError):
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


class RecordNotAtRestError(SubstrateError, RuntimeError):
    pass


class UnsupportedFrameVersionError(SubstrateError):
    def __init__(self, kind: str, version: int, supported: int) -> None:
        self.kind = kind
        self.version = version
        self.supported = supported
        super().__init__(
            f"{kind}@{version}: this reader supports {kind} up to version {supported}; "
            f"the record was written by a newer substrate"
        )


UnsupportedFrameVersion = UnsupportedFrameVersionError


class ReplayError(SubstrateError):
    pass

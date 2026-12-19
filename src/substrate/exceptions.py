# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The library's shared errors, under `SubstrateError`; a part's own are in its `exceptions.py`."""

from __future__ import annotations


class SubstrateError(Exception):
    pass


class CRCMismatchError(SubstrateError):
    pass


class RecordGapError(SubstrateError):
    pass


class FsyncError(SubstrateError):
    pass


class BusLockedError(SubstrateError):
    def __init__(self, message: str, advisory: dict[str, object] | None = None) -> None:
        super().__init__(message)
        self.advisory = advisory or {}


class UnsupportedPlatformError(SubstrateError):
    pass


class InputTypeError(SubstrateError):
    pass


class ProducerNotFoundError(SubstrateError):
    pass


ProducerNotFound = ProducerNotFoundError


class SequenceOutOfRangeError(SubstrateError):
    pass


SequenceOutOfRange = SequenceOutOfRangeError


class NonCanonicalValueError(SubstrateError, ValueError):
    def __init__(self, message: str, at_path: str) -> None:
        super().__init__(f"{message} (at {at_path})")
        self.at_path = at_path


class RegistrationError(SubstrateError):
    pass

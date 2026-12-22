# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the base class of nine public errors imported from the exceptions module."""

from substrate.exceptions import (
    BusLockedError,
    FsyncError,
    InputTypeError,
    ProducerNotFoundError,
    RegistrationError,
    SequenceOutOfRangeError,
    SubstrateError,
    UnsupportedPlatformError,
)
from substrate.record.exceptions import RecordIncompleteError, ReplayError


def test_public_exception_hierarchy_is_rooted_at_substrate_error():
    for cls in (
        BusLockedError,
        RegistrationError,
        UnsupportedPlatformError,
        FsyncError,
        ProducerNotFoundError,
        SequenceOutOfRangeError,
        InputTypeError,
        ReplayError,
        RecordIncompleteError,
    ):
        assert issubclass(cls, SubstrateError), f"{cls.__name__} not under SubstrateError"

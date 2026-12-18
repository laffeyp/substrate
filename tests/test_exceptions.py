# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that nine public substrate errors are subclasses of `SubstrateError`."""


def test_public_exception_hierarchy_is_rooted_at_substrate_error():
    from substrate.exceptions import (
        BusLockedError,
        FsyncError,
        InputTypeError,
        ProducerNotFound,
        RegistrationError,
        SequenceOutOfRange,
        SubstrateError,
        UnsupportedPlatformError,
    )
    from substrate.record.exceptions import RecordIncompleteError, ReplayError

    for cls in (
        BusLockedError,
        RegistrationError,
        UnsupportedPlatformError,
        FsyncError,
        ProducerNotFound,
        SequenceOutOfRange,
        InputTypeError,
        ReplayError,
        RecordIncompleteError,
    ):
        assert issubclass(cls, SubstrateError), f"{cls.__name__} not under SubstrateError"

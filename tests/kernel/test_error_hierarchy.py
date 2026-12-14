# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey


def test_public_exception_hierarchy_is_rooted_at_substrate_error():
    from substrate._support.errors import (
        BusLockedError,
        FsyncError,
        InputTypeError,
        ProducerNotFound,
        RecordIncompleteError,
        SequenceOutOfRange,
        SubstrateError,
        UnsupportedPlatformError,
    )
    from substrate.topology.registration import RegistrationError
    from substrate.record.replay import ReplayError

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

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey


def test_public_exception_hierarchy_is_rooted_at_substrate_error():
    # The public exception hierarchy a consumer catches: every named class is importable from
    # its owning module and is a subclass of SubstrateError.
    from substrate.kernel.errors import (
        BusLockedError,
        FsyncError,
        InputTypeError,
        ProducerNotFound,
        RecordIncompleteError,
        SequenceOutOfRange,
        SubstrateError,
        UnsupportedPlatformError,
    )
    from substrate.kernel.registration import RegistrationError
    from substrate.replay import ReplayError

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

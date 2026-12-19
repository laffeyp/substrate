# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the base class of nine public errors, and the old names of two that were renamed."""

import pytest

from substrate.exceptions import (
    BusLockedError,
    FsyncError,
    InputTypeError,
    ProducerNotFound,
    ProducerNotFoundError,
    RegistrationError,
    SequenceOutOfRange,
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


@pytest.mark.parametrize(
    ("old", "renamed"),
    [
        (ProducerNotFound, ProducerNotFoundError),
        (SequenceOutOfRange, SequenceOutOfRangeError),
    ],
)
def test_an_old_name_still_catches_the_renamed_error(old, renamed):
    with pytest.raises(old, match="not in the record"):
        raise renamed("not in the record")

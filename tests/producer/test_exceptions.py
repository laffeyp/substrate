# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the old names of the embedding Producer's two errors still catch them."""

import pytest

from substrate.producer.exceptions import (
    EmbeddedRunFailed,
    EmbeddedRunFailedError,
    InnerRootRequired,
    InnerRootRequiredError,
)


def test_the_old_name_still_catches_a_failed_inner_run():
    with pytest.raises(EmbeddedRunFailed, match="the inner run failed"):
        raise EmbeddedRunFailedError(
            "the inner run failed", inner_run_id="01JINNER", inner_root="/runs/inner"
        )


def test_the_old_name_still_catches_a_missing_inner_root():
    with pytest.raises(InnerRootRequired, match="no inner root"):
        raise InnerRootRequiredError("no inner root")

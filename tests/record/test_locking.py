# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a locked run-record root refuses a second lock until the first is released."""

import pytest

from substrate.exceptions import BusLockedError
from substrate.record.locking import acquire_lock, release_lock


def test_second_runtime_against_locked_root_fails_fast(tmp_path):
    fd = acquire_lock(tmp_path, start_time=1.0)
    try:
        with pytest.raises(BusLockedError) as ei:
            acquire_lock(tmp_path, start_time=2.0)
        assert ei.value.advisory.get("pid") is not None
    finally:
        release_lock(fd)


def test_lock_is_reacquirable_after_release(tmp_path):
    fd = acquire_lock(tmp_path, start_time=1.0)
    release_lock(fd)
    fd2 = acquire_lock(tmp_path, start_time=2.0)
    release_lock(fd2)

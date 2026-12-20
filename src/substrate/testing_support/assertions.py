# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `substrate_testing.assertions`."""

from substrate_testing.assertions import (
    assert_event,
    assert_no_event,
    assert_sequence,
    normalize,
    pin_frames,
)

__all__ = ["assert_event", "assert_no_event", "assert_sequence", "normalize", "pin_frames"]

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the old name of the cancelled tool's error still catches it."""

import pytest

from substrate.tools.exceptions import ToolCancelled, ToolCancelledError


def test_the_old_name_still_catches_a_cancelled_tool():
    with pytest.raises(ToolCancelled, match="cancelled"):
        raise ToolCancelledError("cancelled")

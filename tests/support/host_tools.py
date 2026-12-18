# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A pytest mark that skips a test where the macOS `sips` tool is absent."""

from __future__ import annotations

import shutil

import pytest

requires_sips = pytest.mark.skipif(
    shutil.which("sips") is None, reason="sips is a macOS tool; read_image runs it"
)

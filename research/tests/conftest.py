# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Fixtures and collection rules for the research tests."""

from __future__ import annotations

import os
from pathlib import Path

import pytest


@pytest.fixture
def research_root() -> Path:
    return Path(__file__).resolve().parent.parent


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """The Docker tier (`swebench_harness`) is opt-in, decided here for every test in it.

    Until K266 each test gated itself: the binding test read SWEBENCH_HARNESS_ENABLE, and the
    container test probed Docker at import with 15 s timeouts. That one ran a real Docker grade in
    the default run whenever Docker answered in time, and skipped as "image not cached" when it did
    not, so the skip count changed between runs on one machine.
    """
    if os.environ.get("SWEBENCH_HARNESS_ENABLE") == "1":
        return
    skip = pytest.mark.skip(
        reason="SWEBENCH_HARNESS_ENABLE=1 not set — the Docker tier is opt-in "
        "(a swebench Docker run can take 10+ minutes under emulation)"
    )
    for item in items:
        if item.get_closest_marker("swebench_harness"):
            item.add_marker(skip)

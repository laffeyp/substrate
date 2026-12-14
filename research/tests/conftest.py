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
    if os.environ.get("SWEBENCH_HARNESS_ENABLE") == "1":
        return
    skip = pytest.mark.skip(
        reason="SWEBENCH_HARNESS_ENABLE=1 not set — the Docker tier is opt-in "
        "(a swebench Docker run can take 10+ minutes under emulation)"
    )
    for item in items:
        if item.get_closest_marker("swebench_harness"):
            item.add_marker(skip)

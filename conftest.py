# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Clears stale bytecode, gives the run its own `SUBSTRATE_HOME` and registers the live events."""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest

_TEST_HOME = tempfile.mkdtemp(prefix="substrate-kernel-test-home-")
os.environ["SUBSTRATE_HOME"] = _TEST_HOME


def pytest_configure(config: pytest.Config) -> None:
    sys.dont_write_bytecode = True
    sources = Path(__file__).parent / "src"
    for pycache in sources.rglob("__pycache__"):
        shutil.rmtree(pycache, ignore_errors=True)
    config.pluginmanager.import_plugin("tests.support.live_events")


@pytest.fixture(autouse=True, scope="session")
def _remove_test_substrate_home() -> Iterator[None]:
    yield
    shutil.rmtree(_TEST_HOME, ignore_errors=True)

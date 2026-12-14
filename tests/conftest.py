# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Fixtures substrate's tests share: the repository root and the released bundle home."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest

import substrate

os.environ.setdefault(
    "MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "substrate-tests-matplotlib")
)


@pytest.fixture
def repository_root() -> Path:
    return Path(substrate.__file__).resolve().parents[2]


@pytest.fixture
def released(monkeypatch: pytest.MonkeyPatch) -> None:
    from tests.support.python_home import release_bundle_home

    release_bundle_home(monkeypatch)

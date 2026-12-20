# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the coding gate gets PYTHONHOME back after release_python_home takes it away."""

from __future__ import annotations

from pathlib import Path

import pytest

from substrate.topologies.coding_flow.gate import gate_environment
from substrate_command_line.interpreter import (
    OWN_PYTHONHOME,
    own_interpreter_env,
    release_python_home,
)
from tests.support.python_home import BUNDLE


def test_the_coding_gate_gets_the_home_back(released: None) -> None:
    assert gate_environment(own_interpreter_env())["PYTHONHOME"] == BUNDLE


def test_nothing_changes_without_a_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    import os

    monkeypatch.delenv("PYTHONHOME", raising=False)
    monkeypatch.delenv(OWN_PYTHONHOME, raising=False)
    release_python_home()
    assert OWN_PYTHONHOME not in os.environ and "PYTHONHOME" not in gate_environment(
        own_interpreter_env()
    )

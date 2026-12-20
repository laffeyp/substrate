# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sets a bundled app's `PYTHONHOME` and releases it, for the Python-home tests."""

from __future__ import annotations

import pytest

from substrate_command_line.interpreter import OWN_PYTHONHOME, release_python_home

BUNDLE = "/Applications/Substrate.app/Contents/Resources/python"


def release_bundle_home(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PYTHONHOME", BUNDLE)
    monkeypatch.setenv(OWN_PYTHONHOME, "")
    monkeypatch.delenv(OWN_PYTHONHOME)
    release_python_home()

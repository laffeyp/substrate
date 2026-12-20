# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the directory substrate keeps its state in."""

from pathlib import Path

import pytest

from substrate import substrate_home


def test_the_home_is_the_one_the_environment_names(monkeypatch, tmp_path):
    monkeypatch.setenv("SUBSTRATE_HOME", str(tmp_path))

    assert substrate_home() == tmp_path


@pytest.mark.parametrize("configured", [None, ""])
def test_without_a_name_in_the_environment_it_is_in_the_home_of_the_user(monkeypatch, configured):
    if configured is None:
        monkeypatch.delenv("SUBSTRATE_HOME", raising=False)
    else:
        monkeypatch.setenv("SUBSTRATE_HOME", configured)

    assert substrate_home() == Path.home() / ".substrate"

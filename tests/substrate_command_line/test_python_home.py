# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a released Python home leaves PYTHONHOME unset and the app interpreter keeps it."""

import os

from substrate_command_line.interpreter import OWN_PYTHONHOME, own_interpreter_env
from tests.support.python_home import BUNDLE


def test_the_release_moves_the_home_aside(released: None) -> None:
    assert "PYTHONHOME" not in os.environ
    assert os.environ[OWN_PYTHONHOME] == BUNDLE


def test_the_environment_of_the_own_interpreter_has_the_home_back(released: None) -> None:
    assert own_interpreter_env()["PYTHONHOME"] == BUNDLE


def test_a_home_that_is_set_is_not_replaced() -> None:
    environment = {"PYTHONHOME": "/x", OWN_PYTHONHOME: BUNDLE}

    assert own_interpreter_env(environment) == environment

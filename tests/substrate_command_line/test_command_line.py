# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the verbs of the command `substrate` and the help it prints."""

import pytest
from click.testing import CliRunner

from substrate_command_line import main
from substrate_command_line.utils import EXIT_OK

VERBS = [
    "conformance",
    "inspect",
    "install",
    "narrate",
    "replay",
    "resume",
    "run",
    "stats",
    "tail",
    "validate",
]
VERBS_OF_THE_APP = ("builder", "bundle", "chat", "daemon", "handoff", "language", "session")


def test_the_command_has_its_ten_verbs() -> None:
    assert sorted(main.commands) == VERBS


def test_the_help_lists_the_ten_verbs() -> None:
    result = CliRunner().invoke(main, ["--help"])

    listed = [line.split()[0] for line in result.output.split("Commands:")[1].split("\n") if line]
    assert result.exit_code == EXIT_OK, result.output
    assert listed == VERBS


def test_the_command_without_a_verb_prints_its_help() -> None:
    result = CliRunner().invoke(main, [])

    assert result.exit_code == EXIT_OK, result.output
    assert result.output == CliRunner().invoke(main, ["--help"]).output


@pytest.mark.parametrize("verb", VERBS_OF_THE_APP)
def test_a_verb_of_the_app_is_not_a_verb_of_the_library(verb: str) -> None:
    result = CliRunner().invoke(main, [verb])

    assert result.exit_code != EXIT_OK
    assert "No such command" in result.output

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of code evolution runs the generations and candidates it is given."""

import pytest

from example_topologies.code_evolution import Evolved, Genome
from example_topologies.code_evolution.command_line import main
from example_topologies.recorded_events import recorded


def test_the_command_runs_the_generations_and_candidates_it_is_given(tmp_path):
    exit_code = main(["--root", str(tmp_path), "--generations", "1", "--candidates", "2"])

    genomes = sorted((genome.gen, genome.slot) for genome in recorded(tmp_path, Genome))
    assert exit_code == 0
    assert genomes == [(1, 0), (1, 1)]
    assert recorded(tmp_path, Evolved)


@pytest.mark.parametrize(
    ("flag", "number", "message"),
    [
        ("--generations", "0", "max_generations must be >= 1, got 0"),
        ("--candidates", "0", "candidates must be >= 1, got 0"),
        ("--elite-size", "-1", "elite_size must be >= 0, got -1"),
        ("--patience", "0", "patience must be >= 1, got 0"),
    ],
)
def test_a_number_the_search_cannot_keep_to_is_a_usage_error(
    tmp_path, capsys, flag, number, message
):
    with pytest.raises(SystemExit):
        main(["--root", str(tmp_path), flag, number])

    assert message in capsys.readouterr().err

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that every example runs with `python -m`, and that the command line reads its records."""

import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

import example_topologies
from example_topologies.ci_configurations import CI_CONFIGURATIONS
from substrate_command_line import main
from substrate_command_line.utils import EXIT_CONFIG, EXIT_OK
from substrate.event.kinds import RUN_FINALISED, RUN_STARTED

EXAMPLES = Path(example_topologies.__file__).parent
RUNNABLE = sorted(path.parent.name for path in EXAMPLES.glob("*/__main__.py"))
RECORDS = sorted(EXAMPLES.glob("*/records/*.record"))
FLAGS = {
    "code_evolution": ["--generations", "1", "--candidates", "1"],
    "fanout_review": ["--ref", "HEAD"],
}
PAUSED = 2


def _name(record):
    return f"{record.parent.parent.name}-{record.stem}"


@pytest.mark.timeout(60)
@pytest.mark.parametrize("name", RUNNABLE)
def test_an_example_runs_with_python_m(name, tmp_path, repository_root):
    root = tmp_path / name
    command = [
        sys.executable,
        "-m",
        f"example_topologies.{name}",
        "--root",
        str(root),
        *FLAGS.get(name, []),
    ]

    finished = subprocess.run(
        command, cwd=repository_root, capture_output=True, text=True, check=False
    )

    assert finished.returncode == (PAUSED if name == "pipeline" else 0), finished.stderr
    assert finished.stdout == f"{root}\n"


@pytest.mark.parametrize("record", RECORDS, ids=_name)
def test_tail_shows_a_committed_record_from_its_start_to_its_end(record):
    result = CliRunner().invoke(main, ["tail", str(record)])

    assert result.exit_code == EXIT_OK, result.output
    assert RUN_STARTED in result.output
    assert RUN_FINALISED in result.output


@pytest.mark.parametrize("record", RECORDS, ids=_name)
def test_replay_verifies_the_decisions_of_a_committed_record(record):
    result = CliRunner().invoke(main, ["replay", str(record), "--level", "2"])

    assert result.exit_code == EXIT_OK, result.output
    assert "[OK] Level 2 replay successful." in result.output


def _run_by_name(name, root, repository_root):
    reference = f"example_topologies/ci_configurations.py:{name}"
    command = ["-m", "substrate", "run", "--topology-module", reference, "--root", str(root)]
    return subprocess.run(
        [sys.executable, "-P", *command],
        cwd=repository_root,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.timeout(60)
@pytest.mark.parametrize("name", sorted(CI_CONFIGURATIONS))
def test_the_substrate_command_runs_an_example_by_name(name, tmp_path, repository_root):
    finished = _run_by_name(name, tmp_path / name, repository_root)

    assert finished.returncode == EXIT_OK, finished.stderr
    assert finished.stdout == f"{tmp_path / name}\n"


def test_the_substrate_command_refuses_an_example_it_does_not_know(tmp_path, repository_root):
    refused = _run_by_name("nonesuch", tmp_path / "run", repository_root)

    assert refused.returncode == EXIT_CONFIG
    assert "no attribute 'nonesuch'" in refused.stderr

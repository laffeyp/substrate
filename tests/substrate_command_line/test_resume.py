# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate resume` goes on with a paused run by what its input gives."""

from pathlib import Path

import pytest
from click.testing import CliRunner, Result

from substrate.event.kinds import RUN_FINALISED
from substrate.producer.input_producer import input_producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology
from substrate_command_line import main
from substrate_command_line.utils import EXIT_CONFIG, EXIT_OK, EXIT_PAUSED
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology

_APPROVER = input_producer(ApprovalGranted)
stages = Topology(
    producers=(_APPROVER,),
    initial=pause_resume_topology.initial,
    termination=pause_resume_topology.termination,
    includes=(pause_resume_topology,),
)
no_function = "approval"


def approval() -> Initial[ApprovalGranted]:
    return Initial(_APPROVER, ApprovalGranted(approved=True))


def approval_event() -> ApprovalGranted:
    return ApprovalGranted(approved=True)


@pytest.fixture
def paused(tmp_path: Path) -> Path:
    arguments = ["--topology-module", f"{__file__}:stages", "--root", str(tmp_path)]
    result = CliRunner().invoke(main, ["run", *arguments, "--persistent"])
    assert result.exit_code == EXIT_PAUSED, result.output
    return tmp_path


def _resume(root: Path, *options: str) -> Result:
    arguments = [str(root), "--topology-module", f"{__file__}:stages"]
    return CliRunner().invoke(main, ["resume", *arguments, *options])


def _application_events(root: Path) -> list[tuple[str, object]]:
    return [
        (frame["kind"], frame["payload"])
        for frame in read_record(root)
        if not frame["kind"].startswith("substrate.")
    ]


@pytest.mark.parametrize("given", ["approval", "approval_event"])
def test_a_paused_run_goes_on_to_its_end_with_what_it_is_given(paused: Path, given: str) -> None:
    result = _resume(paused, "--input", f"{__file__}:{given}")

    frames = list(read_record(paused))
    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout == f"{paused}\n"
    assert _application_events(paused) == [
        ("Stage1Done", {"value": 1}),
        ("ApprovalGranted", {"approved": True}),
        ("Stage2Done", {"value": 2}),
    ]
    assert frames[-1]["kind"] == RUN_FINALISED
    assert [frame["seq"] for frame in frames] == list(range(len(frames)))


def test_a_tailed_resume_prints_the_event_it_is_given(paused: Path) -> None:
    result = _resume(paused, "--input", f"{__file__}:approval", "--tail")

    assert result.exit_code == EXIT_OK, result.output
    assert "approved=True" in result.stderr


def test_an_input_that_is_no_function_is_refused(paused: Path) -> None:
    result = _resume(paused, "--input", f"{__file__}:no_function")

    assert result.exit_code == EXIT_CONFIG
    assert result.stdout == f"{paused}\n"
    assert "no_function is not a function" in result.stderr


def test_a_resume_without_an_input_is_refused(paused: Path) -> None:
    result = _resume(paused)

    assert result.exit_code != EXIT_OK
    assert "Missing option '--input'" in result.output

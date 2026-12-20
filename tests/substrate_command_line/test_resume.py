# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate resume` goes on with a paused run by the Producer its input names."""

from pathlib import Path

from click.testing import CliRunner, Result

from substrate_command_line import main
from substrate_command_line.utils import EXIT_CONFIG, EXIT_OK, EXIT_PAUSED
from substrate.producer.input_producer import input_producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology

_APPROVER = input_producer(ApprovalGranted)
stages = Topology(
    producers=(_APPROVER,),
    initial=pause_resume_topology.initial,
    termination=pause_resume_topology.termination,
    includes=(pause_resume_topology,),
)
no_function = "approval"


def approval() -> Initial:
    return Initial(_APPROVER, ApprovalGranted(approved=True))


def _pause(root: Path) -> Result:
    arguments = ["--topology-module", f"{__file__}:stages", "--root", str(root), "--persistent"]
    return CliRunner().invoke(main, ["run", *arguments])


def _resume(root: Path, given: str, *options: str) -> Result:
    arguments = ["--topology-module", f"{__file__}:stages", "--input", f"{__file__}:{given}"]
    return CliRunner().invoke(main, ["resume", str(root), *arguments, *options])


def test_a_paused_run_goes_on_with_the_producer_it_is_given(tmp_path: Path) -> None:
    paused = _pause(tmp_path)

    resumed = _resume(tmp_path, "approval", "--tail")

    application = [frame for frame in read_record(tmp_path) if frame["producer"] is not None]
    assert (paused.exit_code, resumed.exit_code) == (EXIT_PAUSED, EXIT_OK), resumed.output
    assert [(frame["kind"], frame["payload"]) for frame in application] == [
        ("Stage1Done", {"value": 1}),
        ("ApprovalGranted", {"approved": True}),
        ("Stage2Done", {"value": 2}),
    ]
    assert "approved=True" in resumed.stderr


def test_an_input_that_is_no_function_is_refused(tmp_path: Path) -> None:
    _pause(tmp_path)

    refused = _resume(tmp_path, "no_function")

    assert refused.exit_code == EXIT_CONFIG
    assert refused.stdout == f"{tmp_path}\n"
    assert "no_function is not a function" in refused.stderr

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the conversation score command, which reports the calibration loss of each speaker."""

import re
import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

from substrate.runtime.execution import Runtime
from substrate.examples.conversation.score import EXIT_CONFIG, score
from substrate.examples.debate import debate_topology
from substrate.examples.natural_conversation import natural_conversation_topology


@pytest.mark.timeout(15)
async def test_score_surfaces_per_speaker_calibration(tmp_path):
    await Runtime(tmp_path / "nc").run(
        natural_conversation_topology(instruments=True, max_rounds=3)
    )
    res = CliRunner().invoke(score, [str(tmp_path / "nc")])
    assert res.exit_code == 0, res.output
    assert "calibration loss (brier" in res.output
    means = [float(m) for m in re.findall(r"mean=([\d.]+)", res.output)]
    assert means and max(means) > 0.0


@pytest.mark.timeout(15)
async def test_score_errors_without_grades(tmp_path):
    await Runtime(tmp_path / "d").run(debate_topology())
    res = CliRunner().invoke(score, [str(tmp_path / "d")])
    assert res.exit_code == EXIT_CONFIG
    assert "no Grade events" in res.output


@pytest.mark.timeout(15)
async def test_score_unknown_rule_errors(tmp_path):
    await Runtime(tmp_path / "nc").run(
        natural_conversation_topology(instruments=True, max_rounds=2)
    )
    res = CliRunner().invoke(score, [str(tmp_path / "nc"), "--rule", "nonesuch"])
    assert res.exit_code == EXIT_CONFIG
    assert "unknown scoring rule" in res.output


@pytest.mark.timeout(60)
async def test_score_runs_as_a_module(tmp_path):
    await Runtime(tmp_path / "nc").run(
        natural_conversation_topology(instruments=True, max_rounds=3)
    )
    root = Path(__file__).resolve().parents[3]
    out = subprocess.run(
        [sys.executable, "-m", "substrate.examples.conversation.score", str(tmp_path / "nc")],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=50,
    )
    assert out.returncode == 0, out.stderr[-2000:]
    assert "calibration loss (brier" in out.stdout

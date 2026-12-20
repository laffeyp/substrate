# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what the score command prints for a graded record, and what it refuses."""

import asyncio
import re
import subprocess
import sys

import pytest
from msgspec import Struct

from example_topologies.conversation import Conversation, Speaker
from example_topologies.conversation.instruments import Grader
from example_topologies.conversation.score import EXIT_CONFIG, main
from example_topologies.prompts import prompt_environment
from substrate import Initial, Producer, Topology
from substrate_language_models.deterministic_responder import DeterministicResponder

_PROMPTS = prompt_environment("example_topologies.conversation")


def _grader():
    return Grader(DeterministicResponder(seed=999), prompts=_PROMPTS, deterministic=True)


def _record_conversation(root, *instruments):
    conversation = Conversation(
        [Speaker(DeterministicResponder(seed=seed), system="") for seed in (0, 1)],
        prompts=_PROMPTS,
        rounds=3,
        instruments=instruments,
    )
    asyncio.run(conversation.run(root))
    return str(root)


def test_each_speaker_has_a_mean_loss(tmp_path, capsys):
    record = _record_conversation(tmp_path, _grader())

    assert main([record]) == 0

    printed = capsys.readouterr().out
    assert printed.startswith("calibration loss (brier, lower is better):\n")
    lines = re.findall(r"  (S\d): mean=([\d.]+)  n=(\d)", printed)
    assert [(speaker, count) for speaker, _, count in lines] == [("S1", "3"), ("S2", "3")]
    assert all(float(mean) > 0.0 for _, mean, _ in lines)


def test_the_rule_is_the_one_the_flag_names(tmp_path, capsys):
    main([_record_conversation(tmp_path, _grader()), "--rule", "spherical"])

    assert "(spherical, lower is better)" in capsys.readouterr().out


def test_a_record_without_grades_is_refused(tmp_path, capsys):
    record = _record_conversation(tmp_path)

    with pytest.raises(SystemExit) as refused:
        main([record])

    assert refused.value.code == EXIT_CONFIG
    assert "no Grade events" in capsys.readouterr().err


def test_an_unknown_rule_is_refused(tmp_path, capsys):
    record = _record_conversation(tmp_path, _grader())

    with pytest.raises(SystemExit) as refused:
        main([record, "--rule", "nonesuch"])

    assert refused.value.code == EXIT_CONFIG
    assert "unknown scoring rule 'nonesuch'" in capsys.readouterr().err


def test_a_malformed_grade_is_refused(tmp_path, capsys):
    class Grade(Struct, frozen=True):
        claim: str

    async def grade_badly(_):
        yield Grade(claim="S1-r1")

    grader = Producer(grade_badly, (Grade,))
    asyncio.run(Topology(producers=(grader,), initial=(Initial(grader, None),)).run(tmp_path))

    with pytest.raises(SystemExit) as refused:
        main([str(tmp_path)])

    assert refused.value.code == EXIT_CONFIG
    assert "malformed" in capsys.readouterr().err


@pytest.mark.timeout(60)
def test_the_command_runs_as_a_module(tmp_path, repository_root):
    record = _record_conversation(tmp_path, _grader())

    finished = subprocess.run(
        [sys.executable, "-m", "example_topologies.conversation.score", record],
        cwd=repository_root,
        capture_output=True,
        text=True,
        timeout=50,
    )

    assert finished.returncode == 0, finished.stderr
    assert "calibration loss (brier" in finished.stdout

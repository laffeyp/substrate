# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the flags every example shares, and what the run of an example prints and returns."""

from argparse import ArgumentParser
from pathlib import Path

import pytest
from msgspec import Struct

from example_topologies.command_line import model_flags, run_example, run_flags
from substrate.producer.producer import Producer
from substrate.termination.policy import Decision, TerminationPolicy, quiescence
from substrate.termination.recipes import any_of, pause_await_input
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(text):
    if not text:
        raise ValueError("nothing to write")
    yield Note(text=text)


class Memo(Topology):
    def __init__(self, text, termination=None):
        writer = Producer(write, (Note,))
        super().__init__(
            producers=(writer,), initial=(Initial(writer, text),), termination=termination
        )


def _is_written(context):
    return context.counts("Note") == 1


def _parsed(flags, *arguments):
    return ArgumentParser(parents=[flags]).parse_args(arguments)


def test_a_run_without_a_root_gets_a_new_folder_under_runs():
    first, second = _parsed(run_flags()), _parsed(run_flags())

    assert first.root.parent == second.root.parent == Path("runs")
    assert first.root != second.root


@pytest.mark.parametrize("root", ["notes.txt", "notes.txt/run"])
def test_a_root_that_is_or_lies_under_a_file_is_a_usage_error(tmp_path, capsys, root):
    (tmp_path / "notes.txt").touch()

    with pytest.raises(SystemExit) as refusal:
        _parsed(run_flags(), "--root", str(tmp_path / root))

    assert refusal.value.code == 2
    assert f"--root: {tmp_path / 'notes.txt'} is not a folder" in capsys.readouterr().err


def test_an_example_that_calls_a_model_takes_the_root_and_the_model():
    given = _parsed(model_flags(), "--root", "here", "--model", "llama3.2:1b")

    assert (given.root, given.model) == (Path("here"), "llama3.2:1b")


def test_no_model_is_named_unless_the_flag_is_given():
    assert _parsed(model_flags()).model is None


def test_an_example_without_a_model_refuses_the_model_flag(capsys):
    with pytest.raises(SystemExit):
        _parsed(run_flags(), "--model", "llama3.2:1b")

    assert "--model" in capsys.readouterr().err


def test_standard_output_is_the_place_of_the_record(tmp_path, capsys):
    run_example(Memo("tides").run(tmp_path / "memo"))

    assert capsys.readouterr().out == f"{tmp_path / 'memo'}\n"


def test_a_producer_that_fails_is_counted_on_standard_error(tmp_path, capsys):
    run_example(Memo("").run(tmp_path / "memo"))

    assert "1 of 1 Producers failed" in capsys.readouterr().err


def test_an_input_that_cannot_be_built_is_named_on_standard_error(tmp_path, capsys):
    run_example(Memo(2**60).run(tmp_path / "memo"))

    assert "0 of 0 Producers failed, 1 InputBuildFailed\n" in capsys.readouterr().err


def test_a_run_without_failures_names_none(tmp_path, capsys):
    run_example(Memo("tides").run(tmp_path / "memo"))

    assert capsys.readouterr().err.endswith(" s, 0 of 1 Producers failed\n")


@pytest.mark.parametrize(
    ("termination", "exit_code"),
    [
        (quiescence(), 0),
        (TerminationPolicy("never", lambda context: Decision.CONTINUE), 1),
        (any_of(pause_await_input(_is_written, "Approved"), quiescence()), 2),
    ],
    ids=["finalised", "failed", "paused"],
)
def test_the_exit_code_says_how_the_run_ended(tmp_path, termination, exit_code):
    assert run_example(Memo("tides", termination).run(tmp_path, persistent=True)) == exit_code

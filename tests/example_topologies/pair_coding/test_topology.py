# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the driver writes each chunk on the navigator's suggestion about the one before."""

import msgspec
import pytest

from example_topologies.pair_coding import (
    BoundaryKind,
    ChunkBoundary,
    CodeChunk,
    PairCoding,
    Suggestion,
)
from example_topologies.pair_coding.topology import DriverTurn, NavigatorTurn
from example_topologies.prompts import prompt_environment
from substrate import all_divergences, assert_replayable
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import InjectionApplied, ProducerStarted
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelUsage
from substrate_testing.time_budget import run_as_recorded
from example_topologies.recorded_events import recorded
from tests.support.trigger_firings import firings

_PROMPTS = prompt_environment("example_topologies.pair_coding")


def _pair(chunks=3, code=()):
    return PairCoding(
        "write solve()",
        driver=DeterministicResponder(seed=1),
        navigator=DeterministicResponder(seed=2),
        prompts=_PROMPTS,
        chunks=chunks,
        code=code,
        deterministic=True,
    )


@pytest.mark.parametrize("chunks", [1, 3, 10])
async def test_the_driver_writes_the_chunks_it_is_asked_for_in_order(tmp_path, chunks):
    events = await run_as_recorded(tmp_path, lambda: _pair(chunks))

    written = [chunk.chunk_index for chunk in recorded(tmp_path, CodeChunk)]
    assert written == list(range(chunks))
    assert len(recorded(tmp_path, ModelUsage)) == 2 * chunks
    assert len(firings(events, "next-chunk")) == chunks - 1
    assert events[-1]["kind"] == RUN_FINALISED


@pytest.mark.parametrize("chunks", [0, -1])
def test_fewer_than_one_chunk_is_refused(chunks):
    with pytest.raises(ValueError, match=f"chunks must be >= 1, got {chunks}"):
        _pair(chunks)


async def test_each_chunk_starts_the_driver_once_and_the_navigator_once(tmp_path):
    await run_as_recorded(tmp_path, _pair)

    started = [start.producer.kind for start in recorded(tmp_path, ProducerStarted)]
    assert started == ["drive", "navigate"] * 3


async def test_a_suggestion_names_the_event_of_its_chunk(tmp_path):
    events = await run_as_recorded(tmp_path, _pair)

    chunks = [event["seq"] for event in events if event["kind"] == "CodeChunk"]
    assert [suggestion.anchor_seq for suggestion in recorded(tmp_path, Suggestion)] == chunks


async def test_the_next_chunk_is_given_the_code_so_far_and_the_suggestion(tmp_path):
    events = await run_as_recorded(tmp_path, _pair)

    first, second, _ = recorded(tmp_path, CodeChunk)
    given = [
        msgspec.convert(firing["payload"]["resolved_input"], DriverTurn)
        for firing in firings(events, "next-chunk")
    ]
    assert [turn.written for turn in given] == [(first,), (first, second)]
    assert [turn.suggestion for turn in given] == recorded(tmp_path, Suggestion)[:2]
    assert len(recorded(tmp_path, InjectionApplied)) == 3


async def test_the_driver_adds_the_code_it_is_given_one_chunk_at_a_time(tmp_path):
    code = ["def solve(x):\n", "    y = x + 1\n", "    return y\n", "\n"]

    await run_as_recorded(tmp_path, lambda: _pair(code=code))

    assert [chunk.text for chunk in recorded(tmp_path, CodeChunk)] == code
    assert len(recorded(tmp_path, Suggestion)) == 4


async def test_a_boundary_follows_every_chunk(tmp_path):
    events = await run_as_recorded(tmp_path, _pair)

    kinds = [event["kind"] for event in events if event["kind"] in ("CodeChunk", "ChunkBoundary")]
    assert kinds == ["CodeChunk", "ChunkBoundary"] * 3
    assert set(recorded(tmp_path, ChunkBoundary)) == {
        ChunkBoundary(file_path="solution.py", kind=BoundaryKind.FUNCTION)
    }


async def test_the_navigator_is_given_the_code_so_far(tmp_path):
    events = await run_as_recorded(tmp_path, _pair)

    chunks = recorded(tmp_path, CodeChunk)
    given = [
        msgspec.convert(firing["payload"]["resolved_input"], NavigatorTurn).written
        for firing in firings(events, "to-navigator")
    ]
    assert given == [tuple(chunks[:1]), tuple(chunks[:2]), tuple(chunks)]


async def test_a_suggestion_has_room_for_a_text_of_its_own(tmp_path):
    await run_as_recorded(tmp_path, _pair)

    assert {suggestion.suggested_text for suggestion in recorded(tmp_path, Suggestion)} == {None}


async def test_two_runs_write_the_same_events(tmp_path):
    first = await run_as_recorded(tmp_path / "first", _pair)
    second = await run_as_recorded(tmp_path / "second", _pair)

    assert all_divergences(first, second) == []


def test_the_first_prompt_holds_the_task_alone():
    prompt = _PROMPTS.get_template("drive.j2").render(
        task="add two numbers", file_path="sum.py", chunks=[], suggestion=""
    )

    assert prompt == (
        "Write sum.py one part at a time. The task: add two numbers\n\n"
        "Reply with only the code of the next part."
    )


def test_a_later_prompt_holds_the_code_so_far_and_the_suggestion():
    prompt = _PROMPTS.get_template("drive.j2").render(
        task="add two numbers", file_path="sum.py", chunks=["a = 1", "b = 2"], suggestion="Add."
    )

    assert prompt == (
        "Write sum.py one part at a time. The task: add two numbers\n\n"
        "The parts so far:\na = 1\nb = 2\n\n"
        "Your partner's suggestion: Add.\n\n"
        "Reply with only the code of the next part."
    )


async def test_pair_coding_is_deterministic_unless_told_otherwise(tmp_path):
    pair = PairCoding(
        "write solve()",
        driver=DeterministicResponder(seed=1),
        navigator=DeterministicResponder(seed=2),
        prompts=_PROMPTS,
    )

    await pair.run(tmp_path)

    assert_replayable(tmp_path, "3a")

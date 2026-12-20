---
id: 114
status: pending
phase: 4
pass_kind: observation
---

# Sprint 114 — the turns of a conversation are tested

## scope

`tests/examples/conversation/test_topology.py` is created and takes the place of `test_conversation_engine.py`, which is removed. It checks the order of the turns, the end of the rounds, what a conversation refuses, the outcome, what a Turn keeps of an answer, what a model is asked, and the replay.

## prerequisites

- 018 (adds `Remembers` to `tests/support/model_call_stubs.py`)
- 101 (creates `tests/support/recorded_events.py`)
- 109 (creates `Conversation`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/conversation/test_conversation_engine.py`
- `tests/support/model_call_stubs.py`, as card 018 leaves it
- `examples/conversation/topology.py`, as card 109 creates it

## signal contract

### Emits

- none; the events are those of the conversation the test runs

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the old file checked is checked here, but for the early end at `converge_at`, which card 109 takes out.

## artifact contract

### Files created

- `tests/examples/conversation/test_topology.py`

### Files modified

- `tests/examples/conversation/test_conversation_engine.py`, removed

### Edits

**`tests/examples/conversation/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that speakers take turns in order, end in time, and record what their models answer."""

import pytest
from msgspec import Struct

from examples.conversation import Conversation, Outcome, Speaker, Turn
from examples.prompts import prompt_environment
from substrate import RegistrationError, RunStatus, assert_replayable, first_divergence
from substrate.models.deterministic_responder import DeterministicResponder
from tests.support.model_call_stubs import Remembers
from tests.support.recorded_events import recorded


class Verdict(Struct, frozen=True):
    speaker: int
    word: str


def _read_verdict(text, speaker):
    return Verdict(speaker=speaker, word="end") if text.endswith("end") else None


def _conversation(speakers=2, *, model=None, rounds=3, **options):
    return Conversation(
        [
            Speaker(model or DeterministicResponder(seed=seed), system=f"You are {seed}.")
            for seed in range(speakers)
        ],
        prompts=prompt_environment("examples.conversation"),
        rounds=rounds,
        **options,
    )


def _order(root):
    return [(turn.speaker, turn.round) for turn in recorded(root, Turn)]


async def test_two_speakers_alternate_until_the_rounds_are_spent(tmp_path):
    result = await _conversation(rounds=3).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert _order(tmp_path) == [(1, 1), (2, 1), (1, 2), (2, 2), (1, 3), (2, 3)]


async def test_three_speakers_take_turns_in_order(tmp_path):
    await _conversation(3, rounds=2).run(tmp_path)

    assert _order(tmp_path) == [(1, 1), (2, 1), (3, 1), (1, 2), (2, 2), (3, 2)]


def test_one_speaker_is_no_conversation():
    with pytest.raises(RegistrationError, match="at least 2 speakers"):
        _conversation(1)


@pytest.mark.parametrize("rounds", [0, -3])
def test_a_conversation_of_no_rounds_is_refused(rounds):
    with pytest.raises(RegistrationError, match="at least 1 round"):
        _conversation(rounds=rounds)


async def test_a_turn_drops_the_label_a_model_puts_before_its_answer(tmp_path):
    await _conversation(model=Remembers(" S1: S2: I agree."), rounds=1).run(tmp_path)

    assert [turn.text for turn in recorded(tmp_path, Turn)] == ["I agree.", "I agree."]


async def test_an_outcome_is_read_past_the_end_of_the_recorded_turn(tmp_path):
    model = Remembers("x" * 800 + " end")

    await _conversation(model=model, rounds=1, outcome=Outcome(Verdict, _read_verdict)).run(
        tmp_path
    )

    assert {len(turn.text) for turn in recorded(tmp_path, Turn)} == {700}
    assert recorded(tmp_path, Verdict) == [Verdict(1, "end"), Verdict(2, "end")]


async def test_an_answer_without_an_outcome_records_none(tmp_path):
    model = Remembers("I am still thinking.")

    await _conversation(model=model, rounds=1, outcome=Outcome(Verdict, _read_verdict)).run(
        tmp_path
    )

    assert recorded(tmp_path, Verdict) == []


async def test_a_model_is_asked_with_its_system_prompt_and_the_turns_so_far(tmp_path):
    model = Remembers("Tides.")

    await _conversation(model=model, rounds=1).run(tmp_path)

    first, second = model.requests
    assert (first.system, first.prompt) == (
        "You are 0.",
        "You are speaker 1. Open the conversation.",
    )
    assert second.system == "You are 1."
    assert "so far:\n\nS1: Tides.\n\nWrite speaker 2's NEXT turn" in second.prompt


async def test_the_same_stand_ins_hold_the_same_conversation(tmp_path):
    await _conversation(deterministic=True).run(tmp_path / "first")
    await _conversation(deterministic=True).run(tmp_path / "second")

    assert first_divergence(tmp_path / "first", tmp_path / "second") is None


@pytest.mark.parametrize("level", ["2", "3a"])
async def test_the_record_of_a_conversation_replays(tmp_path, level):
    await _conversation(deterministic=True).run(tmp_path)

    replayed = assert_replayable(tmp_path, level)

    assert replayed.decisions_verified == 6
```

**`tests/examples/conversation/test_conversation_engine.py`**: `git rm` the file.

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/conversation/test_topology.py)" -eq 10'`
- `sh -c '! test -e tests/examples/conversation/test_conversation_engine.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_topology.py` returns 0

## observation contract

### Input fixtures

- `DeterministicResponder`s, and a `Remembers`, which gives one answer and keeps what it was asked.

### Expected runtime signals

- Two speakers over three rounds: six `Turn`, one `TriggerFired` for each, then `substrate.RunFinalised`.
- An answer of 804 characters that ends with the outcome: a `Turn` of 700 and the outcome event.

## rules

- 12: `Remembers` and `recorded` are the suite's own helpers.
- 21: each test checks one behavior, through the class and its record. The model is the one thing replaced.

## done criteria

The ten tests, twelve cases, pass, and the old file is gone.

## notes

`CHUNKS.md` orders the removal (C12). Of the old tests, `test_round_robin_runs_to_budget` is the first here, `test_n_speakers_round_robin` the second, and `test_conversation_is_deterministic_and_replays_level_2` the last two.

`test_convergence_stops_early` has no successor. C12 keeps every test but one that names a path the card moves, and the plan says "Code there that nothing calls is used or deleted". The two meet here: this test was the only caller of `converge_at`, so the behavior existed for its test alone. The plan governs the pass and the checklist serves it, so the test goes with the behavior.

Level 3a is refused when a Producer is not declared deterministic, so its case also checks that `deterministic` reaches the record. The six decisions are the initial start and the five Triggers that fired.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

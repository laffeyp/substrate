---
id: 112
status: pending
phase: 4
pass_kind: observation
---

# Sprint 112 — the grader is tested in a conversation

## scope

`tests/examples/conversation/test_grader.py` is created and takes the place of `test_instruments_grader.py`, which is removed. It runs a conversation with the grader and one without, and scores the Grades.

## prerequisites

- 101 (creates `tests/support/recorded_events.py`)
- 109 (creates `Conversation`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/conversation/test_instruments_grader.py`
- `examples/conversation/topology.py`, as card 109 creates it
- `examples/conversation/instruments/grader.py`, as card 107 creates it

## signal contract

### Emits

- none; the events are those of the conversation the test runs

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the old file checked is checked here.

## artifact contract

### Files created

- `tests/examples/conversation/test_grader.py`

### Files modified

- `tests/examples/conversation/test_instruments_grader.py`, removed

### Edits

**`tests/examples/conversation/test_grader.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the grader grades every Turn and that its Grades are scored by speaker."""

import pytest

from examples.conversation import Conversation, Speaker, Turn
from examples.conversation.instruments import Grade, Grader, ScoringRule, losses_by_speaker
from examples.prompts import prompt_environment
from substrate import RunStatus
from substrate.models.deterministic_responder import DeterministicResponder
from tests.support.recorded_events import recorded


def _conversation(*instruments):
    return Conversation(
        [Speaker(DeterministicResponder(seed=seed), system="") for seed in (0, 1)],
        prompts=prompt_environment("examples.conversation"),
        rounds=3,
        instruments=instruments,
    )


async def test_every_turn_is_graded_once_and_the_run_ends(tmp_path):
    result = await _conversation(Grader()).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    graded = [(grade.speaker, grade.round) for grade in recorded(tmp_path, Grade)]
    assert graded == [(turn.speaker, turn.round) for turn in recorded(tmp_path, Turn)]
    assert len(graded) == 6


async def test_a_grade_is_a_confidence_and_an_outcome(tmp_path):
    await _conversation(Grader()).run(tmp_path)

    grades = recorded(tmp_path, Grade)
    assert all(0.0 <= grade.prior_confidence <= 1.0 for grade in grades)
    assert {grade.observed_outcome for grade in grades} <= {0.0, 1.0}


async def test_the_grades_are_scored_by_speaker(tmp_path):
    await _conversation(Grader()).run(tmp_path)
    grades = recorded(tmp_path, Grade)

    losses = losses_by_speaker(grades, ScoringRule.BRIER)

    assert losses.keys() == {1, 2}
    assert losses[1] == pytest.approx(
        [(g.prior_confidence - g.observed_outcome) ** 2 for g in grades if g.speaker == 1]
    )
    assert all(loss > 0.0 for loss in losses[1])


async def test_a_conversation_without_the_grader_records_no_grade(tmp_path):
    await _conversation().run(tmp_path)

    assert recorded(tmp_path, Grade) == []
```

**`tests/examples/conversation/test_instruments_grader.py`**: `git rm` the file.

### Content assertions

- `sh -c 'test "$(grep -c "^async def test_" tests/examples/conversation/test_grader.py)" -eq 4'`
- `sh -c '! test -e tests/examples/conversation/test_instruments_grader.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_grader.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_grader.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_grader.py` returns 0

## observation contract

### Input fixtures

- A conversation of two stand-ins over three rounds, with the grader and without.

### Expected runtime signals

- Six `Turn` and six `Grade` with it; six `Turn` and no `Grade` without it.

## rules

- 21: the tests run the Topology and read its record.

## done criteria

The four tests pass, and the old file is gone.

## notes

`CHUNKS.md` orders the removal (C12). `test_grader_emits_grades_and_they_score` went to the first three tests, `test_scoring_off_emits_no_grades` to the fourth. A loss is never 0, because a confidence is between 0.05 and 0.94 and an outcome is 0 or 1.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

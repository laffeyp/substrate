---
id: 142
status: pending
phase: 4
pass_kind: observation
---

# Sprint 142 — what the instruments change is tested

## scope

`tests/examples/natural_conversation/test_topology.py` is created and takes the place of `tests/examples/conversation/test_natural_conversation_ablation.py`, which is removed. It runs the conversation with and without its instruments and compares the two records.

## prerequisites

- 101 (creates `tests/support/recorded_events.py`)
- 140 (creates the stand-ins and the prompts)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/conversation/test_natural_conversation_ablation.py`
- `tests/support/trigger_firings.py`
- `examples/natural_conversation/`, as card 140 leaves it

## signal contract

### Emits

- none; the events are those of the conversations the test runs

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the old file checked is checked here.

## artifact contract

### Files created

- `tests/examples/natural_conversation/test_topology.py`

### Files modified

- `tests/examples/conversation/test_natural_conversation_ablation.py`, removed

### Edits

**`tests/examples/natural_conversation/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the instruments change what two speakers say, and are absent when left out."""

import pytest

from examples.conversation import Turn
from examples.conversation.instruments import CommonGround, Grade, Repair
from examples.natural_conversation import INSTRUMENTS, NaturalConversation
from examples.natural_conversation.ci_configuration import PROMPTS, STAND_INS
from substrate import first_divergence, read_record
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings


def _conversation(instruments):
    return NaturalConversation(*STAND_INS, prompts=PROMPTS, rounds=3, instruments=instruments)


@pytest.mark.parametrize("finding", [CommonGround, Repair, Grade])
async def test_an_instrument_answers_every_turn_and_only_when_it_listens(tmp_path, finding):
    await _conversation(INSTRUMENTS).run(tmp_path / "with")
    await _conversation(()).run(tmp_path / "bare")

    assert len(recorded(tmp_path / "with", finding)) == 6
    assert recorded(tmp_path / "bare", finding) == []


async def test_the_next_speaker_is_given_what_the_instruments_found(tmp_path):
    await _conversation(INSTRUMENTS).run(tmp_path)

    later_turns = firings(list(read_record(tmp_path)), "speaker-1-on-turn")
    given = [firing["payload"]["resolved_input"] for firing in later_turns]
    assert len(given) == 2
    assert all(request["common_ground"] and request["repair"] for request in given)


async def test_the_instruments_change_what_is_said_and_not_how_often(tmp_path):
    await _conversation(INSTRUMENTS).run(tmp_path / "with")
    await _conversation(()).run(tmp_path / "bare")

    with_instruments, bare = (recorded(tmp_path / name, Turn) for name in ("with", "bare"))
    assert len(with_instruments) == len(bare) == 6
    assert with_instruments != bare


@pytest.mark.parametrize("instruments", [(), INSTRUMENTS], ids=["bare", "with"])
async def test_the_same_stand_ins_give_the_same_record(tmp_path, instruments):
    for name in ("first", "second"):
        await _conversation(instruments).run(tmp_path / name)

    assert first_divergence(tmp_path / "first", tmp_path / "second") is None
```

**`tests/examples/conversation/test_natural_conversation_ablation.py`**: `git rm` the file.

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/natural_conversation/test_topology.py)" -eq 4'`
- `sh -c '! test -e tests/examples/conversation/test_natural_conversation_ablation.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/natural_conversation/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/natural_conversation/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/natural_conversation/test_topology.py` returns 0

## observation contract

### Input fixtures

- The two stand-ins of the CI configuration, over three rounds.

### Expected runtime signals

- Six `Turn` either way; six each of `CommonGround`, `Repair` and `Grade` with the instruments, and none without.

## rules

- 21: the two ways of running are compared through their records.

## done criteria

The four tests, seven cases, pass, and the old file is gone.

## notes

`CHUNKS.md` orders the removal (C12). `test_ablation_delta` went to the first three tests, `test_both_arms_are_deterministic` to the fourth.

Speaker 1 is given a finding at each of its two later turns, because it always answers a Turn that at least one other stands before.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

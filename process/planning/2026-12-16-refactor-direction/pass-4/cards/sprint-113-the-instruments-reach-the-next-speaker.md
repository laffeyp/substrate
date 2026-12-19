---
id: 113
status: pending
phase: 4
pass_kind: observation
---

# Sprint 113 — what the instruments find is tested

## scope

`tests/examples/conversation/test_instruments.py` is created and takes the place of `test_conversation_declared.py`, which is removed. It checks what the common ground and the repair cue record, that the next speaker's input and prompt hold it, and that each instrument's Trigger is named after its Producer.

## prerequisites

- 101 (creates `tests/support/recorded_events.py`)
- 109 (creates `Conversation`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/conversation/test_conversation_declared.py`
- `tests/support/trigger_firings.py`
- `examples/conversation/topology.py`, as card 109 creates it
- `examples/conversation/instruments/common_ground.py` and `repair.py`, as cards 105 and 106 create them

## signal contract

### Emits

- none; the events are those of the conversation the test runs

### Consumes

- the files under `context_files`

### Invariants

- The behavior the old file checked is checked here.

## artifact contract

### Files created

- `tests/examples/conversation/test_instruments.py`

### Files modified

- `tests/examples/conversation/test_conversation_declared.py`, removed

### Edits

**`tests/examples/conversation/test_instruments.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what the instruments record after a Turn, and that the next speaker is given it."""

import pytest

from examples.conversation import Conversation, Speaker
from examples.conversation.instruments import (
    CommonGround,
    CommonGroundKeeper,
    Grader,
    Repair,
    RepairDetector,
)
from examples.prompts import prompt_environment
from substrate import read_record
from substrate.models.model_call import ModelResponse, ModelUsage
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings


class _CountingModel:
    def __init__(self):
        self.prompts = []

    async def respond(self, request):
        self.prompts.append(request.prompt)
        return ModelResponse(
            text=f"thought {len(self.prompts)}", usage=ModelUsage("counting", 0, 0, 0)
        )


def _conversation(model, *instruments):
    return Conversation(
        [Speaker(model, system=""), Speaker(model, system="")],
        prompts=prompt_environment("examples.conversation"),
        rounds=2,
        instruments=instruments,
    )


@pytest.mark.parametrize("instrument", [CommonGroundKeeper, RepairDetector, Grader])
def test_the_trigger_of_an_instrument_is_named_after_its_producer(instrument):
    (trigger,) = instrument().triggers

    assert trigger.id == f"{trigger.start.kind}-on-turn"


async def test_the_common_ground_is_the_last_three_turns(tmp_path):
    await _conversation(_CountingModel(), CommonGroundKeeper()).run(tmp_path)

    assert [ground.facts for ground in recorded(tmp_path, CommonGround)] == [
        ("S1: thought 1",),
        ("S1: thought 1", "S2: thought 2"),
        ("S1: thought 1", "S2: thought 2", "S1: thought 3"),
        ("S2: thought 2", "S1: thought 3", "S2: thought 4"),
    ]


async def test_repair_is_called_for_in_the_even_rounds(tmp_path):
    await _conversation(_CountingModel(), RepairDetector()).run(tmp_path)

    repairs = recorded(tmp_path, Repair)
    assert [(repair.round, str(repair.status)) for repair in repairs] == [
        (1, "ok"),
        (1, "ok"),
        (2, "misaligned"),
        (2, "misaligned"),
    ]


async def test_a_speaker_is_given_what_was_found_before_the_turn_it_answers(tmp_path):
    await _conversation(_CountingModel(), CommonGroundKeeper(), RepairDetector()).run(tmp_path)

    (second_of_round_two,) = firings(list(read_record(tmp_path)), "speaker-2-on-turn")[1:]
    given = second_of_round_two["payload"]["resolved_input"]
    assert given["common_ground"]["facts"] == ["S1: thought 1", "S2: thought 2"]
    assert given["repair"]["status"] == "ok"


async def test_the_prompt_holds_the_common_ground_and_the_call_for_repair(tmp_path):
    model = _CountingModel()
    conversation = Conversation(
        [Speaker(model, system=""), Speaker(model, system="")],
        prompts=prompt_environment("examples.conversation"),
        rounds=3,
        instruments=(CommonGroundKeeper(), RepairDetector()),
    )

    await conversation.run(tmp_path)

    assert "REQUIRES REPAIR" not in model.prompts[3]
    assert model.prompts[4].endswith(
        "\nCOMMON GROUND SO FAR: ['S1: thought 1', 'S2: thought 2', 'S1: thought 3']"
        "\nREQUIRES REPAIR: deterministic misalignment cue (round parity)"
    )
```

**`tests/examples/conversation/test_conversation_declared.py`**: `git rm` the file.

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/conversation/test_instruments.py)" -eq 5'`
- `sh -c '! test -e tests/examples/conversation/test_conversation_declared.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_instruments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_instruments.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_instruments.py` returns 0

## observation contract

### Input fixtures

- A stand-in model that numbers its answers and keeps the prompts it is asked.

### Expected runtime signals

- After Turn 1 and Turn 2, `CommonGround` holds one and two facts, and `Repair` is `ok`.
- The fourth speaker's `TriggerFired` holds the common ground found after the second Turn, because the third is staged after it fires.

## rules

- 21: the model is the outside world, and the one thing replaced.

## done criteria

The five tests pass, and the old file is gone.

## notes

`CHUNKS.md` orders the removal (C12). The old test asked that the Trigger's id equal the Producer's kind, both pinned to `common-ground`; the first test here asks that the id follow from the kind, for all three instruments.

What a speaker is given lags one Turn: the Trigger fires on the Turn that the instruments also answer. The old engine did the same; its committed record shows the third speaker holding the fact of the first Turn alone.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

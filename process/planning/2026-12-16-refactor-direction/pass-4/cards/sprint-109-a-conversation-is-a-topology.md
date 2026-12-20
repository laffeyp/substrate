---
id: 109
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 109 — a conversation is a named Topology

## scope

`examples/conversation/topology.py` is created. `Conversation(Topology)` takes the speakers, the prompts, the number of rounds and the instruments, and runs the turns round-robin until the rounds are spent. This card finishes the package's face.

## prerequisites

- 105, 106, 107 (create the instruments and finish their face)
- 108 (creates the templates of a turn)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/conversation/engine.py`
- `src/substrate/topology/topology.py`, `includes`
- `src/substrate/predicate/predicate.py`
- `tests/topology/test_run.py`, `Essay`
- `examples/conversation/events.py`, as card 102 creates it
- `examples/conversation/__init__.py`, as card 102 creates it
- `examples/conversation/instruments/`, as card 107 leaves it

## signal contract

### Emits

- `Turn`, and the outcome event an example gives; no tag of the locked vocabulary is added

### Consumes

- the files under `context_files`

### Invariants

- The order of the turns, the 700 characters a recorded Turn keeps, and the removal of a leading `S1:` are as before.
- An outcome is read from the whole answer, not from the Turn that was cut.
- An instrument fires before the next speaker does.
- A conversation has at least two speakers and one round.

## artifact contract

### Files created

- `examples/conversation/topology.py`

### Files modified

- `examples/conversation/__init__.py`

### Edits

**`examples/conversation/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A conversation in which the speakers take turns, round after round, over one transcript."""

from __future__ import annotations

import re
from collections.abc import AsyncIterator, Callable, Iterable, Sequence

from jinja2 import Environment
from msgspec import Struct

from substrate import Ctx, Initial, Predicate, Producer, RegistrationError, Topology, Trigger
from substrate.models.model_call import ModelRequest, Responder

from .events import TRANSCRIPT, Turn
from .instruments import COMMON_GROUND, REPAIR, CommonGround, Repair

TURN_MAX_CHARACTERS = 700
_SPEAKER_LABELS = re.compile(r"^\s*(S\d+:\s*)+")


class Speaker:
    def __init__(self, responder: Responder, *, system: str) -> None:
        self.responder = responder
        self.system = system


class Outcome:
    def __init__(self, event: type[Struct], read: Callable[[str, int], Struct | None]) -> None:
        self.event = event
        self.read = read


class TurnRequest(Struct, frozen=True):
    speaker: int
    round: int
    turns: tuple[Turn, ...] = ()
    common_ground: CommonGround | None = None
    repair: Repair | None = None


class Conversation(Topology):
    def __init__(
        self,
        speakers: Sequence[Speaker],
        *,
        prompts: Environment,
        rounds: int,
        deterministic: bool = False,
        outcome: Outcome | None = None,
        instruments: Iterable[Topology] = (),
    ) -> None:
        if len(speakers) < 2:
            raise RegistrationError("a conversation needs at least 2 speakers")
        if rounds < 1:
            raise RegistrationError("a conversation needs at least 1 round")
        producers = tuple(
            Producer(
                _turn_body(speaker, prompts, outcome),
                (Turn,) if outcome is None else (Turn, outcome.event),
                key=number,
                deterministic=deterministic,
            )
            for number, speaker in enumerate(speakers, start=1)
        )
        turn_taking = Topology(
            producers=producers,
            views=(TRANSCRIPT,),
            triggers=tuple(
                _turn_trigger(producer, number, speakers=len(producers), rounds=rounds)
                for number, producer in enumerate(producers, start=1)
            ),
        )
        super().__init__(
            initial=(Initial(producers[0], TurnRequest(speaker=1, round=1)),),
            includes=(*instruments, turn_taking),
        )


def _turn_body(
    speaking: Speaker, prompts: Environment, outcome: Outcome | None
) -> Callable[[TurnRequest], AsyncIterator[Struct]]:
    async def speaker(request: TurnRequest) -> AsyncIterator[Struct]:
        model_request = ModelRequest(prompt=_prompt(prompts, request), system=speaking.system)
        answer = await speaking.responder.respond(model_request)
        text = _SPEAKER_LABELS.sub("", answer.text)
        yield Turn(speaker=request.speaker, text=text[:TURN_MAX_CHARACTERS], round=request.round)
        reached = None if outcome is None else outcome.read(text, request.speaker)
        if reached is not None:
            yield reached

    return speaker


def _prompt(prompts: Environment, request: TurnRequest) -> str:
    if not request.turns:
        return prompts.get_template("open.j2").render(speaker=request.speaker)
    ground, repair = request.common_ground, request.repair
    return prompts.get_template("next_turn.j2").render(
        speaker=request.speaker,
        turns=request.turns,
        common_ground=[] if ground is None else list(ground.facts),
        repair_note="" if repair is None else repair.note,
    )


def _turn_trigger(
    producer: Producer[TurnRequest, Struct], number: int, *, speakers: int, rounds: int
) -> Trigger[Turn, TurnRequest]:
    previous = number - 1 or speakers

    def round_to_take(context: Ctx[Turn]) -> int:
        return context.event.round + 1 if number == 1 else context.event.round

    def turn_request(context: Ctx[Turn]) -> TurnRequest:
        return TurnRequest(
            speaker=number,
            round=round_to_take(context),
            turns=context[TRANSCRIPT],
            common_ground=context[COMMON_GROUND],
            repair=context[REPAIR],
        )

    follows: Predicate[Ctx[Turn]] = Predicate(lambda context: context.event.speaker == previous)
    has_round_left: Predicate[Ctx[Turn]] = Predicate(
        lambda context: round_to_take(context) <= rounds
    )
    return Trigger(on=Turn, start=producer, when=follows & has_round_left, input=turn_request)
```

**`examples/conversation/__init__.py`**, the last three lines, as card 102 creates them. Old:

```python
from .events import Turn

__all__ = ["Turn"]
```

New:

```python
from .events import Turn
from .topology import Conversation, Outcome, Speaker

__all__ = ["Conversation", "Outcome", "Speaker", "Turn"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.conversation import Conversation, Outcome, Speaker, Turn"`
- `uv run --locked --extra dev --python 3.12 python -c "from examples.conversation.instruments.scoring import ScoringRule"`
- `sh -c '! grep -rnE "Fragment|KindBuffer|walkthrough|[Cc]onverge|\bAny\b|substrate.examples" examples/conversation --include=*.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/conversation` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/conversation` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/conversation` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/conversation` returns 0

## observation contract

Card 114 observes the order of the turns, the end of the rounds, the two refusals, the outcome and the replay.

## rules

- 11: `converge_at`, its event and its termination are not written again, because no example calls them.
- 12: `Topology.includes`, `Predicate` and its `&`, and `kind_buffer` do what the engine wrote by hand or through `Fragment`. A Topology without a termination of its own ends when it is quiescent.
- 14: the constructor names its parts, the body takes one turn, and `_prompt` words it.
- 15: the parts are handed to `super().__init__`, and the class sets no attribute. `Speaker` and `Outcome` show their own constructors.
- 16: the input is written into the record, so it is a frozen Struct. A `Speaker` holds a live Responder and an `Outcome` a function; neither is written out, so they are classes.
- 18: the Responders and the templates are handed in.
- 19: too few speakers or rounds are refused when the conversation is made, before anything is recorded.

## done criteria

`Conversation([...], prompts=..., rounds=3)` is a Topology that runs itself.

## notes

The old engine could end early: `converge_at` named the speaker and the round at which one would record `Converged`. Its one caller was a test, and no example, flag or configuration gave it a value. The plan governs: "Code there that nothing calls is used or deleted". So the parameter, the event and the threshold that waited for it go, and card 114 says what becomes of the test.

`includes` appends the included parts after the class's own, in order. The turn-taking is therefore an included part too, after the instruments, so that their Triggers answer a Turn before the next speaker's does. Were the order the other way, a fast speaker would answer before the common ground of the last Turn was staged. A probe with one instrument showed the order the engine has today.

The system prompt goes to the model in `ModelRequest.system`, where the old engine gave it to the Responder's constructor. `OllamaResponder` sends the same two messages either way. The example's class words its own system prompts, so a topic reaches the stand-in as well as a model; a flag that only a real model heard would be a flag the example ignores (rule 14). The stand-in's answer is drawn from the whole prompt, so its texts in the new records differ from the old ones.

The old engine took 0 rounds or fewer, let the first speaker speak once and finalised as if all were well.

`deterministic` is a fact the caller states about the Responders, recorded with each Producer and read by replay Level 3a. It changes nothing the class does.

Each example states its own default of `rounds`, so the engine has none. The kinds `speaker-1`, `speaker-2` and the ids `speaker-2-on-turn` stand.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 114.
- [x] Two files, one concept.

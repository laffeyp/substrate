# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A conversation in which the speakers take turns, round after round, over one transcript."""

from __future__ import annotations

import re
from collections.abc import AsyncIterator, Callable, Iterable, Sequence

from jinja2 import Environment
from msgspec import Struct

from substrate import (
    Ctx,
    Initial,
    Predicate,
    Producer,
    RegistrationError,
    Topology,
    Trigger,
    any_of,
    quiescence,
    threshold_count,
)
from substrate_language_models.model_call import ModelRequest, Responder

from .events import TRANSCRIPT, Converged, Turn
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
        rounds: int = 3,
        deterministic: bool = True,
        converge_at: tuple[int, int] | None = None,
        outcome: Outcome | None = None,
        instruments: Iterable[Topology] = (),
    ) -> None:
        if len(speakers) < 2:
            raise RegistrationError("a conversation needs at least 2 speakers")
        if rounds < 1:
            raise RegistrationError("a conversation needs at least 1 round")
        producers = tuple(
            Producer(
                _turn_body(speaker, prompts, converge_at=converge_at, outcome=outcome),
                (Turn, Converged) if outcome is None else (Turn, Converged, outcome.event),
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
            termination=any_of(threshold_count(Converged.__name__, 1), quiescence()),
        )


def _turn_body(
    speaking: Speaker,
    prompts: Environment,
    *,
    converge_at: tuple[int, int] | None,
    outcome: Outcome | None,
) -> Callable[[TurnRequest], AsyncIterator[Struct]]:
    async def speaker(request: TurnRequest) -> AsyncIterator[Struct]:
        model_request = ModelRequest(prompt=_prompt(prompts, request), system=speaking.system)
        answer = await speaking.responder.respond(model_request)
        if converge_at == (request.speaker, request.round):
            yield Converged(by=request.speaker)
            return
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

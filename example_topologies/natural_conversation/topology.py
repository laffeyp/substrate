# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Two speakers on one topic, run with or without three instruments to show what they change."""

from __future__ import annotations

from collections.abc import Iterable

from jinja2 import Environment

from example_topologies.conversation import Conversation, Speaker
from example_topologies.conversation.instruments import (
    CommonGroundKeeper,
    Grader,
    RepairDetector,
    misaligned_in_even_rounds,
)
from substrate import Topology
from substrate_language_models.model_call import Responder

TOPIC = (
    "Is consciousness substrate-independent — could the same conscious experience arise in "
    "silicon, biological neurons, or a slow paper-and-pencil simulation, or is it tied to the "
    "wetware it evolved in?"
)
ROUNDS = 4


def three_instruments(
    responder: Responder, *, prompts: Environment, deterministic: bool = False
) -> tuple[Topology, ...]:
    return (
        CommonGroundKeeper(responder, prompts=prompts, deterministic=deterministic),
        RepairDetector(
            responder,
            prompts=prompts,
            status_in=misaligned_in_even_rounds,
            deterministic=deterministic,
        ),
        Grader(responder, prompts=prompts, deterministic=deterministic),
    )


class NaturalConversation(Conversation):
    def __init__(
        self,
        first: Responder,
        second: Responder,
        *,
        prompts: Environment,
        topic: str = TOPIC,
        rounds: int = ROUNDS,
        deterministic: bool = False,
        instruments: Iterable[Topology] = (),
    ) -> None:
        brief = prompts.get_template("speaker.j2")
        super().__init__(
            [
                Speaker(responder, system=brief.render(speaker=number, topic=topic))
                for number, responder in enumerate((first, second), start=1)
            ],
            prompts=prompts,
            rounds=rounds,
            deterministic=deterministic,
            instruments=instruments,
        )

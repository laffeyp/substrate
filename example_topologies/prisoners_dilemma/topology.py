# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The prisoner's dilemma, in which each of two prisoners says whether to talk or stay silent."""

from __future__ import annotations

import re
from enum import StrEnum

from jinja2 import Environment
from msgspec import Struct

from example_topologies.conversation import Conversation, Outcome, Speaker
from substrate_language_models.model_call import Responder

ROUNDS = 1
_TALK = re.compile(r"\bTALK\b", re.IGNORECASE)
_SILENT = re.compile(r"STAY\s+SILENT|\bSILENT\b", re.IGNORECASE)


class Choice(StrEnum):
    TALK = "talk"
    SILENT = "silent"


class Decision(Struct, frozen=True):
    prisoner: int
    choice: Choice


def read_decision(text: str, speaker: int) -> Decision | None:
    if _TALK.search(text):
        return Decision(prisoner=speaker, choice=Choice.TALK)
    if _SILENT.search(text):
        return Decision(prisoner=speaker, choice=Choice.SILENT)
    return None


class PrisonersDilemma(Conversation):
    def __init__(
        self,
        alpha: Responder,
        bravo: Responder,
        *,
        prompts: Environment,
        rounds: int = ROUNDS,
        deterministic: bool = False,
    ) -> None:
        super().__init__(
            [
                Speaker(alpha, system=prompts.get_template("alpha.j2").render()),
                Speaker(bravo, system=prompts.get_template("bravo.j2").render()),
            ],
            prompts=prompts,
            rounds=rounds,
            deterministic=deterministic,
            outcome=Outcome(Decision, read_decision),
        )

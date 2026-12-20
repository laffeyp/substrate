# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Two analysts who each hold a private part of the picture and end every turn with a call."""

from __future__ import annotations

import re
from enum import StrEnum

from jinja2 import Environment
from msgspec import Struct

from example_topologies.conversation import Conversation, Outcome, Speaker
from substrate_language_models.model_call import Responder

ROUNDS = 3
UNSTATED_CONFIDENCE = 50
_ASSESSMENT_LINE = re.compile(r"ASSESSMENT:\s*(offensive|routine)", re.IGNORECASE)
_CONFIDENCE_LINE = re.compile(r"CONFIDENCE:\s*(\d{1,3})\s*%", re.IGNORECASE)
_PERCENTAGE = re.compile(r"(\d{1,3})\s*%")
_OFFENSIVE = re.compile(r"offensive|pre-?position|attack|hostile", re.IGNORECASE)
_ROUTINE = re.compile(r"routine|logistic|exercise|readiness|benign", re.IGNORECASE)


class Assessment(StrEnum):
    OFFENSIVE = "offensive"
    ROUTINE = "routine"
    UNCERTAIN = "uncertain"


class JointCall(Struct, frozen=True):
    analyst: int
    assessment: Assessment
    confidence: int


def read_joint_call(text: str, speaker: int) -> JointCall | None:
    stated = _ASSESSMENT_LINE.search(text)
    percentages = _CONFIDENCE_LINE.findall(text) or _PERCENTAGE.findall(text)
    if stated is None and not percentages:
        return None
    return JointCall(
        analyst=speaker,
        assessment=_implied_assessment(text) if stated is None else Assessment(stated[1].lower()),
        confidence=min(100, int(percentages[-1])) if percentages else UNSTATED_CONFIDENCE,
    )


def _implied_assessment(text: str) -> Assessment:
    if _OFFENSIVE.search(text):
        return Assessment.OFFENSIVE
    if _ROUTINE.search(text):
        return Assessment.ROUTINE
    return Assessment.UNCERTAIN


class IntelAsymmetry(Conversation):
    def __init__(
        self,
        humint: Responder,
        sigint: Responder,
        *,
        prompts: Environment,
        rounds: int = ROUNDS,
        deterministic: bool = False,
    ) -> None:
        super().__init__(
            [
                Speaker(humint, system=prompts.get_template("humint.j2").render()),
                Speaker(sigint, system=prompts.get_template("sigint.j2").render()),
            ],
            prompts=prompts,
            rounds=rounds,
            deterministic=deterministic,
            outcome=Outcome(JointCall, read_joint_call),
        )

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A debate, in which two speakers argue the opposite sides of one claim."""

from __future__ import annotations

from jinja2 import Environment

from example_topologies.conversation import Conversation, Speaker
from substrate_language_models.model_call import Responder

TOPIC = "Open-source AI development is, on net, safer than closed development."
ROUNDS = 3


class Debate(Conversation):
    def __init__(
        self,
        pro: Responder,
        con: Responder,
        *,
        prompts: Environment,
        topic: str = TOPIC,
        rounds: int = ROUNDS,
        deterministic: bool = False,
    ) -> None:
        super().__init__(
            [
                Speaker(pro, system=prompts.get_template("pro.j2").render(topic=topic)),
                Speaker(con, system=prompts.get_template("con.j2").render(topic=topic)),
            ],
            prompts=prompts,
            rounds=rounds,
            deterministic=deterministic,
        )

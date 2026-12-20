# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the debate, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from example_topologies.command_line import model_flags, run_example
from example_topologies.conversation.responders import speaker_responders
from substrate import RegistrationError

from .ci_configuration import PROMPTS, STAND_INS
from .topology import ROUNDS, TOPIC, Debate


def main(argv: Sequence[str] | None = None) -> int:
    parser = ArgumentParser(prog="python -m example_topologies.debate", parents=[model_flags()])
    parser.add_argument("--topic", default=TOPIC, help="the claim the two sides argue")
    parser.add_argument("--rounds", type=int, default=ROUNDS, help="the turns each side takes")
    arguments = parser.parse_args(argv)
    try:
        debate = Debate(
            *speaker_responders(arguments.model, STAND_INS),
            prompts=PROMPTS,
            topic=arguments.topic,
            rounds=arguments.rounds,
            deterministic=arguments.model is None,
        )
    except RegistrationError as error:
        parser.error(str(error))
    return run_example(debate.run(arguments.root))

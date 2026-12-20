# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the natural conversation, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from example_topologies.command_line import model_flags, run_example
from example_topologies.conversation.responders import speaker_responders
from substrate import RegistrationError

from .ci_configuration import INSTRUMENT_STAND_IN, PROMPTS, STAND_INS
from .topology import ROUNDS, TOPIC, NaturalConversation, three_instruments


def main(argv: Sequence[str] | None = None) -> int:
    parser = ArgumentParser(
        prog="python -m example_topologies.natural_conversation", parents=[model_flags()]
    )
    parser.add_argument("--topic", default=TOPIC, help="what the two speakers talk about")
    parser.add_argument("--rounds", type=int, default=ROUNDS, help="the turns each speaker takes")
    parser.add_argument(
        "--bare",
        action="store_true",
        help="run without the common ground, the repair cue and the grader",
    )
    arguments = parser.parse_args(argv)
    is_stand_in = arguments.model is None
    instruments = three_instruments(INSTRUMENT_STAND_IN, prompts=PROMPTS, deterministic=is_stand_in)
    try:
        conversation = NaturalConversation(
            *speaker_responders(arguments.model, STAND_INS),
            prompts=PROMPTS,
            topic=arguments.topic,
            rounds=arguments.rounds,
            deterministic=is_stand_in,
            instruments=() if arguments.bare else instruments,
        )
    except RegistrationError as error:
        parser.error(str(error))
    return run_example(conversation.run(arguments.root))

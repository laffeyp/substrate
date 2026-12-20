# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the natural conversation, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from examples.command_line import model_flags, run_example
from examples.conversation.responders import speaker_responders
from substrate import RegistrationError

from .ci_configuration import PROMPTS, STAND_INS
from .topology import INSTRUMENTS, ROUNDS, TOPIC, NaturalConversation


def main(argv: Sequence[str] | None = None) -> int:
    parser = ArgumentParser(prog="python -m examples.natural_conversation", parents=[model_flags()])
    parser.add_argument("--topic", default=TOPIC, help="what the two speakers talk about")
    parser.add_argument("--rounds", type=int, default=ROUNDS, help="the turns each speaker takes")
    parser.add_argument(
        "--bare",
        dest="instruments",
        action="store_const",
        const=(),
        default=INSTRUMENTS,
        help="run without the common ground, the repair cue and the grader",
    )
    arguments = parser.parse_args(argv)
    try:
        conversation = NaturalConversation(
            *speaker_responders(arguments.model, STAND_INS),
            prompts=PROMPTS,
            topic=arguments.topic,
            rounds=arguments.rounds,
            deterministic=arguments.model is None,
            instruments=arguments.instruments,
        )
    except RegistrationError as error:
        parser.error(str(error))
    return run_example(conversation.run(arguments.root))

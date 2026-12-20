# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the adversarial pair, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from jinja2 import Environment

from example_topologies.command_line import model_flags, run_example
from example_topologies.prompts import prompt_environment
from example_topologies.responders import model_responder
from substrate_language_models.model_call import Responder

from .ci_configuration import FINDER, WRITER
from .topology import AdversarialPair


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    prompts = prompt_environment("example_topologies.adversarial_pair")
    writer, finder = _responders(arguments.model, prompts)
    try:
        pair = AdversarialPair(
            writer=writer,
            finder=finder,
            prompts=prompts,
            max_attempts=arguments.max_attempts,
            deterministic=arguments.model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(pair.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.adversarial_pair",
        description="A writer revises a short text after each flaw a finder names.",
        parents=[model_flags()],
    )
    parser.add_argument(
        "--max-attempts", type=int, default=3, help="how many times the writer revises"
    )
    return parser


def _responders(model: str | None, prompts: Environment) -> tuple[Responder, Responder]:
    if model is None:
        return WRITER, FINDER
    return (
        model_responder(model, system=prompts.get_template("writer_system.j2").render()),
        model_responder(model, system=prompts.get_template("finder_system.j2").render()),
    )

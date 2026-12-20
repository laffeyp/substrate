# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the ensemble, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser, Namespace
from collections.abc import Sequence

from jinja2 import Environment

from example_topologies.command_line import model_flags, run_example
from example_topologies.prompts import prompt_environment
from example_topologies.responders import model_responder
from substrate_language_models.model_call import Responder

from .ci_configuration import QUESTION, stand_in_adjudicator, stand_in_members
from .report import report
from .topology import Ensemble

MAX_TOKENS = 64
MEMBER_TEMPERATURE = 0.9


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.ensemble",
        description="Asks five members one question and lets an adjudicator pick an answer.",
        parents=[model_flags()],
    )
    parser.add_argument(
        "--adjudicator-model",
        help="the Ollama model that picks an answer; the one --model names if left out",
    )
    parser.add_argument("--question", default=QUESTION, help="what is asked; %(default)s")
    parser.add_argument(
        "--quorum",
        type=int,
        default=3,
        help="how many answers start the adjudicator; %(default)s",
    )
    parser.add_argument(
        "--linger",
        type=float,
        default=0.0,
        help="seconds the last two members wait before they answer; %(default)s",
    )
    return parser


def _model_members(model: str, prompts: Environment) -> dict[str, Responder]:
    system = prompts.get_template("member_system.j2").render()
    return {
        name: model_responder(
            model, system=system, temperature=MEMBER_TEMPERATURE, max_tokens=MAX_TOKENS
        )
        for name in stand_in_members()
    }


def _ensemble(arguments: Namespace) -> Ensemble:
    prompts = prompt_environment("example_topologies.ensemble")
    members, adjudicator = stand_in_members(), stand_in_adjudicator()
    if arguments.model is not None:
        members = _model_members(arguments.model, prompts)
    judge = arguments.adjudicator_model or arguments.model
    if judge is not None:
        system = prompts.get_template("adjudicator_system.j2").render()
        adjudicator = model_responder(judge, system=system, max_tokens=MAX_TOKENS)
    return Ensemble(
        arguments.question,
        members=members,
        adjudicator=adjudicator,
        prompts=prompts,
        quorum=arguments.quorum,
        slow_members=frozenset(list(members)[-2:]),
        linger_seconds=arguments.linger,
        deterministic=judge is None,
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    try:
        ensemble = _ensemble(arguments)
    except ValueError as error:
        parser.error(str(error))
    return run_example(ensemble.run(arguments.root), report)

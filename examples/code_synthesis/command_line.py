# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of code synthesis, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from jinja2 import Environment

from examples.command_line import model_flags, run_example
from examples.prompts import prompt_environment
from examples.responders import model_responder
from substrate.models.model_call import Responder

from .ci_configuration import TASK, stand_in_writer
from .topology import CodeSynthesis

MAX_TOKENS = 1024


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.code_synthesis",
        description=(
            "Writes code and checks each declaration while the rest is written. The writing has "
            "a record of its own, beside the first, whose name ends in _inner."
        ),
        parents=[model_flags()],
    )
    parser.add_argument("--task", default=TASK, help="what to write; %(default)s")
    return parser


def _model_writer(model: str, prompts: Environment) -> Responder:
    system = prompts.get_template("writer_system.j2").render()
    return model_responder(model, system=system, max_tokens=MAX_TOKENS)


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    model, root = arguments.model, arguments.root
    prompts = prompt_environment("examples.code_synthesis")
    synthesis = CodeSynthesis(
        arguments.task,
        writer=stand_in_writer() if model is None else _model_writer(model, prompts),
        prompts=prompts,
        inner_record=root.with_name(f"{root.name}_inner"),
        deterministic=model is None,
    )
    return run_example(synthesis.run(root))

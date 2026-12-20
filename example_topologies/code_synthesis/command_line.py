# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of code synthesis, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence
from functools import partial
from pathlib import Path

from jinja2 import Environment

from example_topologies.command_line import model_flags, run_example
from example_topologies.prompts import prompt_environment
from example_topologies.responders import model_responder
from substrate_language_models.model_call import Responder

from .ci_configuration import TASK, stand_in_writer
from .report import report
from .topology import CodeSynthesis
from .writing import model_writing

MAX_TOKENS = 1024


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.code_synthesis",
        description=(
            "Writes code and checks each declaration while the rest is written. The writing has "
            "a record of its own, beside the first, whose name ends in _inner."
        ),
        parents=[model_flags()],
    )
    parser.add_argument("--task", default=TASK, help="what to write; %(default)s")
    parser.add_argument(
        "--inner-root",
        type=Path,
        help="the folder of the inner record; the name of --root with _inner if left out",
    )
    return parser


def _model_writer(model: str, prompts: Environment) -> Responder:
    system = prompts.get_template("writer_system.j2").render()
    return model_responder(model, system=system, max_tokens=MAX_TOKENS)


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    model, root = arguments.model, arguments.root
    prompts = prompt_environment("example_topologies.code_synthesis")
    inner = arguments.inner_root or root.with_name(f"{root.name}_inner")
    writing = model_writing(
        arguments.task,
        writer=stand_in_writer() if model is None else _model_writer(model, prompts),
        prompts=prompts,
        deterministic=model is None,
    )
    synthesis = CodeSynthesis(writing, inner_record=inner)
    return run_example(synthesis.run(root), partial(report, inner_record=inner))

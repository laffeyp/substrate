# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The arguments of the research sweep, the documents it reads, and its run."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path

from example_topologies.command_line import model_flags, run_example
from example_topologies.prompts import prompt_environment
from example_topologies.responders import model_responder
from substrate_language_models.model_call import Responder

from .ci_configuration import (
    DOCUMENTS,
    QUESTION,
    STAND_IN_CRITIC,
    STAND_IN_READER,
    STAND_IN_SYNTHESIZER,
)
from .topology import Document, ResearchSweep

MAX_DOCUMENT_CHARS = 8_000


def read_document(path: Path) -> Document:
    content = path.read_text(encoding="utf-8", errors="replace")
    if len(content) > MAX_DOCUMENT_CHARS:
        note = f"[{path.name} truncated at {MAX_DOCUMENT_CHARS} chars]"
        content = f"{content[:MAX_DOCUMENT_CHARS]}\n\n{note}"
    return Document(source=path.name, content=content)


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.research_sweep",
        description="Reads every document, names what is missing, and answers a question.",
        parents=[model_flags()],
    )
    parser.add_argument(
        "documents", nargs="*", type=Path, help="the files to read; three short texts if left out"
    )
    parser.add_argument("--question", default=QUESTION, help="what to answer; %(default)s")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    reader: Responder = STAND_IN_READER
    critic: Responder = STAND_IN_CRITIC
    synthesizer: Responder = STAND_IN_SYNTHESIZER
    if arguments.model is not None:
        reader = critic = synthesizer = model_responder(arguments.model)
    sweep = ResearchSweep(
        arguments.question,
        [read_document(path.expanduser()) for path in arguments.documents] or DOCUMENTS,
        reader=reader,
        critic=critic,
        synthesizer=synthesizer,
        prompts=prompt_environment("example_topologies.research_sweep"),
        deterministic=arguments.model is None,
    )
    return run_example(sweep.run(arguments.root))

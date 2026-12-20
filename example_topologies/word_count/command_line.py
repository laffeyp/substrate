# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The files and flags of the word count, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path

from example_topologies.command_line import run_example, run_flags

from .ci_configuration import DOCUMENTS
from .topology import Document, WordCount


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.word_count",
        description="Counts the words of many text files at once and records the totals.",
        parents=[run_flags()],
    )
    parser.add_argument(
        "files",
        nargs="*",
        type=Path,
        metavar="FILE",
        help="a text file to count; three short texts if none is named",
    )
    parser.add_argument(
        "--partitions",
        type=int,
        default=4,
        help="into how many parts the words are divided to be added up; %(default)s",
    )
    return parser


def _read_document(path: Path) -> Document:
    return Document(name=str(path), text=path.read_text(encoding="utf-8"))


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    try:
        documents = tuple(map(_read_document, arguments.files)) or DOCUMENTS
        count = WordCount(documents, arguments.partitions)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return run_example(count.run(arguments.root))

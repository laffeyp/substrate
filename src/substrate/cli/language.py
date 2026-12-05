# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate language`."""

from __future__ import annotations

from pathlib import Path

import click

from substrate.session.language_lines import language_lines
from substrate.session.language_lines import line_json
from . import main
from ._common import (
    _err,
)


@main.command()
@click.argument("root", type=click.Path(exists=True, file_okay=False))
@click.option(
    "--out",
    type=click.Path(dir_okay=False, writable=True),
    default=None,
    help="write the lines to this file instead of standard output",
)
def language(root: str, out: str | None) -> None:
    """Measure the language of a session record: one JSON line per user message, model reply,
    turn relation and composed prompt (docs/language/). Read-only: the record is not changed."""
    lines = (line_json(line) for line in language_lines(Path(root)))
    if out is None:
        for text in lines:
            click.echo(text)
        return
    count = 0
    with Path(out).open("w", encoding="utf-8") as f:
        for text in lines:
            f.write(text + "\n")
            count += 1
    _err.print(f"{count} lines -> {out}")

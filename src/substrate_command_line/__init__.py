# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The `substrate` command: it runs a topology from a module and reads the record a run leaves."""

from __future__ import annotations

import click

from substrate import __version__
from substrate.exceptions import CRCMismatchError, RecordGapError
from . import (
    conformance,
    inspect,
    install,
    narrate,
    replay,
    resume,
    run,
    stats,
    tail,
    validate,
)
from .interpreter import own_interpreter_env, release_python_home


class RecordReadingGroup(click.Group):
    def invoke(self, context: click.Context) -> object:
        try:
            return super().invoke(context)
        except (CRCMismatchError, RecordGapError) as error:
            raise click.ClickException(str(error)) from error


@click.group(
    cls=RecordReadingGroup,
    commands=(
        conformance.conformance,
        inspect.inspect,
        install.install_command,
        narrate.narrate,
        replay.replay,
        resume.resume,
        run.run,
        stats.stats,
        tail.tail,
        validate.validate,
    ),
    invoke_without_command=True,
    help="Run a topology from a module into a run record, and read a record: what happened, what "
    "caused it, and whether it replays.",
)
@click.pass_context
@click.version_option(version=__version__, message="substrate %(version)s")
def main(context: click.Context) -> None:
    if context.invoked_subcommand is None:
        click.echo(context.get_help())


__all__ = ["main", "own_interpreter_env", "release_python_home"]

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The `substrate` command: the kernel's verbs over a run record."""

# NOTE: what is the cli used for? I think this may be stalled out. Thats why substrate needs be
# become a much better more legible version of itself.
from __future__ import annotations

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version

import click

from ..exceptions import CRCMismatchError, RecordGapError
from .interpreter import own_interpreter_env, release_python_home


def _resolve_version() -> str:
    try:
        return _dist_version("substrate-kernel")
    except PackageNotFoundError:  # pragma: no cover — bare source tree, no installed metadata
        return "0.0.0"


class RecordReadingGroup(click.Group):
    def invoke(self, context: click.Context) -> object:
        try:
            return super().invoke(context)
        except (CRCMismatchError, RecordGapError) as exc:
            raise click.ClickException(str(exc)) from exc


@click.group(
    cls=RecordReadingGroup,
    invoke_without_command=True,
    help="Substrate — a concurrent streaming dataflow runtime. Read the run record; never the "
    "runtime's mind. Every command cites sequence numbers.",
)
@click.pass_context
@click.version_option(version=_resolve_version(), message="substrate %(version)s")
def main(ctx: click.Context) -> None:
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


from . import (  # noqa: E402, F401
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

__all__ = ["main", "own_interpreter_env", "release_python_home"]

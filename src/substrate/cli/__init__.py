# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The `substrate` CLI (design §5; F-CLI-1..6, F-API-6).

The CLI is the standing existence proof that the public API is sufficient to build a
reader/runner on public surfaces alone (principle 8). It therefore imports ONLY
`substrate.api` (F-API-6) — never a private module. (Enforced by import-linter in CI; the
single allowed non-api imports are stdlib + click + rich, none of which are substrate
internals.) Output is structured: typed fields, sequence numbers everywhere identification
happens, the nine-piece vocabulary, no anthropomorphic synonyms, no emoji. stdout carries
data (the record root, JSONL); stderr carries narration. Exit codes are a contract (§5.1).

(Spec note: product DRAFT 8 / technical DRAFT 6 count NINE pieces and retire the
single-facade import rule; the `substrate.api`-only import above describes the code as it
stands now and changes at a later refactor stage, not here.)
"""

from __future__ import annotations

from typing import cast

import click

from ._common import _resolve_version


@click.group(invoke_without_command=True)
@click.pass_context
@click.version_option(version=_resolve_version(), message="substrate %(version)s")
def main(ctx: click.Context) -> None:
    """Substrate — a concurrent streaming dataflow runtime. Read the run record; never the
    runtime's mind. Every command cites sequence numbers.

    Bare `substrate` (no subcommand) dispatches to `chat` with defaults from
    `~/.substrate/config.toml [defaults]` — piece D sprint 218."""
    if ctx.invoked_subcommand is None:
        ctx.invoke(cast(click.Group, ctx.command).commands["chat"])


# Each command module attaches its commands to `main` at import, so every one is imported here
# once `main` exists. The bare-`substrate` default looks `chat` up in the group at call time, so
# `main` holds no reference to a command module.
from . import (  # noqa: E402, F401
    builder,
    bundle,
    chat,
    conformance,
    daemon,
    demo,
    handoff,
    inspect,
    install,
    language,
    narrate,
    replay,
    resume,
    run,
    score,
    session,
    stats,
    tail,
    topology,
    validate,
)
# spec-audit: 2026-09-01

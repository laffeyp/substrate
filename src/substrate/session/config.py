# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The session topology's configuration as one frozen object.

`SessionConfig` is the Parameter Object for `session_topology`: one frozen Struct carrying the
32 keyword arguments the builder took one at a time, each with the exact type and default the
parameter has today. Stage 7 wave A introduces it (expand phase); `session_topology` reads its
fields and still accepts the 32 keyword arguments, so no caller breaks yet. Later cards migrate
`start_build`, `runs/review.py`, `ci_session_topology`, `bundled.py` and the boundary to pass a
`SessionConfig` whole, and the keyword-argument path is removed then.

`frozen=True` gives immutability and value equality. The config is never encoded onto a record —
it is a build-time argument — so its field annotations resolve lazily and never do: the type-only
imports below stay under `TYPE_CHECKING`, which also keeps `config.py` from importing the session
package it is imported by. The `dict`/`list` fields (`tools`, `script`, `parent_context`,
`baseline`, `continued_session`) keep their current types; making the whole object hashable for
preregistration is a later card, not this one.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from msgspec import Struct

if TYPE_CHECKING:
    from pathlib import Path

    from ..models import Responder
    from ..kernel.policies import TerminationPolicy
    from .runs.hold import RunTable
    from .run import RunSpec
    from ..topologies.tool_loop.background import TaskTable
    from ..topologies.tool_loop.tools import Tool
    from . import UserMessage
    from .mcp_channel import McpChannels


class SessionConfig(Struct, frozen=True):
    """The 32 arguments `session_topology` takes, as one value.

    Field names, types and defaults are exactly `session_topology`'s keyword-only parameters
    (`session/__init__.py`, the `driver` … `continued_session` block). The seven required
    parameters (no default) come first, as a Struct requires; the rest keep their order and
    defaults from the signature.
    """

    driver: Responder
    driver_name: str
    driver_context_tokens: int
    seed: str
    tools: dict[str, Tool]
    session_id: str
    workspace_path: str
    per_turn: str = ""
    max_turns: int = 200
    # Sprint 549 (research r3, 2026-11-29): 200, matching max_turns. The prototype-era 24 —
    # imported from opencode's max-steps.ts — cut off a third of the installed session's real
    # work turns; the cap stays as a distant backstop against a runaway loop, not a stoppage.
    turn_max_steps: int = 200
    workspace_shape: str = "flat"
    bundle: str | None = None
    parent_session_id: str | None = None
    parent_seq_at_call: int | None = None
    script: list[tuple[str, list[Any]]] | None = None
    driver_headroom_frac: float = 0.6
    first_turn_user_message: UserMessage | None = None
    role: str | None = None
    role_repo_root: Path | None = None
    parent_context: dict[str, Any] | None = None
    baseline: dict[str, Any] | None = None
    cache_layout: bool = False
    memory: bool = False
    model_class: str = ""
    mcp: bool = False
    driver_context_source: str = ""
    length: str | None = None
    tone: str | None = None
    handoff: str | None = None
    language: bool = False
    run: RunSpec | None = None
    continued_session: dict[str, Any] | None = None
    # The session service's MCP channels (card 445): the model step opens its channel here and the
    # tool producer delivers MCP results to it. The daemon sets it from `registry.channels`; a
    # session built without MCP (`mcp=False`) never reaches it.
    channels: McpChannels | None = None
    # The session service's bash-task table (card 446): the model step drains this session's ended
    # tasks from it. The caller builds the session's `full_suite(tasks=...)` with the same table, so
    # the tools that start a task and the step that reports it hold one table. None: the session
    # has no bash tasks to report.
    tasks: TaskTable | None = None
    # The session service's held-run table (card 447): the model step drains this session's ended
    # runs from it. The caller builds the session's `make_run_tool(runs=)` with the same table, so
    # the tool that starts a run and the step that reports it hold one table. None: the session
    # has no held runs to report.
    runs: RunTable | None = None
    # The run's termination, chosen once where the session is built (sprint 453: a termination is
    # set once, never overwritten). None: the session's own — `any_of(pause_await_input(Returned ->
    # UserMessage), finalise_on(SessionEnded))` for the daemon, or the report-and-end pair for a run
    # session. The CI path sets `threshold_count(SessionEnded.__name__, 1)` so one `.run()` finalises.
    termination: TerminationPolicy | None = None

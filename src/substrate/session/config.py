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

    from ..agents.model_call import Responder
    from ..kernel.termination import TerminationPolicy
    from .runs.hold import RunTable
    from .run import RunSpec
    from substrate.agents.tools.background_tasks import TaskTable
    from substrate.agents.tools.tool import Tool
    from . import UserMessage
    from .mcp_channel import McpChannels


class SessionConfig(Struct, frozen=True):
    driver: Responder
    driver_name: str
    driver_context_tokens: int
    seed: str
    tools: dict[str, Tool]
    session_id: str
    workspace_path: str
    per_turn: str = ""
    max_turns: int = 200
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
    channels: McpChannels | None = None
    tasks: TaskTable | None = None
    runs: RunTable | None = None
    termination: TerminationPolicy | None = None

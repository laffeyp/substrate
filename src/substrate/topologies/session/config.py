# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The frozen carrier of a session's construction parameters (refactor stage 7).

`SessionConfig` holds one field per `session_topology` keyword parameter — same name, same
type, same default. `session_topology` builds one `cfg = SessionConfig(...)` at the top and its
body and nested closures read `cfg.<field>` instead of the bare parameters; the public signature
is unchanged, so every caller is untouched. The struct is `kw_only=True` because the parameters
interleave required and defaulted fields and `session_topology` takes them keyword-only (`*,`).

The config is never encoded to a record — it is an in-memory carrier read by attribute — so the
session's lifecycle events stay byte-identical.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

from msgspec import Struct

from ...adapters import MeteredResponder
from ..tool_loop.tools import Tool

if TYPE_CHECKING:
    from . import UserMessage
    from ..runs.run import RunSpec


class SessionConfig(Struct, frozen=True, kw_only=True):
    """Every `session_topology` construction parameter, one field each (refactor stage 7)."""

    driver: MeteredResponder
    driver_name: str
    driver_context_tokens: int
    seed: str
    tools: dict[str, Tool]
    per_turn: str = ""
    max_turns: int = 200
    turn_max_steps: int = 24
    session_id: str
    workspace_path: str
    workspace_shape: str = "flat"
    bundle: str | None = None
    parent_session_id: str | None = None
    parent_seq_at_call: int | None = None
    script: list[tuple[str, list[Any]]] | None = None
    driver_headroom_frac: float = 0.6
    first_turn_user_message: "UserMessage | None" = None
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
    run: "RunSpec | None" = None
    continued_session: dict[str, Any] | None = None

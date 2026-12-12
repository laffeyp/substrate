# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""tool_loop's tool suite — the real tools a tool-using agent has available (Wave 14b).

Designed by reading the SOURCE of three reference agents (not blog summaries) — opencode's
`packages/core/src/tool/`, Cline's `sdk/packages/core/src/extensions/tools/definitions.ts` +
`apps/cli/src/runtime/tool-policies.ts`, and aider's `coders/editblock_coder.py` (findings in
docs/tool-loop/tool-loop-tool-suite.md). The tool SHAPE is adopted from all three: a tool is a typed `name` +
schema + an `execute` that returns a STRUCTURED result OR a typed failure the model reads (errors
are observations, never a crash — the loop catches a tool exception OR a non-encodable return
alike); output is CAPPED to protect the context; surgical `edit_file` (search/replace) is the
primary code tool, `write_file` for new files.

WHERE WE DIVERGE — PERMISSIONS. The three references gate mutation behind human approval by default
(Cline auto-runs only a SAFE read/search/fetch set; opencode decorates each tool with a permission
check; aider suggests shell for the human to run). THIS SUITE DOES NOT. By default it runs with NO
permission gate — full autonomy, equivalent to a coding agent in auto-accept mode, or more
permissive. That is deliberate: the substrate's end state is the LLM running these topologies ITSELF
(the self-reflecting / self-running direction in the backlog), so the default is autonomy, not a
human in the loop. Approval-gating is an OPT-IN capability — gate any tool behind `pause_await_input`
(R-2) when an operator wants one — never the default.

The one partition that IS load-bearing is DETERMINISM, not approval: pure tools keep the committed CI
record byte-reproducible; real-I/O tools are `deterministic=False`.

  - PURE       : add, mul                                  (deterministic — the CI demo)
  - READ-ONLY  : read_file, list_dir, grep, web_fetch      (deterministic=False — real I/O)
  - WRITE/EXEC : edit_file, write_file, bash               (deterministic=False — mutates the host, ungated)

A real agent topology passes `FULL_SUITE`; the committed CI demo uses `CALCULATOR` (pure) so the
record stays replayable. NEXT (docs/tool-loop/tool-loop-tool-suite.md): per-tool msgspec input schemas; an
OPT-IN `pause_await_input` gate for operators who want one; a substrate-native `delegate` tool.

SAFETY: `edit_file`/`write_file`/`bash` mutate the host — by design, ungated by default. An operator
runs FULL_SUITE knowing it is autonomous; sandbox the run if that autonomy is unwanted.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from msgspec import Struct

from substrate.agents.tools.background_tasks import TaskTable
from substrate.agents.tools.record_tools import TOOL_NAME_INSPECT_RECORD
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.agents.tools.tool import (
    TOOL_NAME_BASH,
    TOOL_NAME_BASH_OUTPUT,
    TOOL_NAME_BASH_STOP,
    TOOL_NAME_BASH_TASKS,
    TOOL_NAME_EDIT_FILE,
    TOOL_NAME_FETCH_URL_IMAGE,
    TOOL_NAME_GLOB,
    TOOL_NAME_GREP,
    TOOL_NAME_LIST_DIR,
    TOOL_NAME_READ_FILE,
    TOOL_NAME_READ_IMAGE,
    TOOL_NAME_WEB_FETCH,
    TOOL_NAME_WRITE_FILE,
    Tool,
    ToolContext,
)

# Sprint 072 (2026-09-02): tool-name Final[str] constants. Every tool
# registration and every predicate that compares against a tool name
# imports from here. `TOOL_NAMES` frozenset covers the full set.
TOOL_NAME_ADD: Final[str] = "add"
TOOL_NAME_MUL: Final[str] = "mul"
TOOL_NAME_DELEGATE: Final[str] = "delegate"
# Kernel K330-K332: the tool that controls a session's runs, and the tools that start them.
TOOL_NAME_RUN: Final[str] = "run"
TOOL_NAME_REVIEW: Final[str] = "review"
TOOL_NAME_BUILD: Final[str] = "build"
# Substrate tools (implementations at substrate_tools.py).
TOOL_NAME_LIST_RECORDS: Final[str] = "list_records"
TOOL_NAME_LIST_SESSIONS: Final[str] = "list_sessions"
TOOL_NAME_LIST_TOPOLOGIES: Final[str] = "list_topologies"
TOOL_NAME_LIST_APPLICATIONS: Final[str] = "list_applications"
TOOL_NAME_RUN_TOPOLOGY: Final[str] = "run_topology"
TOOL_NAME_RUN_TOPOLOGY_POLL: Final[str] = "run_topology_poll"

TOOL_NAMES: Final[frozenset[str]] = frozenset(
    {
        TOOL_NAME_ADD,
        TOOL_NAME_MUL,
        TOOL_NAME_READ_FILE,
        TOOL_NAME_READ_IMAGE,
        TOOL_NAME_LIST_DIR,
        TOOL_NAME_GLOB,
        TOOL_NAME_GREP,
        TOOL_NAME_WEB_FETCH,
        TOOL_NAME_EDIT_FILE,
        TOOL_NAME_WRITE_FILE,
        TOOL_NAME_BASH,
        TOOL_NAME_BASH_OUTPUT,
        TOOL_NAME_BASH_STOP,
        TOOL_NAME_BASH_TASKS,
        TOOL_NAME_DELEGATE,
        TOOL_NAME_INSPECT_RECORD,
        TOOL_NAME_LIST_RECORDS,
        TOOL_NAME_LIST_SESSIONS,
        TOOL_NAME_LIST_TOPOLOGIES,
        TOOL_NAME_LIST_APPLICATIONS,
        TOOL_NAME_RUN_TOPOLOGY,
        TOOL_NAME_RUN_TOPOLOGY_POLL,
        TOOL_NAME_FETCH_URL_IMAGE,
    }
)


# variables the server sets at launch that a session's shell must not
# inherit. `SUBSTRATE_PYTHONHOME` in particular leaks to `uv run python` as
# `PYTHONHOME` and makes it import the encodings module from the wrong home.
_SUBSTRATE_LAUNCH_VARS: Final[frozenset[str]] = frozenset(
    {
        "SUBSTRATE_PYTHONHOME",
        "SUBSTRATE_HOME",
        "SUBSTRATE_TRACE_DIR",
        "SUBSTRATE_BOOT_ID",
        "SUBSTRATE_PARENT_PID",
    }
)


class Add(Struct, frozen=True):
    """add's arguments, in the order of the recorded positional list. The `float` type states the
    schema's `number`; the body keeps `int()`, which owns the coercion."""

    a: float
    b: float


class Mul(Struct, frozen=True):
    """mul's arguments, in the order of the recorded positional list (see `Add`)."""

    a: float
    b: float


# ── PURE (deterministic — the CI demo) ────────────────────────────────────────
def _add(a: Add, ctx: ToolContext | None = None) -> int:
    return int(a.a) + int(a.b)


def _mul(a: Mul, ctx: ToolContext | None = None) -> int:
    return int(a.a) * int(a.b)


CALCULATOR: dict[str, Tool] = {
    "add": Tool(TOOL_NAME_ADD, "add(a, b) -> a+b", True, _add, args_type=Add),
    "mul": Tool(TOOL_NAME_MUL, "mul(a, b) -> a*b", True, _mul, args_type=Mul),
}


def full_suite(
    root: Path | str = ".", *, owner: str | None = None, tasks: TaskTable | None = None
) -> dict[str, Tool]:
    """The full tool suite rooted at a WORKSPACE directory (default: the process cwd, the old behavior).
    Relative paths and `bash` resolve against `root`; absolute paths still go where named. Pass the
    per-conversation workspace here so the agent operates inside it, the way Claude Code works in a repo.

    `owner` names who the bash tool's background tasks belong to (): the daemon passes
    the session id, so the session's tools see only its tasks and ending the session stops them.
    Default: the workspace path.

    `tasks` is the table those tasks live in: the session service passes its own, so the
    tools that start a task and the session end that stops it hold the same one. Default: a fresh
    table, for a suite no session service owns."""
    workspace = Path(root)
    return {
        **CALCULATOR,
        **file_and_shell_suite(
            workspace,
            owner=owner if owner is not None else str(workspace.resolve()),
            tasks=tasks if tasks is not None else TaskTable(),
            environment_exclusions=_SUBSTRATE_LAUNCH_VARS,
        ),
    }


# the default rooted at the process cwd — preserves the pre-workspace behavior for existing call sites.
FULL_SUITE: dict[str, Tool] = full_suite(".")

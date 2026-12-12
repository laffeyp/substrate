# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Build: one task worked in its own worktree (research r9 § 2, § 8.1).

The input is a sprint card through the `build` tool. Only the task is required; the card's other
fields (the files it touches, the files to read first, notes, or a whole card) are optional, and
the tool's description tells the calling model what good input looks like. Like a stone channel
that directs water: a full card fills every channel, a bare task runs through the main one, and the
build works either way. The tool fills in the repository, the model and the branch.

The worker is a run session (K329) on a new branch `build/<run_id>`, in a worktree of the
repository's HEAD. The worktree is its only context: it gets the role prompt and guidance a session
of its model class gets, and no memory index or parent context. Its first message is the card. It
works to the end of its turn, and its report and branch come back to the caller (K330). The build
never merges.
"""

from __future__ import annotations

import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.agents.tools.background_tasks import TaskTable
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.agents.tools.tool import Tool, ToolContext
from substrate.home import substrate_home
from substrate.tools import SUBSTRATE_LAUNCH_VARS, TOOL_NAME_BUILD
from .. import session_topology
from ..config import SessionConfig
from ..model_class import class_variant
from ..run import RunSpec
from ..vocabulary import RunRole, RunSession
from ..workspace import make_worktree
from .hold import RunTable

BUILD_ROLE = "default"
BUILD_TOOL_NAME = TOOL_NAME_BUILD


@dataclass(frozen=True)
class Card:
    """A build's card: the task, and whatever else the caller gave."""

    task: str
    files: list[str] = field(default_factory=list)
    read_first: list[str] = field(default_factory=list)
    notes: str = ""
    text: str = ""  # a whole card in the SDD kit's markdown form, as given


def build_branch(run_id: str) -> str:
    return f"build/{run_id}"


def first_message(card: Card, branch: str) -> str:
    """The card the worker reads, laid out from whatever the caller gave."""
    lines = [
        f"Work this card in the current directory, a git worktree on the branch `{branch}`. "
        "Commit your work on this branch; the branch is what you hand back.",
        "",
        f"Task: {card.task}",
    ]
    if card.files:
        lines.append("Files: " + ", ".join(card.files))
    if card.read_first:
        lines.append("Read first: " + ", ".join(card.read_first))
    if card.notes.strip():
        lines += ["", card.notes.strip()]
    if card.text.strip():
        lines += ["", card.text.strip()]
    return "\n".join(lines)


def start_build(
    table: RunTable,
    *,
    owner: str,
    run_id: str,
    repo: Path,
    card: Card,
    driver_for: Callable[[Path], Any],
    driver_name: str,
    driver_context_tokens: int,
    model_class: str,
    bundle: str | None,
    worktrees: Path,
    records: Path,
    script: list[tuple[str, list[Any]]] | None = None,
    ctx: ToolContext | None = None,
    tasks: TaskTable | None = None,
) -> tuple[str, str]:
    """Start the build and return (its run id, its branch) at once. `driver_for(worktree)` gives the
    worker's model, run in its worktree. `script` is a deterministic worker's tool calls, for tests.
    `tasks` is the bash-task table of the session service that runs the build: the
    worker's bash tools and its model step share it, and the service stops what is left in it when
    it quits. A build run on its own gets a fresh table."""
    tasks = tasks if tasks is not None else TaskTable(substrate_home() / "bash")
    branch = build_branch(run_id)
    wt = make_worktree(Path(repo), branch, worktrees / run_id)
    base = subprocess.run(
        ["git", "-C", str(wt), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    session_id = f"s_{run_id}"
    cfg = SessionConfig(
        driver=driver_for(wt),
        driver_name=driver_name,
        driver_context_tokens=driver_context_tokens,
        seed="",
        tools=file_and_shell_suite(
            wt, owner=session_id, tasks=tasks, environment_exclusions=SUBSTRATE_LAUNCH_VARS
        ),
        session_id=session_id,
        workspace_path=str(wt),
        bundle=bundle,
        role=class_variant(BUILD_ROLE, model_class),
        role_repo_root=wt,
        model_class=model_class,
        script=script,
        run=RunSpec(worktree=wt, base=base, first_message=first_message(card, branch)),
        tasks=tasks,
    )
    factory = session_topology(config=cfg)
    root = records / run_id
    session = RunSession(session_id=session_id, role=RunRole.WORKER, record_root=str(root))
    table.start(owner, run_id, BUILD_TOOL_NAME, [session], factory, root, ctx)
    return run_id, branch


def card_from_form(form: dict[str, Any], root: Path) -> Card:
    """The card a `build` call carries. A bare string is the task. `card_file` names a whole card in
    the workspace; its text is added as given."""
    task = str(form.get("task") or "").strip()
    if not task:
        raise ValueError("build: say what to build (task)")
    text = str(form.get("card") or "")
    card_file = str(form.get("card_file") or "").strip()
    if card_file:
        path = (root / card_file).resolve()
        if not path.is_relative_to(root.resolve()):
            raise ValueError(f"build: the card file {card_file!r} is outside the workspace")
        text = path.read_text(encoding="utf-8")
    return Card(
        task=task,
        files=[str(f) for f in form.get("files") or []],
        read_first=[str(f) for f in form.get("read_first") or []],
        notes=str(form.get("notes") or ""),
        text=text,
    )


_BUILD_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "task": {
            "type": "string",
            "description": "the one thing to build, in a sentence or two",
        },
        "files": {
            "type": "array",
            "items": {"type": "string"},
            "description": "the files it creates or changes",
        },
        "read_first": {
            "type": "array",
            "items": {"type": "string"},
            "description": "the files the builder should read before it starts",
        },
        "notes": {
            "type": "string",
            "description": "anything else the builder needs: constraints, how you will judge it",
        },
        "card": {
            "type": "string",
            "description": "instead of the fields above, a whole sprint card in markdown",
        },
        "card_file": {
            "type": "string",
            "description": "a sprint card file in the workspace, instead of `card`",
        },
    },
    "required": ["task"],
    "x-args-passthrough": True,
}


def started_next(run_ids: list[str], who: str) -> str:
    """What a caller does after starting runs: wait for their ends, watch them, or stop them."""
    if len(run_ids) == 1:
        rid = run_ids[0]
        return (
            f"the {who}'s report comes to you once, when it finishes; carry on meanwhile. "
            f"run(run_id={rid!r}, action='events') shows its progress; "
            f"run(run_id={rid!r}, action='stop') stops it."
        )
    return (
        f"each {who}'s report comes to you once, when it finishes; carry on meanwhile. "
        f"run(run_id=<one of {', '.join(run_ids)}>, action='events') shows its progress; "
        "action='stop' stops it."
    )


class BuildArgs(Struct, frozen=True):
    """build's arguments: the properties of its schema. `ToolCall.args` stays `[dict]` (the schema
    carries `x-args-passthrough`); `decode_arguments` converts that dict, or field-order-zips a bare
    `[s]` into `task`. Every field is `Any`: `card_from_form` owns the coercion and the error text
    the model reads; the Struct is only the named decode target."""

    task: Any = None
    files: Any = None
    read_first: Any = None
    notes: Any = None
    card: Any = None
    card_file: Any = None


def make_build_tool(
    start: Callable[[Card, ToolContext | None], tuple[str, str]], root: Path
) -> Tool:
    """The `build` tool. `start(card, ctx)` starts the build for the calling session (the daemon binds
    the session, its model and its repository) and returns its run id and branch."""

    def _run(args: BuildArgs, ctx: ToolContext | None = None) -> dict[str, Any]:
        form = {
            "task": args.task,
            "files": args.files,
            "read_first": args.read_first,
            "notes": args.notes,
            "card": args.card,
            "card_file": args.card_file,
        }
        run_id, branch = start(card_from_form(form, root), ctx)
        return {"run_id": run_id, "branch": branch, "next": started_next([run_id], "builder")}

    return Tool(
        name=BUILD_TOOL_NAME,
        describe=(
            "build(task, files?, read_first?, notes?, card?, card_file?): hand one task to a "
            "builder that works in its own copy of the repository, on a new branch. Give the task "
            "in a sentence or two; name the files it touches and the files to read first when you "
            "know them, and keep it to what one builder can do in one go (one or two files for a "
            "small model). It returns at once; the builder's report and branch come back to you "
            "when it finishes, and the branch is not merged."
        ),
        deterministic=False,
        run=_run,
        schema=_BUILD_SCHEMA,
        args_type=BuildArgs,
    )


__all__ = [
    "BUILD_ROLE",
    "BUILD_TOOL_NAME",
    "BuildArgs",
    "Card",
    "build_branch",
    "card_from_form",
    "first_message",
    "make_build_tool",
    "started_next",
    "start_build",
]

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Verbatim copies of the `skill`, `run`, `build` and `review` tool factories as they stood before
sprint 435 (each body reads the recorded positional list), kept only as the old side of the byte
comparison in `tests/test_tool_args_skill_and_runs_435.py`. Only the imports are made absolute, the
`RunTable` is passed in (card 447, as the migrated factory takes it), and the unmigrated
Tool carries no `args_type`."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from substrate.topologies.session.runs import hold
from substrate.topologies.session.runs.build import (
    _BUILD_SCHEMA,
    BUILD_TOOL_NAME,
    Card,
    card_from_form,
    started_next,
)
from substrate.topologies.session.runs.hold import _RUN_TOOL_SCHEMA, RUN_ACTIONS, RUN_TOOL_NAME
from substrate.topologies.session.runs.review import (
    _REVIEW_SCHEMA,
    DEFAULT_STYLE,
    REVIEW_TOOL_NAME,
)
from substrate.topologies.session.skills import TOOL_NAME_SKILL, list_skills, resolve_skill
from substrate.topologies.tool_loop.tools import Tool


def make_skill_tool(repo_root: Path | None, model_class: str = "") -> Tool:
    listing = "; ".join(f"{name}: {desc[:300]}" for name, desc in list_skills(repo_root))

    def _run(args: list[Any]) -> str:
        if not args:
            raise ValueError("skill(name): name is required")
        found = resolve_skill(str(args[0]), repo_root, model_class)
        if found is None:
            raise ValueError(f"no skill named {args[0]!r}; available: {listing or 'none'}")
        return found[0]

    return Tool(
        TOOL_NAME_SKILL,
        f"skill(name) -> the full guide for a named task; load one only when the user asks for "
        f"it. Available: {listing or 'none'}",
        True,
        _run,
        schema={"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]},
    )


def make_run_tool(owner: str, runs: hold.RunTable) -> Tool:
    def _run(args: list[Any]) -> dict[str, Any]:
        a = dict(args[0]) if args and isinstance(args[0], dict) else {}
        run_id, action = str(a.get("run_id", "")), str(a.get("action", ""))
        if action not in RUN_ACTIONS:
            raise ValueError(f"run: action must be one of {list(RUN_ACTIONS)}; got {action!r}")
        table = runs
        try:
            if action == "events":
                limit = int(a.get("limit", 50))
                rows = table.events(owner, run_id, int(a.get("from_seq", 0)), limit)
                out: dict[str, Any] = {"events": rows}
                if len(rows) == limit:
                    out["next"] = (
                        f"more follow: run(run_id={run_id!r}, action='events', "
                        f"from_seq={int(rows[-1]['seq']) + 1})"
                    )
                return out
            if action == "replay":
                return table.replay(owner, run_id)
            table.stop(owner, run_id)
        except KeyError as exc:
            ids = [r["run_id"] for r in table.listing(owner)]
            held = f"this session's runs: {', '.join(ids)}" if ids else "this session has no runs"
            raise ValueError(f"run: no run {run_id!r}; {held}") from exc
        return {"run_id": run_id, "action": action, "ok": True}

    return Tool(
        name=RUN_TOOL_NAME,
        describe="run (pre-seam)",
        deterministic=False,
        run=_run,
        schema=_RUN_TOOL_SCHEMA,
    )


def make_build_tool(start: Callable[[Card], tuple[str, str]], root: Path) -> Tool:
    def _run(args: list[Any]) -> dict[str, Any]:
        form = (
            dict(args[0])
            if args and isinstance(args[0], dict)
            else {"task": str(args[0]) if args else ""}
        )
        run_id, branch = start(card_from_form(form, root))
        return {"run_id": run_id, "branch": branch, "next": started_next([run_id], "builder")}

    return Tool(
        name=BUILD_TOOL_NAME,
        describe="build (pre-seam)",
        deterministic=False,
        run=_run,
        schema=_BUILD_SCHEMA,
    )


def make_review_tool(start: Callable[[str, list[str], str], list[str]]) -> Tool:
    def _run(args: list[Any]) -> dict[str, Any]:
        a = (
            dict(args[0])
            if args and isinstance(args[0], dict)
            else {"target": str(args[0])}
            if args
            else {}
        )
        target = str(a.get("target", "")).strip()
        if not target:
            raise ValueError("review: say what to review (target): a branch, a range or files")
        styles = [str(s) for s in (a.get("styles") or [DEFAULT_STYLE])]
        runs = start(target, styles, str(a.get("focus", "")))
        return {"runs": runs, "styles": styles, "next": started_next(runs, "reviewer")}

    return Tool(
        name=REVIEW_TOOL_NAME,
        describe="review (pre-seam)",
        deterministic=False,
        run=_run,
        schema=_REVIEW_SCHEMA,
    )

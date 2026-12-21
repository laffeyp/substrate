# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A read, edit and bash agent loop that solves a SWE-bench instance inside its live container."""

from __future__ import annotations

import asyncio
import re
from typing import Any, Protocol

from research.swebench.container import ContainerWorkspace
from research.swebench.solver.firewall import firewall_check
from research.swebench.workspace import graded_test_files
from substrate_language_models.model_call import ModelRequest, Responder

_ACTION = re.compile(r"ACTION:\s*(\w+)", re.IGNORECASE)
_PATH = re.compile(r"PATH:\s*(\S+)", re.IGNORECASE)
_CMD = re.compile(r"CMD:\s*(.+)")
_EDIT = re.compile(r"<<<<<<< SEARCH\n(.*?)\n=======\n(.*?)\n>>>>>>> REPLACE", re.DOTALL)

_MAX_VIEW = 16000
_SHOWN_ACTIONS = 8
_SHOWN_OUTPUT = 600
_READS_BEFORE_AN_EDIT = 2

DONE = "done"


class Workspace(Protocol):
    def exec(self, command: str) -> tuple[int, str]: ...

    def read_file(self, relpath: str) -> str: ...

    def write_file(self, relpath: str, content: str) -> None: ...


def action_of(reply: str) -> str:
    named = _ACTION.search(reply)
    return named.group(1).lower() if named else ""


class ContainerAgent:
    def __init__(self, workspace: Workspace, issue: str, skeleton: str) -> None:
        self._workspace = workspace
        self._issue = issue
        self._skeleton = skeleton
        self._view: tuple[str, str] | None = None
        self._log: list[str] = []
        self._reads_since_edit = 0
        self._actions = {
            "read_file": self._read_file,
            "edit_file": self._edit_file,
            "bash": self._bash,
        }

    @property
    def log(self) -> tuple[str, ...]:
        return tuple(self._log)

    def act(self, reply: str) -> None:
        carry_out = self._actions.get(action_of(reply), self._unparseable)
        self._log.append(carry_out(reply))

    def prompt(self) -> str:
        return (
            "You are fixing a bug in a checked-out repository. Output EXACTLY ONE action per turn, NOTHING else, "
            f"starting with `ACTION:`. {self._demand()}"
            "ACTION: read_file\nPATH: <repo path>\n\n"
            "ACTION: edit_file\nPATH: <repo path>\n<<<<<<< SEARCH\n<exact lines copied from the file above>\n"
            "=======\n<replacement lines>\n>>>>>>> REPLACE\n\n"
            "ACTION: bash\nCMD: <shell, e.g. run a test>\n\nACTION: done\n\n"
            f"## issue\n{self._issue}\n\n## repository files\n{self._skeleton}\n\n"
            f"## file you are viewing\n{self._viewing()}\n\n"
            f"## recent actions\n{self._recent_actions()}\n\nYour next action:"
        )

    def _demand(self) -> str:
        if self._view is not None and self._reads_since_edit >= _READS_BEFORE_AN_EDIT:
            return (
                "You have read enough. Output an `ACTION: edit_file` for the file you are viewing NOW — a "
                "SEARCH/REPLACE that fixes the issue. Do NOT read_file again.\n\n"
            )
        return "Once you have read the relevant file, EDIT it — do not keep re-reading.\n"

    def _viewing(self) -> str:
        if self._view is None:
            return "(no file open yet — read_file one first)"
        path, content = self._view
        return f"# {path}\n```\n{content[:_MAX_VIEW]}\n```"

    def _recent_actions(self) -> str:
        return "\n".join(self._log[-_SHOWN_ACTIONS:]) or "(none yet)"

    def _read_file(self, reply: str) -> str:
        named = _PATH.search(reply)
        path = named.group(1) if named else ""
        content = self._workspace.read_file(path) if path else ""
        self._view = (path, content)
        self._reads_since_edit += 1
        return f"read_file {path} ({len(content)} chars)"

    def _edit_file(self, reply: str) -> str:
        named, edit = _PATH.search(reply), _EDIT.search(reply)
        if named is None or edit is None:
            return "edit_file: malformed (need PATH + a SEARCH/REPLACE block)"
        path = named.group(1)
        note = self._replace_in(path, *edit.groups())
        if "applied" in note:
            self._view = (path, self._workspace.read_file(path))
            self._reads_since_edit = 0
        return note

    def _replace_in(self, path: str, search: str, replace: str) -> str:
        content = self._workspace.read_file(path)
        if not content:
            return f"edit_file {path}: file not found or empty"
        if search not in content:
            return f"edit_file {path}: SEARCH text not found (copy the exact current lines)"
        self._workspace.write_file(path, content.replace(search, replace, 1))
        return f"edit_file {path}: applied"

    def _bash(self, reply: str) -> str:
        named = _CMD.search(reply)
        if named is None:
            return "bash: missing CMD"
        command = named.group(1).strip()
        returncode, output = self._workspace.exec(command)
        return f"bash {command} (rc={returncode}) -> {output[-_SHOWN_OUTPUT:]}"

    def _unparseable(self, reply: str) -> str:
        return f"unparseable (no ACTON:); head: {reply[:80]}"


def solve_in_container(
    instance: dict[str, Any], responder: Responder, *, max_steps: int = 8, verbose: bool = False
) -> str:
    is_screened, reason = firewall_check(instance)
    if not is_screened:
        raise ValueError(
            f"instance {instance.get('instance_id')} is not firewall-screened: {reason}"
        )
    with ContainerWorkspace(instance["instance_id"]) as workspace:
        _, skeleton = workspace.exec("git ls-files | head -400")
        agent = ContainerAgent(workspace, str(instance["problem_statement"]), skeleton)
        for step in range(max_steps):
            reply = asyncio.run(responder.respond(ModelRequest(prompt=agent.prompt()))).text
            action = action_of(reply)
            if verbose:
                print(f"  [step {step}] action={action or '(none)'} | {reply[:90]!r}", flush=True)
            if action == DONE:
                break
            agent.act(reply)
        graded = graded_test_files(str(instance.get("test_patch", "")))
        return workspace.diff(drop_files=frozenset(graded))


__all__ = ["DONE", "ContainerAgent", "Workspace", "action_of", "solve_in_container"]

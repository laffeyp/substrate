# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Solves a SWE-bench instance in a host clone, where a model picks one file and edits it."""

from __future__ import annotations

import asyncio
import shutil
import subprocess
from pathlib import Path
from typing import Any

from research.swebench.solver.applier import apply_candidate
from research.swebench.solver.firewall import firewall_check
from research.swebench.workspace import graded_test_files, host_clone, workspace_diff
from substrate_language_models.model_call import ModelRequest, Responder


def solve_on_host(instance: dict[str, Any], responder: Responder) -> str:
    is_screened, reason = firewall_check(instance)
    if not is_screened:
        raise ValueError(
            f"instance {instance.get('instance_id')} is not firewall-screened: {reason}"
        )
    clone = host_clone(f"https://github.com/{instance['repo']}", instance["base_commit"])
    try:
        issue = str(instance["problem_statement"])
        path = pick_file(responder, issue, _tracked_files(clone))
        if path is None:
            return ""
        content = (Path(clone) / path).read_text(encoding="utf-8", errors="replace")
        apply_candidate(_edits(responder, issue, path, content), clone)
        graded = graded_test_files(str(instance.get("test_patch", "")))
        return workspace_diff(clone, drop_files=frozenset(graded))
    finally:
        shutil.rmtree(clone, ignore_errors=True)


def _tracked_files(clone: str) -> list[str]:
    command = ["git", "-C", clone, "ls-files"]
    return subprocess.run(command, capture_output=True, text=True).stdout.split()


def pick_file(responder: Responder, issue: str, known: list[str]) -> str | None:
    listing = "\n".join(known)
    answer = _answer(
        responder,
        "Which ONE file in this repository most likely needs to be edited to fix the issue?\n\n"
        f"## issue\n{issue}\n\n## repository files\n{listing}\n\n"
        "Reply with exactly one file path from the list above, nothing else.",
    )
    named = answer.strip().partition("\n")[0].strip().strip("`").strip()
    return named if named in known else None


def _edits(responder: Responder, issue: str, path: str, content: str) -> str:
    return _answer(
        responder,
        "Fix the issue by editing the file below. Output ONE OR MORE edit blocks in EXACTLY this format:\n"
        f"# path: {path}\n<<<<<<< SEARCH\n<exact lines to find>\n=======\n<replacement lines>\n>>>>>>> REPLACE\n\n"
        f"## issue\n{issue}\n\n## file: {path}\n```\n{content}\n```\n\nOutput only the edit blocks.",
    )


def _answer(responder: Responder, prompt: str) -> str:
    return asyncio.run(responder.respond(ModelRequest(prompt=prompt))).text


__all__ = ["pick_file", "solve_on_host"]

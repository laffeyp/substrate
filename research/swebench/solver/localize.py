# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""LOCALIZE — the swebench solver's localization phase.

v1: LLM-on-repo-skeleton for file-level localization — the embedding arm is a deliberate cut, GATED
on a measured `recall_at_k` (design §5); without recall measured, a low resolve rate can't be
attributed to localization vs repair. Emits SuspectFiles (the model's suspect set from the issue +
repo skeleton) and EditLocations (the targets the Repairer edits). `recall_at_k(suspect, gold)` is
the observable (#24), computed against the gold-patch files (the ground truth we have at eval time,
NOT shown to the solver).
"""

from __future__ import annotations

import re
from collections.abc import AsyncIterator, Callable
from typing import Any

from substrate.models.model_call import Responder, ModelRequest
from research.swebench.solver.records import EditLocations, SuspectFiles

_Factory = Callable[[], Any]


def build_localize_prompt(issue: str, repo_skeleton: str) -> str:
    return "\n".join(
        [
            "Identify the files most likely to need changes to fix the issue.",
            "",
            "## issue",
            issue,
            "",
            "## repository files",
            repo_skeleton,
            "",
            "List the suspect file paths, one per line, most-likely first. Paths only, no prose.",
        ]
    )


def parse_suspect_files(response: str, known: set[str] | None = None) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for line in response.splitlines():
        s = line.strip().strip("`-*").strip()
        if not s or " " in s:
            continue
        if "/" in s or re.search(r"\.\w+$", s):
            if known is not None and s not in known:
                continue
            if s not in seen:
                seen.add(s)
                out.append(s)
    return out


def localizer_factory(
    responder: Responder,
    issue: str,
    repo_skeleton: str,
    known_files: set[str],
    *,
    top_k: int = 5,
) -> _Factory:

    async def localize(_inp: Any) -> AsyncIterator[Any]:
        reply = await responder.respond(
            ModelRequest(prompt=build_localize_prompt(issue, repo_skeleton))
        )
        response, usage = reply.text, reply.usage
        yield usage
        files = parse_suspect_files(response, known_files)[:top_k]
        yield SuspectFiles(files=tuple(files))
        yield EditLocations(targets=tuple(files))

    return lambda: localize


def full_recall_at_k(suspect_files: tuple[str, ...] | list[str], gold_files: set[str]) -> bool:
    return gold_files.issubset(set(suspect_files))


def recall_at_k(suspect_files: tuple[str, ...] | list[str], gold_files: set[str]) -> float:
    if not gold_files:
        return 1.0
    return len(gold_files & set(suspect_files)) / len(gold_files)

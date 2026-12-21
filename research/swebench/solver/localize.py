# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The localization Producer that asks a model for suspect files, and recall measures over them."""

from __future__ import annotations

import re
from collections.abc import AsyncIterator, Callable

from research.swebench.solver.records import EditLocations, SuspectFiles
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder

type LocalizerBody = Callable[[None], AsyncIterator[ModelUsage | SuspectFiles | EditLocations]]

_SUFFIX = re.compile(r"\.\w+$")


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
    lines = (line.strip().strip("`-*").strip() for line in response.splitlines())
    paths = dict.fromkeys(line for line in lines if _is_path(line))
    return [path for path in paths if known is None or path in known]


def _is_path(text: str) -> bool:
    return " " not in text and ("/" in text or _SUFFIX.search(text) is not None)


def localizer_factory(
    responder: Responder,
    issue: str,
    repo_skeleton: str,
    known_files: set[str],
    *,
    top_k: int = 5,
) -> LocalizerBody:
    async def localize(
        _given: None,
    ) -> AsyncIterator[ModelUsage | SuspectFiles | EditLocations]:
        reply = await responder.respond(
            ModelRequest(prompt=build_localize_prompt(issue, repo_skeleton))
        )
        yield reply.usage
        files = tuple(parse_suspect_files(reply.text, known_files)[:top_k])
        yield SuspectFiles(files=files)
        yield EditLocations(targets=files)

    return localize


def full_recall_at_k(suspect_files: tuple[str, ...] | list[str], gold_files: set[str]) -> bool:
    return gold_files.issubset(suspect_files)


def recall_at_k(suspect_files: tuple[str, ...] | list[str], gold_files: set[str]) -> float:
    if not gold_files:
        return 1.0
    return len(gold_files.intersection(suspect_files)) / len(gold_files)

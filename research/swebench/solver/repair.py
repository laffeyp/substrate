# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The repair phase: a model drafts SEARCH/REPLACE edits and the applier validates each one."""

from __future__ import annotations

import asyncio
import subprocess
import tempfile
from collections import defaultdict
from collections.abc import AsyncIterator, Sequence

from msgspec import Struct, convert

from example_topologies.best_of_n import Body, Candidate, Verdict
from research.swebench.solver.applier import ApplyResult, apply_candidate
from research.swebench.solver.records import AppliedPatch
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder


class RepairDraft(Struct, frozen=True):
    round: int
    slot: int
    context: str
    edit_context: str = ""


def build_repair_prompt(spec: str, edit_context: str, failures: str) -> str:
    parts = [
        "Fix the issue below by emitting SEARCH/REPLACE edits against the given files.",
        "",
        "## issue",
        spec,
        "",
        "## files and edit locations",
        edit_context,
        "",
        "Emit one or more blocks in EXACTLY this format (each marker on its own line):",
        "# path: <relative/path>",
        "<<<<<<< SEARCH",
        "<exact current lines to find>",
        "=======",
        "<replacement lines>",
        ">>>>>>> REPLACE",
        "The SEARCH text must match the file's CURRENT content exactly, as whole lines.",
    ]
    if failures:
        parts += ["", "## a PRIOR attempt failed to apply — correct it:", failures]
    return "\n".join(parts)


def repair_drafter_factory(
    responders: Sequence[Responder], spec: str, edit_context: str = ""
) -> Body:
    async def draft(given: dict[str, object]) -> AsyncIterator[ModelUsage | Candidate]:
        asked = convert(given, RepairDraft)
        prompt = build_repair_prompt(spec, asked.edit_context or edit_context, asked.context)
        responder = responders[asked.slot % len(responders)]
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Candidate(round=asked.round, slot=asked.slot, response=reply.text)

    return draft


def repair_validate_factory(base_checkout: str) -> Body:
    judged: defaultdict[tuple[int, int], asyncio.Event] = defaultdict(asyncio.Event)

    async def validate(given: dict[str, object]) -> AsyncIterator[Verdict | AppliedPatch]:
        candidate = convert(given, Candidate)
        try:
            result = await asyncio.to_thread(_apply_to_a_clone, candidate, base_checkout)
            if candidate.slot > 0:
                await judged[candidate.round, candidate.slot - 1].wait()
            yield Verdict(
                round=candidate.round,
                slot=candidate.slot,
                passed=result.applied,
                returncode=0 if result.applied else 1,
                summary=result.error or "applied",
            )
            if result.applied:
                yield AppliedPatch(
                    round=candidate.round,
                    slot=candidate.slot,
                    model_patch=result.model_patch,
                    creates_file=result.creates_file,
                )
        finally:
            judged[candidate.round, candidate.slot].set()

    return validate


def _apply_to_a_clone(candidate: Candidate, base_checkout: str) -> ApplyResult:
    with tempfile.TemporaryDirectory(
        prefix=f"swebench-r{candidate.round}s{candidate.slot}-", ignore_cleanup_errors=True
    ) as clone:
        subprocess.run(
            ["git", "clone", "--quiet", "--local", base_checkout, clone],
            check=True,
            capture_output=True,
        )
        return apply_candidate(candidate.response, clone)

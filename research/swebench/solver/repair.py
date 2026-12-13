# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""REPAIR — the swebench solver's repair phase.

Nests the shared best-of-N + correction loop (`agents/patterns/best_of_n`) with two
swebench-specific factories:

  - the DRAFTER (the ONLY model work): emits SEARCH/REPLACE edits for the issue + its edit
    locations, and on a correction round the prior candidate's apply failures.
  - the VALIDATOR (deterministic): the applier. For each candidate it clones the repo at base_commit
    into a PRISTINE local clone (the applier's precondition, review #59), applies the edits, and
    emits Verdict (applied cleanly?) + AppliedPatch (the git-diff `model_patch`).

The loop's Solved is an internal hand-off: SELECT (a later phase) reranks ALL of the round's
AppliedPatches, so the swebench topology passes its own termination (Solved is not the run terminal
here).
"""

from __future__ import annotations

import asyncio
import shutil
import subprocess
import tempfile
from collections.abc import AsyncIterator, Callable
from typing import Any

from substrate.agents.model_call import Responder, ModelRequest
from substrate.agents.patterns.best_of_n.contracts import Candidate, Verdict
from research.swebench.solver.applier import apply_candidate
from research.swebench.solver.records import AppliedPatch

_Factory = Callable[[], Any]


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
    responders: list[Responder], spec: str, edit_context: str = ""
) -> _Factory:

    async def draft(inp: Any) -> AsyncIterator[Any]:
        rnd = int(inp.get("round", 1)) if hasattr(inp, "get") else 1
        slot = int(inp.get("slot", 0)) if hasattr(inp, "get") else 0
        failures = str(inp.get("context", "")) if hasattr(inp, "get") else ""
        ctx = (str(inp.get("edit_context", "")) if hasattr(inp, "get") else "") or edit_context
        prompt = build_repair_prompt(spec, ctx, failures)
        reply = await responders[slot % len(responders)].respond(ModelRequest(prompt=prompt))
        response, usage = reply.text, reply.usage
        yield usage
        yield Candidate(round=rnd, slot=slot, response=response)

    return lambda: draft


def repair_validate_factory(base_checkout: str) -> _Factory:
    emit_gate: dict[tuple[int, int], asyncio.Event] = {}

    def _gate(rnd: int, slot: int) -> asyncio.Event:
        ev = emit_gate.get((rnd, slot))
        if ev is None:
            ev = asyncio.Event()
            emit_gate[(rnd, slot)] = ev
        return ev

    async def validate(inp: Any) -> AsyncIterator[Any]:
        rnd = int(inp.get("round", 1)) if hasattr(inp, "get") else 1
        slot = int(inp.get("slot", 0)) if hasattr(inp, "get") else 0
        response = str(inp.get("response", "")) if hasattr(inp, "get") else ""
        try:
            clone = tempfile.mkdtemp(prefix=f"swebench-r{rnd}s{slot}-")
            try:
                await asyncio.to_thread(
                    subprocess.run,
                    ["git", "clone", "--quiet", "--local", base_checkout, clone],
                    check=True,
                    capture_output=True,
                )
                result = await asyncio.to_thread(apply_candidate, response, clone)
            finally:
                shutil.rmtree(clone, ignore_errors=True)
            if slot > 0:
                await _gate(rnd, slot - 1).wait()
            yield Verdict(
                round=rnd,
                slot=slot,
                passed=result.applied,
                returncode=0 if result.applied else 1,
                summary=result.error or "applied",
            )
            if result.applied:
                yield AppliedPatch(
                    round=rnd,
                    slot=slot,
                    model_patch=result.model_patch,
                    creates_file=result.creates_file,
                )
        finally:
            _gate(rnd, slot).set()

    return lambda: validate

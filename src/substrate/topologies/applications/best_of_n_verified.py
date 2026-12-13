# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""best_of_n_verified — generate N candidates, verify each, select the survivor (application-parity
W1.2).

The agent-CLI "best of N with verification" pattern, as a general application on real input. It
COMPOSES the existing `best_of_n_correction` loop: a drafter model fans out N candidates, each is
verified, and the built-in judge selects the first that passes (feeding failures back for another
round, up to the budget). No new loop, no new vocabulary — the Draft/Candidate/Verdict/Solved
records are best_of_n's.

Verification is CALLER-SUPPLIED, exactly as best_of_n intends: pass a deterministic `check(response)
-> (passed, reason)` (substrate's preferred, when the answer is mechanically checkable), or an
INDEPENDENT judge Responder (a different model family than the drafter, per finding #42 —
LLM-as-judge with the judge disjoint from the generator, not a model grading its own work) for
prose/design/ negotiation where no mechanical check exists. Either way the loop and the record are
identical.
"""

from __future__ import annotations

import re
from collections.abc import AsyncIterator, Callable
from typing import Any

from substrate.termination import any_of, threshold_count
from substrate.kernel.termination import quiescence
from ...agents.model_call import ModelRequest, ModelUsage, Responder
from ...kernel.topology import Initial, Topology
from ...failure import on_failure
from ...agents.patterns.best_of_n import Candidate, Verdict, best_of_n_fragment

Check = Callable[[str], tuple[bool, str]]

_PASS = "PASS"  # noqa: S105 — a verdict word, not a credential
_PASS_RE = re.compile(r"\bPASS\b", re.IGNORECASE)
_FAIL_RE = re.compile(r"\bFAIL\b", re.IGNORECASE)


def _verdict_passed(text: str) -> tuple[bool, str]:
    p, f = _PASS_RE.search(text), _FAIL_RE.search(text)
    reason = text.strip()
    if p and (f is None or p.start() < f.start()):
        return True, reason
    if f is not None:
        return False, reason
    return False, f"(unparseable verdict — no PASS/FAIL token: {reason[:120]})"


def _slot_of(inp: Any) -> tuple[int, int]:
    rnd = int(inp.get("round", 1)) if hasattr(inp, "get") else 1
    slot = int(inp.get("slot", 0)) if hasattr(inp, "get") else 0
    return rnd, slot


def _draft_failed(inp: Any, exc: Exception) -> Candidate:
    rnd, slot = _slot_of(inp)
    return Candidate(round=rnd, slot=slot, response=f"(draft failed: {type(exc).__name__})")


def _drafter_body(task: str, drafter: Responder) -> Callable[[Any], AsyncIterator[Any]]:
    async def draft(inp: Any) -> AsyncIterator[Any]:
        rnd, slot = _slot_of(inp)
        context = str(inp.get("context", "")) if hasattr(inp, "get") else ""
        prompt = task
        if context:
            prompt += f"\n\nA PRIOR attempt was REJECTED. Address the feedback and answer again:\n{context}"
        reply = await drafter.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Candidate(round=rnd, slot=slot, response=reply.text)

    return on_failure(draft, emit=_draft_failed)


def _verify_prompt(task: str, response: str) -> str:
    return (
        f"You are an independent verifier — you did NOT write the answer below. Judge whether it "
        f"correctly and completely satisfies the task. Reply with '{_PASS}' on the first line if it "
        f"does, or 'FAIL' on the first line if it does not, then one sentence of reason.\n\n"
        f"TASK:\n{task}\n\nANSWER:\n{response}"
    )


def _validator_body(
    task: str, verify: Check | Responder
) -> Callable[[Any], AsyncIterator[Verdict | ModelUsage]]:
    is_check = callable(verify) and not isinstance(verify, Responder)
    source = "check" if is_check else "model"

    async def validate(inp: Any) -> AsyncIterator[Verdict | ModelUsage]:
        rnd, slot = _slot_of(inp)
        response = str(inp.get("response", "")) if hasattr(inp, "get") else ""
        if is_check:
            passed, reason = verify(response)  # type: ignore[operator]  # deterministic check
        else:
            reply = await verify.respond(  # type: ignore[union-attr]
                ModelRequest(prompt=_verify_prompt(task, response))
            )
            yield reply.usage
            passed, reason = _verdict_passed(reply.text)
        yield Verdict(
            round=rnd,
            slot=slot,
            passed=passed,
            returncode=0 if passed else 1,
            summary=reason,
            source=source,
        )

    def verify_failed(inp: Any, exc: Exception) -> Verdict:
        rnd, slot = _slot_of(inp)
        return Verdict(
            round=rnd,
            slot=slot,
            passed=False,
            returncode=1,
            summary=f"(verify failed: {type(exc).__name__})",
            source=source,
        )

    return on_failure(validate, emit=verify_failed)


def best_of_n_verified_topology(
    task: str,
    *,
    drafter: Responder,
    verify: Check | Responder,
    n: int = 3,
    max_rounds: int = 2,
    deterministic: bool = False,
) -> Topology:
    if n < 1:
        raise ValueError(f"best_of_n_verified_topology: n must be >= 1, got {n}")

    frag = best_of_n_fragment(
        n=n,
        max_rounds=max_rounds,
        draft_body=_drafter_body(task, drafter),
        validate_body=_validator_body(task, verify),
        validator_emits=(Verdict, ModelUsage),
        deterministic=deterministic,
    )
    seeder = frag.producers[0]
    return Topology(
        producers=frag.producers,
        views=frag.views,
        triggers=frag.triggers,
        initial=(Initial(seeder, None),),
        termination=any_of(
            threshold_count("Solved", 1),
            threshold_count("Exhausted", 1),
            quiescence(),
        ),
    )

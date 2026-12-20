# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The two ways to verify a candidate, by a check or by a model, each as a Producer's body."""

from __future__ import annotations

import re
from collections.abc import AsyncIterator, Callable
from enum import StrEnum

from jinja2 import Environment
from msgspec import convert

from substrate import on_failure
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder
from substrate.topologies.best_of_n import Candidate, Verdict

type Check = Callable[[str], tuple[bool, str]]
type Validate = Callable[[dict[str, object]], AsyncIterator[Verdict | ModelUsage]]
type Verify = Callable[[str], Validate]

_VERDICT_WORD = re.compile(r"\b(?:PASS|FAIL)\b", re.IGNORECASE)


class Source(StrEnum):
    CHECK = "check"
    MODEL = "model"


def read_verdict(reply: str) -> tuple[bool, str]:
    word = _VERDICT_WORD.search(reply)
    if word is None:
        return False, f"(unparseable verdict — no PASS/FAIL token: {reply.strip()[:120]})"
    return word.group().upper() == "PASS", reply.strip()


def _verdict(candidate: Candidate, source: Source, *, passed: bool, summary: str) -> Verdict:
    return Verdict(
        round=candidate.round,
        slot=candidate.slot,
        passed=passed,
        returncode=0 if passed else 1,
        summary=summary,
        source=source.value,
    )


def _failed(source: Source) -> Callable[[dict[str, object], Exception], Verdict]:
    def failed(given: dict[str, object], error: Exception) -> Verdict:
        summary = f"(verify failed: {type(error).__name__})"
        return _verdict(convert(given, Candidate), source, passed=False, summary=summary)

    return failed


def verify_by_check(check: Check) -> Verify:
    async def validate(given: dict[str, object]) -> AsyncIterator[Verdict | ModelUsage]:
        candidate = convert(given, Candidate)
        passed, summary = check(candidate.response)
        yield _verdict(candidate, Source.CHECK, passed=passed, summary=summary)

    body = on_failure(validate, emit=_failed(Source.CHECK))
    return lambda _task: body


def verify_by_model(verifier: Responder, prompts: Environment) -> Verify:
    def verify(task: str) -> Validate:
        async def validate(given: dict[str, object]) -> AsyncIterator[Verdict | ModelUsage]:
            candidate = convert(given, Candidate)
            prompt = prompts.get_template("verify.j2").render(
                task=task, response=candidate.response
            )
            reply = await verifier.respond(ModelRequest(prompt=prompt))
            yield reply.usage
            passed, summary = read_verdict(reply.text)
            yield _verdict(candidate, Source.MODEL, passed=passed, summary=summary)

        return on_failure(validate, emit=_failed(Source.MODEL))

    return verify

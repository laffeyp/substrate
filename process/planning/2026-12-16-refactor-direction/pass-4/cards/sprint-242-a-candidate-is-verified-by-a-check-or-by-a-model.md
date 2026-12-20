---
id: 242
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 242 — a candidate is verified by a check or by a model

## scope

`examples/best_of_n_verified/verification.py` is created with the two ways to verify a candidate, `verify_by_check` and `verify_by_model`. Each gives a function that takes the task and returns a Producer's body, so the Topology hands over its own task. `examples/best_of_n_verified/__init__.py` names them.

## prerequisites

- 001 (creates `producer/error_to_event.py`, whose `on_failure` `substrate` exports)
- 241 (creates the template `verify.j2`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/best_of_n_verified.py`, lines 15–103
- `src/substrate/producer/error_to_event.py`, as card 001 creates it
- `src/substrate/topologies/best_of_n/contracts.py`
- `src/substrate/topologies/best_of_n/topology.py`, the input of the validator

## signal contract

### Emits

- no tag of the vocabulary; a body yields `Verdict` and, where a model answered, `ModelUsage`, as today

### Consumes

- the files under `context_files`

### Invariants

- A reply with neither word fails the candidate.
- A check or a model that raises gives a `Verdict` that failed, and no `ModelUsage`.

## artifact contract

### Files created

- `examples/best_of_n_verified/__init__.py`
- `examples/best_of_n_verified/verification.py`

### Files modified

- none

### Edits

**`examples/best_of_n_verified/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The best-of-N example: several drafts of one answer, each verified, until one passes."""

from .verification import read_verdict, verify_by_check, verify_by_model

__all__ = ["read_verdict", "verify_by_check", "verify_by_model"]
```

**`examples/best_of_n_verified/verification.py`**, the whole new file:

```python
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
from substrate.models.model_call import ModelRequest, ModelUsage, Responder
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
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.best_of_n_verified import read_verdict; assert read_verdict('Sure: PASS, not FAIL')[0] and not read_verdict('maybe')[0]"`
- `sh -c '! grep -nE "isinstance|callable\(|type: ignore|\.get\(" examples/best_of_n_verified/verification.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 245 observes both ways: a pass, a failure and an error of each.

## rules

- 12: `on_failure` turns an error into the failed `Verdict`; `Candidate` already has the fields of the body's input.
- 13: two interchangeable behaviors are a Strategy, in Python two functions that return one type. The old body asked `isinstance` what it had been given.
- 16: the input is turned into a `Candidate` where it enters the body, and the task is the Topology's and is not given a second time.
- 17: one word, verify, for the act; the old code also said check, validate and judge.
- 19: `on_failure` is the one broad catch, and it records the failure.

## done criteria

Each way gives a body that a validator of `best_of_n_topology` can run.

## notes

The module is cut from `topology.py` because how a candidate is verified can change without the loop (form, "The examples").

The bodies still receive a dict, because `best_of_n_topology` builds one until pass 5 (`CHUNKS.md`, "Types"). They are named `validate` so that a fingerprint in the record says what the Producer `validator` runs.

A check has no use for the task, which its author knew, so `verify_by_check` leaves it aside.

`read_verdict` takes the first of the two words in the reply, as the two patterns of the old `verdict_passed` did together.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 245.
- [x] Two files, one concept.

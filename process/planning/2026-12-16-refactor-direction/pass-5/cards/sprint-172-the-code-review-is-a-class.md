---
id: 172
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 172 — the code review is a named class

## scope

`code_review_topology` becomes the class `CodeReview(Topology)`, with every parameter the function takes. The judge is given its critiques as a type, and its prompt and its decision are each made by one function. Every caller of the function calls the class.

## prerequisites

- 171 (moves the folder)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/RUNBOOK.md`, "How a Topology is written"
- `example_topologies/code_review/`, its three modules, as card 171 leaves them
- `example_topologies/code_evolution/topology.py`, the pattern of the class

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The function takes `code`, by place or by name, and `responders`, `judge`, `roles`, `quorum`, `deterministic`, `slow_roles` and `linger_seconds` by name, and the class has every one, with the same defaults.
- `CritiquePosted` keeps `role`, `severity`, `summary` and `line_refs`, and `VerdictRendered` keeps `decision`, `cited_roles` and `n_critiques`.
- Each prompt, the order of the events and the rule of the decision are the same: the last verdict word of the judge's reply, and without one the highest severity. A judge that is `None` still decides by severity alone.
- The bodies keep their qualified names, so neither committed record changes.

## artifact contract

### Files created

- none

### Files modified

- `example_topologies/code_review/topology.py`, `example_topologies/code_review/__init__.py`
- `example_topologies/code_review/ci_configuration.py`, the type of one function
- `pyproject.toml`, one ignore
- every caller, by the command of step 3

### Edits

1. **`topology.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Code review as a Topology: role reviewers in parallel, and a judge once a quorum critiques."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable, Mapping, Sequence
from enum import StrEnum
from typing import Any

from msgspec import Struct

from substrate import (
    Initial,
    Join,
    Once,
    Predicate,
    Producer,
    Topology,
    Trigger,
    all_completed,
    any_of,
    cancel_all_others,
    completed,
    kind_buffer,
    quiescence,
)
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder

DEFAULT_ROLES: tuple[str, ...] = ("security", "performance", "style", "correctness", "clarity")
_SUMMARY_CHARS = 200


class _Vocab(StrEnum):
    CRITIQUES = "critiques"
    ADJUDICATE = "adjudicate"


class Decision(StrEnum):
    APPROVE = "approve"
    REQUEST_CHANGES = "request-changes"
    BLOCK = "block"


class CritiquePosted(Struct, frozen=True):
    role: str
    severity: int
    summary: str
    line_refs: tuple[int, ...] = ()


class VerdictRendered(Struct, frozen=True):
    decision: str
    cited_roles: tuple[str, ...]
    n_critiques: int


class Adjudication(Struct, frozen=True):
    critiques: tuple[CritiquePosted, ...]


CRITIQUES = kind_buffer(CritiquePosted, _Vocab.CRITIQUES)


class CodeReview(Topology):
    def __init__(
        self,
        code: str,
        *,
        responders: Mapping[str, Responder],
        judge: Responder | None,
        roles: tuple[str, ...] = DEFAULT_ROLES,
        quorum: int = 3,
        deterministic: bool = True,
        slow_roles: frozenset[str] = frozenset(),
        linger_seconds: float = 0.0,
    ) -> None:
        reviewers: list[Producer[Any, Any]] = [
            Producer(
                _reviewer_factory(
                    role,
                    code,
                    responders[role],
                    wait_seconds=linger_seconds if role in slow_roles else 0.0,
                ),
                (CritiquePosted, ModelUsage),
                key=role,
                deterministic=deterministic,
            )
            for role in roles
        ]
        judge_producer: Producer[Any, Any] = Producer(
            _judge_factory(judge), (VerdictRendered, ModelUsage), deterministic=deterministic
        )
        quorum_of_critiques = Join(on=CritiquePosted, view=CRITIQUES, count=quorum)
        super().__init__(
            producers=(*reviewers, judge_producer),
            views=(CRITIQUES,),
            triggers=(
                Trigger(
                    on=CritiquePosted,
                    start=judge_producer,
                    when=Predicate(quorum_of_critiques.ready),
                    input=lambda context: Adjudication(tuple(quorum_of_critiques.group(context))),
                    policy=Once(),
                    name=_Vocab.ADJUDICATE,
                ),
            ),
            initial=tuple(Initial(reviewer, None) for reviewer in reviewers),
            termination=any_of(
                cancel_all_others(completed(judge_producer)), all_completed(), quiescence()
            ),
        )


def _reviewer_factory(
    role: str, code: str, responder: Responder, *, wait_seconds: float
) -> Callable[[None], AsyncIterator[CritiquePosted | ModelUsage]]:
    async def reviewer(_input: None) -> AsyncIterator[CritiquePosted | ModelUsage]:
        if wait_seconds > 0:
            await asyncio.sleep(wait_seconds)
        reply = await responder.respond(ModelRequest(prompt=_review_prompt(role, code)))
        yield reply.usage
        yield CritiquePosted(
            role=role, severity=_severity_of(reply.text), summary=reply.text[:_SUMMARY_CHARS]
        )

    return reviewer


def _review_prompt(role: str, code: str) -> str:
    return (
        f"You are the {role.upper()} reviewer. Review this code for {role} problems ONLY and name "
        f"the single most important {role} issue in one sentence; ignore issues outside {role}."
        f"\n{code}"
    )


def _severity_of(text: str) -> int:
    return (sum(text.encode()) % 5) + 1


def _judge_factory(
    responder: Responder | None,
) -> Callable[[Adjudication], AsyncIterator[VerdictRendered | ModelUsage]]:
    async def judge(given: Adjudication) -> AsyncIterator[VerdictRendered | ModelUsage]:
        decision = None
        if responder is not None and given.critiques:
            reply = await responder.respond(ModelRequest(prompt=_judge_prompt(given.critiques)))
            yield reply.usage
            decision = _decision_in(reply.text)
        yield VerdictRendered(
            decision=(decision or _decision_by_severity(given.critiques)).value,
            cited_roles=tuple(critique.role for critique in given.critiques),
            n_critiques=len(given.critiques),
        )

    return judge


def _judge_prompt(critiques: Sequence[CritiquePosted]) -> str:
    listed = "\n".join(f"- {critique.role}: {critique.summary}" for critique in critiques)
    return (
        "Adjudicate these code-review critiques. Name the most serious in one sentence, "
        f"then end with exactly one verdict word: block, request-changes, or approve.\n{listed}"
    )


def _decision_in(text: str) -> Decision | None:
    lowered = text.lower()
    named = [decision for decision in Decision if decision in lowered]
    return max(named, key=lowered.rfind, default=None)


def _decision_by_severity(critiques: Sequence[CritiquePosted]) -> Decision:
    highest = max((critique.severity for critique in critiques), default=0)
    if highest >= 4:
        return Decision.BLOCK
    return Decision.REQUEST_CHANGES if highest >= 2 else Decision.APPROVE
```

2. **`__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The code review: reviewers in their roles, a judge, and the events they record."""

from .topology import DEFAULT_ROLES, CodeReview, CritiquePosted, Decision, VerdictRendered

__all__ = ["DEFAULT_ROLES", "CodeReview", "CritiquePosted", "Decision", "VerdictRendered"]
```

3. The callers, from the root of the repository:

```
git grep -lz 'code_review_topology' -- ':(exclude)process' |
  xargs -0 perl -pi -e 's/\bcode_review_topology\b/CodeReview/g'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

4. **`ci_configuration.py`**, as step 3 leaves it. Old:

```python
from substrate import RunResult, Topology
```

New:

```python
from substrate import RunResult
```

Old:

```python
def ci_mode_topology() -> Topology:
```

New:

```python
def ci_mode_topology() -> CodeReview:
```

5. **`pyproject.toml`**. The line goes:

```toml
"example_topologies/code_review/**" = ["ANN401"]
```

### Content assertions

- `sh -c '! git grep -n "code_review_topology" -- "*.py" "docs/*.md"'`
- The class takes what the function took:

```
uv run --locked --extra dev --python 3.12 python -c '
import inspect
from example_topologies.code_review import DEFAULT_ROLES, CodeReview
taken = inspect.signature(CodeReview).parameters
assert list(taken) == ["code", "responders", "judge", "roles", "quorum", "deterministic",
                       "slow_roles", "linger_seconds"]
assert [taken[name].default for name in list(taken)[3:]] == [DEFAULT_ROLES, 3, True, frozenset(), 0.0]
'
```

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py example_topologies.code_review example_topologies.fanout_review` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,INP001,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 example_topologies/code_review` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/code_review tests/example_topologies/fanout_review tests/test_structure.py` returns 0

## observation contract

The comparison of the records runs both reviews, the fixed function and the repository's change, and finds every event where it was, with the same prompts behind it.

## rules

- 14: what a reviewer is asked, what the judge is asked and what is decided without a word of the judge are each one function.
- 15: the class shows its own `__init__`.
- 16: the judge reads an `Adjudication`, where it read a dict with a default for each key, and the three decisions are an `Enum`.

## done criteria

`CodeReview` is the one name of the review.

## notes

An `Adjudication` is recorded as the input of the judge with the same bytes as the dict it replaces: one key, `critiques`. `VerdictRendered.decision` stays a `str`, so a record's schema does not change.

The type of `judge` says now that it may be `None`, which the body has always allowed for.

`max(named, key=lowered.rfind)` gives the decision named last, as the list of pairs did. No two words can end the search at one place, because none begins another.

The callers the command renames: `example_topologies/fanout_review/topology.py`, the CI configuration, the tests of both reviews and `docs/application-catalogue.md`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its face and a rename made by one command, one concept.

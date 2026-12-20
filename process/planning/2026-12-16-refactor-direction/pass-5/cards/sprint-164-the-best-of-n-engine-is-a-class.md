---
id: 164
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 164 — the best-of-N engine is a named class

## scope

`best_of_n_topology` becomes the class `BestOfN(Topology)`, with every parameter the function takes. What a judge decides at the end of a round is one function, `decide_round`, apart from the Producer that records it. Every caller of the function calls the class.

## prerequisites

- 163 (moves the folder)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/RUNBOOK.md`, "How a Topology is written"
- `example_topologies/best_of_n/`, its three modules, as card 163 leaves them
- `example_topologies/code_evolution/topology.py`, the pattern of the class
- `tests/example_topologies/best_of_n/test_best_of_n_fragment.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The function takes `n`, `max_rounds`, `draft_body`, `validate_body`, `judge_body`, `validator_emits`, `judge_emits`, `deterministic` and `draft_input_extra`, all by name, and the class has every one, with the same defaults.
- The four Producers (`seeder`, `drafter`, `validator`, `judge`), the three Triggers (`draft`, `validate`, `judge`) and the View `verdicts` keep their names, their events and their order. The engine still has no initial Producer.
- Each body is given what it is given today: the drafter `round`, `slot`, `context` and the extra fields; the validator `round`, `slot`, `response`; the judge `round` and `verdicts`.
- The bodies of the seeder and the judge keep their qualified names, so no committed record changes.

## artifact contract

### Files created

- `tests/example_topologies/best_of_n/test_declaration.py`, by `git mv` from `test_best_of_n_fragment.py`

### Files modified

- `example_topologies/best_of_n/topology.py`, `example_topologies/best_of_n/__init__.py`
- `pyproject.toml`, one ignore
- every caller, by the command of step 3

### Edits

1. **`example_topologies/best_of_n/topology.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Best of N as a Topology to include: N drafts, a validator for each, and a judge per round."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from typing import Any

from msgspec import Struct, convert
from msgspec.structs import asdict

from substrate import Ctx, Join, Predicate, Producer, Topology, Trigger, kind_buffer
from substrate_language_models.model_call import ModelUsage

from .events import Candidate, Draft, Exhausted, Solved, Verdict

type Body = Callable[[Any], AsyncIterator[Any]]
type DraftInput = Callable[[Ctx[Draft]], dict[str, Any]]


class _Kind(StrEnum):
    SEEDER = "seeder"
    DRAFTER = "drafter"
    VALIDATOR = "validator"
    JUDGE = "judge"


class _TriggerName(StrEnum):
    DRAFT = "draft"
    VALIDATE = "validate"
    JUDGE = "judge"


class _ViewName(StrEnum):
    VERDICTS = "verdicts"


class JudgedRound(Struct, frozen=True):
    round: int
    verdicts: tuple[Verdict, ...]


VERDICTS = kind_buffer(Verdict, _ViewName.VERDICTS)


class BestOfN(Topology):
    def __init__(
        self,
        *,
        n: int,
        max_rounds: int,
        draft_body: Body,
        validate_body: Body,
        judge_body: Body | None = None,
        validator_emits: tuple[type[Any], ...] = (Verdict,),
        judge_emits: tuple[type[Any], ...] = (Solved, Draft, Exhausted),
        deterministic: bool = False,
        draft_input_extra: DraftInput | None = None,
    ) -> None:
        seeder: Producer[Any, Any] = Producer(
            _seeder_body(n), (Draft,), name=_Kind.SEEDER, deterministic=deterministic
        )
        drafter: Producer[Any, Any] = Producer(
            draft_body, (Candidate, ModelUsage), name=_Kind.DRAFTER, deterministic=deterministic
        )
        validator: Producer[Any, Any] = Producer(
            validate_body, validator_emits, name=_Kind.VALIDATOR, deterministic=deterministic
        )
        judge: Producer[Any, Any] = Producer(
            judge_body or _select_first_judge_body(n, max_rounds),
            judge_emits,
            name=_Kind.JUDGE,
            deterministic=deterministic,
        )
        whole_round = Join(on=Verdict, view=VERDICTS, key=lambda verdict: verdict["round"], count=n)
        super().__init__(
            producers=(seeder, drafter, validator, judge),
            views=(VERDICTS,),
            triggers=(
                Trigger(
                    on=Draft,
                    start=drafter,
                    input=_draft_input(draft_input_extra),
                    name=_TriggerName.DRAFT,
                ),
                Trigger(
                    on=Candidate,
                    start=validator,
                    input=lambda context: asdict(context.event),
                    name=_TriggerName.VALIDATE,
                ),
                Trigger(
                    on=Verdict,
                    start=judge,
                    when=Predicate(whole_round.ready),
                    input=lambda context: {
                        "round": context.event.round,
                        "verdicts": whole_round.group(context),
                    },
                    name=_TriggerName.JUDGE,
                ),
            ),
        )


def decide_round(
    judged: JudgedRound, *, n: int, max_rounds: int, told: Callable[[Verdict], str]
) -> tuple[Solved | Draft | Exhausted, ...]:
    winner = next((verdict for verdict in judged.verdicts if verdict.passed), None)
    if winner is not None:
        return (Solved(round=judged.round, slot=winner.slot),)
    if judged.round >= max_rounds:
        return (Exhausted(rounds=judged.round),)
    failures = "\n\n".join(told(verdict) for verdict in judged.verdicts)
    return tuple(Draft(round=judged.round + 1, slot=slot, context=failures) for slot in range(n))


def _draft_input(extra: DraftInput | None) -> DraftInput:
    if extra is None:
        return lambda context: asdict(context.event)
    return lambda context: {**asdict(context.event), **extra(context)}


def _seeder_body(n: int) -> Callable[[None], AsyncIterator[Draft]]:
    async def seed(_input: None) -> AsyncIterator[Draft]:
        for slot in range(n):
            yield Draft(round=1, slot=slot, context="")

    return seed


def _select_first_judge_body(n: int, max_rounds: int) -> Body:
    async def judge(given: dict[str, object]) -> AsyncIterator[Solved | Draft | Exhausted]:
        judged = convert(given, JudgedRound)
        for decided in decide_round(judged, n=n, max_rounds=max_rounds, told=_failed_validation):
            yield decided

    return judge


def _failed_validation(verdict: Verdict) -> str:
    return (
        f"[candidate {verdict.slot}] validation failed (rc {verdict.returncode})\n{verdict.summary}"
    )
```

2. **`example_topologies/best_of_n/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Best of N: the Topology another one includes, its events, and what its judge decides."""

from .events import Candidate, Draft, Exhausted, Solved, Verdict
from .topology import VERDICTS, BestOfN, Body, JudgedRound, decide_round

__all__ = [
    "VERDICTS",
    "BestOfN",
    "Body",
    "Candidate",
    "Draft",
    "Exhausted",
    "JudgedRound",
    "Solved",
    "Verdict",
    "decide_round",
]
```

3. The test of the declaration, and the callers, from the root of the repository:

```
git mv tests/example_topologies/best_of_n/test_best_of_n_fragment.py tests/example_topologies/best_of_n/test_declaration.py
git grep -lz 'best_of_n_topology' -- ':(exclude)process' |
  xargs -0 perl -pi -e 's/\bbest_of_n_topology\b/BestOfN/g'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

4. **`tests/example_topologies/best_of_n/test_declaration.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the parts of best of N that a Topology which includes it can rely on."""

from example_topologies.best_of_n import BestOfN


async def _no_event(_given):
    return
    yield


def test_the_engine_names_its_parts_and_starts_none():
    engine = BestOfN(n=2, max_rounds=1, draft_body=_no_event, validate_body=_no_event)

    assert [producer.kind for producer in engine.producers] == [
        "seeder",
        "drafter",
        "validator",
        "judge",
    ]
    assert [trigger.id for trigger in engine.triggers] == ["draft", "validate", "judge"]
    assert [view.wire_name for view in engine.views] == ["verdicts"]
    assert engine.initial == ()
```

5. **`pyproject.toml`**. The line goes:

```toml
"example_topologies/best_of_n/**" = ["ANN401"]
```

### Content assertions

- `sh -c '! git grep -nE "best_of_n_(topology|fragment)" -- "*.py" "docs/*.md"'`
- The class takes what the function took:

```
uv run --locked --extra dev --python 3.12 python -c '
import inspect
from example_topologies.best_of_n import BestOfN, Draft, Exhausted, Solved, Verdict
taken = inspect.signature(BestOfN).parameters
assert list(taken) == ["n", "max_rounds", "draft_body", "validate_body", "judge_body",
                       "validator_emits", "judge_emits", "deterministic", "draft_input_extra"]
assert taken["validator_emits"].default == (Verdict,)
assert taken["judge_emits"].default == (Solved, Draft, Exhausted)
assert taken["deterministic"].default is False
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,INP001,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 example_topologies/best_of_n` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" tests/example_topologies/best_of_n tests/example_topologies/best_of_n_verified tests/example_topologies/coding_flow tests/example_topologies/test_committed_records.py tests/test_structure.py research/tests/assay research/tests/swebench/solver` returns 0

## observation contract

`test_committed_records.py` runs `best_of_n_verified`, and `research/tests/swebench/solver/` runs the repair, each on the class, and compares the events with the committed record.

## rules

- 11, 13: the engine hides the rounds; a caller gives it bodies and knows no Trigger.
- 12: `Join`, `kind_buffer`, `asdict` and `convert` do the work; `best_of_n_verified` reads its inputs with `convert` too.
- 14, 18: what follows from a round's verdicts is worked out by `decide_round`, which touches no Producer.
- 15: the class shows its own `__init__`, and every part is built there.
- 16: a verdict is a `Verdict`, where the old judge read a dict and gave each missing key a default.

## done criteria

`BestOfN` is the one name of the engine.

## notes

`best_of_n_fragment` was the deprecated name of the function, and goes with it; the plan says the function goes. One test goes for that name, `test_the_old_name_gives_the_same_loop` (C12). The other test of its file is kept under a name that says the behavior.

`decide_round` is public because the judge of `coding_flow/` decides the same and tells a failure in other words; card 166 uses it. The old defaults for a missing key could not be reached: a Trigger always gives the keys.

The callers the command renames: `best_of_n_verified/topology.py`, `coding_flow/topology.py`, `research/swebench/solver/assemble.py`, `research/tests/swebench/solver/test_swebench_repair.py`, `tests/support/best_of_n_parts.py`, and two documents. They give every argument by name, so the call is the same.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its face and a rename made by one command, one concept.

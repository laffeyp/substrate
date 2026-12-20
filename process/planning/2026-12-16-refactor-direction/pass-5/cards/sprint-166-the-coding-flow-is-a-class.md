---
id: 166
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 166 — the coding flow is a named class

## scope

`coding_flow_topology` becomes the class `CodingFlow(Topology)`, with every parameter the function takes. It includes `BestOfN`, reads its inputs as the events they come from, and judges a round with `decide_round`. Every caller of the function calls the class.

## prerequisites

- 162 (moves the folder)
- 164 (writes `BestOfN` and `decide_round`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/RUNBOOK.md`, "How a Topology is written"
- `example_topologies/coding_flow/topology.py` and `__init__.py`, as card 164 leaves them
- `example_topologies/best_of_n/topology.py`
- `tests/example_topologies/coding_flow/test_coding_flow_drafter_failure.py`
- `tests/support/model_call_stubs.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The function takes `task`, by place or by name, and `responders`, `n`, `max_rounds`, `timeout`, `environment` and `deterministic` by name, and the class has every one, with the same defaults. Without a task it is given the key-value store.
- Each prompt, each text of a failed call and each text a failed gate leaves for the next round is the same, letter for letter.
- The flow includes the four Producers, three Triggers and one View of `BestOfN`, starts the seeder, and ends on `Solved`, on `Exhausted` or when nothing is left to do.
- `ci_responders` and `walkthrough_responders` do not change.

## artifact contract

### Files created

- `tests/example_topologies/coding_flow/test_drafter.py`, by `git mv` from `test_coding_flow_drafter_failure.py`

### Files modified

- `example_topologies/coding_flow/topology.py`, `example_topologies/coding_flow/__init__.py`
- `pyproject.toml`, one ignore and one line of a contract
- every caller, by the command of step 3

### Edits

1. **`example_topologies/coding_flow/topology.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Models draft the files of a task, a gate tests each draft, and a failed round is corrected."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Mapping, Sequence

from msgspec import convert

from example_topologies.best_of_n import (
    BestOfN,
    Body,
    Candidate,
    Draft,
    Exhausted,
    JudgedRound,
    Solved,
    Verdict,
    decide_round,
)
from substrate import Initial, Topology, any_of, on_failure, quiescence, threshold_count
from substrate.utils import describe_error
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder
from substrate_language_models.ollama.responder import OllamaResponder

from .gate import parse_artifacts, run_gate, sanitize_candidate_artifacts
from .task import CodingTask, kvstore_task


class CodingFlow(Topology):
    def __init__(
        self,
        task: CodingTask | None = None,
        *,
        responders: Sequence[Responder],
        n: int = 3,
        max_rounds: int = 2,
        timeout: float = 60.0,
        environment: Mapping[str, str] | None = None,
        deterministic: bool = False,
    ) -> None:
        job = kvstore_task() if task is None else task
        rounds = BestOfN(
            n=n,
            max_rounds=max_rounds,
            draft_body=_drafter_body(job, responders),
            validate_body=_validator_body(job, timeout, environment),
            judge_body=_judge_body(n, max_rounds),
            deterministic=deterministic,
        )
        super().__init__(
            includes=(rounds,),
            initial=(Initial(rounds.producers[0], None),),
            termination=any_of(
                threshold_count(Solved.__name__, 1),
                threshold_count(Exhausted.__name__, 1),
                quiescence(),
            ),
        )


def _drafter_body(task: CodingTask, responders: Sequence[Responder]) -> Body:
    async def draft(given: dict[str, object]) -> AsyncIterator[Candidate | ModelUsage]:
        asked = convert(given, Draft)
        responder = responders[asked.slot % len(responders)]
        reply = await responder.respond(ModelRequest(prompt=_prompt(task, asked.context)))
        yield reply.usage
        yield Candidate(round=asked.round, slot=asked.slot, response=reply.text)

    return on_failure(draft, emit=_failed_draft)


def _prompt(task: CodingTask, failures: str) -> str:
    if not failures:
        return task.spec
    return (
        f"{task.spec}\n\nA PRIOR attempt FAILED the gate. Return a corrected full set of files. "
        f"The gate output was:\n{failures}"
    )


def _failed_draft(given: dict[str, object], error: Exception) -> Candidate:
    asked = convert(given, Draft)
    response = f"[model call failed: {describe_error(error)}]"
    return Candidate(round=asked.round, slot=asked.slot, response=response)


def _validator_body(
    task: CodingTask, timeout: float, environment: Mapping[str, str] | None
) -> Body:
    async def validate(given: dict[str, object]) -> AsyncIterator[Verdict]:
        candidate = convert(given, Candidate)
        drafted = sanitize_candidate_artifacts(parse_artifacts(candidate.response))
        result = await asyncio.to_thread(
            run_gate,
            {**drafted, **task.fixtures},
            task.gate,
            timeout=timeout,
            environment=environment,
        )
        yield Verdict(
            round=candidate.round,
            slot=candidate.slot,
            passed=result.passed,
            returncode=result.returncode,
            summary=result.summary,
        )

    return validate


def _judge_body(n: int, max_rounds: int) -> Body:
    async def judge(given: dict[str, object]) -> AsyncIterator[Solved | Draft | Exhausted]:
        judged = convert(given, JudgedRound)
        for decided in decide_round(judged, n=n, max_rounds=max_rounds, told=_failed_gate):
            yield decided

    return judge


def _failed_gate(verdict: Verdict) -> str:
    return f"[candidate {verdict.slot}] gate exit {verdict.returncode}\n{verdict.summary}"


def ci_responders(task: CodingTask, n: int = 3) -> list[Responder]:
    return [
        DeterministicResponder(seed=i, menu=[task.ci_good if i == n - 1 else task.ci_bad])
        for i in range(n)
    ]


def walkthrough_responders(
    models: list[str] | str, *, temperature: float = 0.6, max_tokens: int = 4096
) -> list[Responder]:
    names = [models] if isinstance(models, str) else list(models)
    return [OllamaResponder(m, temperature=temperature, max_tokens=max_tokens) for m in names]
```

2. **`example_topologies/coding_flow/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The coding flow: its topology, the gate that tests each draft, and the coding task."""

from .gate import GateResult, parse_artifacts, run_gate, sanitize_candidate_artifacts
from .task import CodingTask, kvstore_task
from .topology import CodingFlow, walkthrough_responders

__all__ = [
    "CodingFlow",
    "CodingTask",
    "GateResult",
    "kvstore_task",
    "parse_artifacts",
    "run_gate",
    "sanitize_candidate_artifacts",
    "walkthrough_responders",
]
```

3. The test of the drafter, and the callers, from the root of the repository:

```
git mv tests/example_topologies/coding_flow/test_coding_flow_drafter_failure.py tests/example_topologies/coding_flow/test_drafter.py
git grep -lz 'coding_flow_topology' -- ':(exclude)process' |
  xargs -0 perl -pi -e 's/\bcoding_flow_topology\b/CodingFlow/g'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

4. **`tests/example_topologies/coding_flow/test_drafter.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the candidate a coding flow records when the call of its model succeeds or fails."""

from msgspec import convert

from example_topologies.best_of_n import Candidate
from example_topologies.coding_flow import CodingFlow, CodingTask
from substrate import Initial, Topology, quiescence, read_record
from substrate.event.kinds import PRODUCER_COMPLETED, PRODUCER_EMITTED_INVALID
from substrate_language_models.model_call import ModelUsage
from tests.support.model_call_stubs import USAGE, Raises, Says
from tests.support.recorded_events import recorded

_TASK = CodingTask(name="any", spec="Write it.", gate="false", fixtures={}, ci_good="", ci_bad="")


class RaisesFromAnother:
    async def respond(self, request):
        try:
            raise OSError("disk")
        except OSError as cause:
            raise RuntimeError("wrapped") from cause


async def _drafted(root, *responders, n=1):
    await CodingFlow(_TASK, responders=responders, n=n, max_rounds=1).run(root)
    return sorted(recorded(root, Candidate), key=lambda candidate: candidate.slot)


async def _emitted(root, responders, *, round_number=1, slot=0):
    flow = CodingFlow(_TASK, responders=responders, n=1, max_rounds=1)
    drafter = next(producer for producer in flow.producers if producer.kind == "drafter")
    asked = {"round": round_number, "slot": slot, "context": ""}
    await Topology(
        producers=(drafter,),
        initial=(Initial(drafter, asked),),
        termination=quiescence(),
    ).run(root)
    events = list(read_record(root, resolve_blobs=True))
    assert sum(event["kind"] == PRODUCER_COMPLETED for event in events) == 1
    assert not any(event["kind"] == PRODUCER_EMITTED_INVALID for event in events)
    types = {ModelUsage.__name__: ModelUsage, Candidate.__name__: Candidate}
    return [
        convert(event["payload"], types[event["kind"]])
        for event in events
        if not event["kind"].startswith("substrate.")
    ]


async def test_a_reply_is_recorded_with_its_usage(tmp_path):
    events = await _emitted(tmp_path, [Says("files")])

    assert events == [USAGE, Candidate(round=1, slot=0, response="files")]


async def test_a_failed_call_is_recorded_as_a_candidate_that_names_the_error(tmp_path):
    events = await _emitted(tmp_path, [Raises()], round_number=2)

    assert events == [
        Candidate(round=2, slot=0, response="[model call failed: RuntimeError: model unreachable]")
    ]
    assert not any(isinstance(event, ModelUsage) for event in events)


async def test_a_failed_call_names_the_cause_of_its_error(tmp_path):
    events = await _emitted(tmp_path, [RaisesFromAnother()])

    assert events == [
        Candidate(
            round=1,
            slot=0,
            response="[model call failed: RuntimeError: wrapped; caused by OSError: disk]",
        )
    ]


async def test_a_wrapped_slot_selects_the_failing_model(tmp_path):
    events = await _emitted(tmp_path, [Says("fine"), Raises()], slot=3)

    assert [type(event) for event in events] == [Candidate]
    assert events[0].response.startswith("[model call failed: RuntimeError")


async def test_the_models_take_the_drafts_in_turn(tmp_path):
    drafted = await _drafted(tmp_path, Says("first"), Says("second"), n=3)

    assert [candidate.response for candidate in drafted] == ["first", "second", "first"]
```

5. **`pyproject.toml`**. The line goes:

```toml
"example_topologies/coding_flow/**" = ["ANN401"]
```

In the contract "an example topology imports no other but the engine it configures" the line goes, because the flow reads the engine's face alone, and import-linter fails on a line that matches no import:

```toml
  "example_topologies.coding_flow.** -> example_topologies.best_of_n.**",
```

### Content assertions

- `sh -c '! git grep -n "coding_flow_topology" -- "*.py" "docs/*.md"'`
- `sh -c '! git grep -n "_drafter_body" -- tests'`
- The class takes what the function took:

```
uv run --locked --extra dev --python 3.12 python -c '
import inspect
from example_topologies.coding_flow import CodingFlow
taken = {name: given.default for name, given in inspect.signature(CodingFlow).parameters.items()}
assert taken.pop("responders") is inspect.Parameter.empty
assert taken == {"task": None, "n": 3, "max_rounds": 2, "timeout": 60.0,
                 "environment": None, "deterministic": False}
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,INP001,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 example_topologies/coding_flow` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/coding_flow tests/test_structure.py research/tests/assay/test_assay_coding.py` returns 0

## observation contract

The tests run the flow on stand-ins, with the real gate on real files, and read the record.

## rules

- 12: `decide_round`, `on_failure`, `convert` and `describe_error` do what the folder wrote again: the judge's rule stood here and in the engine.
- 14: the prompt, the failed draft and the failed gate are each told by one function.
- 15: the class shows its own `__init__` and is built from a `BestOfN`.
- 16: an input is read as the event it comes from, where each field was read from a dict with a default.
- 21: the drafter is tested on the record, where the old tests called a private function.

## done criteria

`CodingFlow` is the one name of the flow.

## notes

`ci_responders` and `walkthrough_responders` stay here until card 168 makes the module the form gives them.

The four old tests of the drafter now run the public `drafter` Producer selected from `CodingFlow.producers`, in a Topology of its own. They retain the exact ordered successful emissions, the round-2/slot-0 failure and absence of usage, the chained failure's full Candidate, and slot 3 selecting the second, failing responder. The existing successful round-robin test is an additional fifth case. Inputs include the `context` field required by `Draft`; its empty value is the old implicit default.

Build correction (E5, 2026-12-20): events are decoded in record order rather than read as separate kind lists, so usage must precede the candidate. The helper requires normal Producer completion and no invalid emission, so filtering lifecycle events cannot hide a failed or invalid body. No test imports a private drafter function.

The callers the command renames: `research/assay/coding.py`, two tests of the folder and one document.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its face and a rename made by one command, one concept.

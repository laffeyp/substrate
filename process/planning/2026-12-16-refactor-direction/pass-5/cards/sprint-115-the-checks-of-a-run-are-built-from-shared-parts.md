---
id: 115
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 115 — the checks of a run are built from shared parts

## scope

`src/substrate_testing/conformance/run_checks.py`, checks 1 to 9, says each check's number and name once, reads a record through three small functions, types every Producer's input, and returns a bad case first.

## prerequisites

- 112 (moves the module)
- 114 (writes `Check`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_testing/conformance/run_checks.py`, as card 112 leaves it
- `src/substrate_testing/conformance/result.py`, as card 114 leaves it
- `src/substrate_testing/conformance/record_checks.py`, which imports `BASIC`, `COUNTER` and `CountReached`
- `tests/substrate_testing/conformance/test_conformance.py`
- `tests/producer/test_composition.py`, which imports `BASIC` and `CountReached`

## signal contract

### Emits

- none; the checks read what their runs record

### Consumes

- the files under `context_files`

### Invariants

- Each check runs the same topology, asks the same things of its record, and gives the same status, name and detail.
- The nine functions keep their names and take the root of a record.
- `BASIC`, `COUNTER` and `CountReached` keep their names and their kinds.
- The module calls `replay` by its own name, which a test replaces.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_testing/conformance/run_checks.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Holds conformance checks 1 to 9, and the topology and the reads of a record all checks share."""

from __future__ import annotations

import asyncio
import time
from collections import defaultdict
from collections.abc import AsyncIterator
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.bus.phase import RunStatus
from substrate.event.kinds import (
    PREDICATE_QUARANTINED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    RUN_FINALISED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)
from substrate.event.lifecycle import InvalidReason, ProducerFailed
from substrate.predicate.predicate import Predicate
from substrate.producer.input_producer import input_producer
from substrate.producer.producer import Producer
from substrate.producer.topology_producer import Export, topology_producer
from substrate.record.projections.divergence import first_divergence
from substrate.record.record_reader import read_record
from substrate.record.replay import replay
from substrate.termination.policy import Decision, TermContext, TerminationPolicy, quiescence
from substrate.termination.recipes import threshold_count
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Ctx, Once, PerEvent, Trigger

from .result import Check, CheckResult

_RETRY_ENRICHMENT = Check(1, "Retry enrichment")
_SINGLE_CASCADE = Check(2, "Single legal cascade")
_BACKPRESSURE = Check(3, "Backpressure liveness")
_INVALID_EMISSION = Check(4, "Invalid-emission cascade")
_QUIESCENCE = Check(5, "Quiescence")
_REPLAY_ROUNDTRIP = Check(6, "Replay round-trip")
_EXPORT_BOUNDARY = Check(7, "Export boundary")
_QUARANTINE = Check(8, "Quarantine visibility")
_DETERMINISM = Check(9, "Determinism")

_OVER_BUDGET_S = 0.0005


class CountReached(Struct, frozen=True):
    n: int


class FailReason(Struct, frozen=True):
    reason: str


class Undeclared(Struct, frozen=True):
    x: int


class OuterTick(Struct, frozen=True):
    n: int


class _Part(StrEnum):
    DOUBLING = "doubling"


async def _counter(_input: object) -> AsyncIterator[CountReached]:
    for n in range(1, 4):
        yield CountReached(n=n)


async def _doubler(count: CountReached) -> AsyncIterator[CountReached]:
    yield CountReached(n=count.n * 2)


async def _failing(_input: object) -> AsyncIterator[CountReached]:
    raise RuntimeError("boom")
    yield  # pragma: no cover


async def _retrier(failure: FailReason) -> AsyncIterator[CountReached]:
    yield CountReached(n=len(failure.reason))


async def _undeclaring(_input: object) -> AsyncIterator[Undeclared]:
    yield Undeclared(x=1)


COUNTER: Producer[None, CountReached] = Producer(_counter, (CountReached,))
DOUBLER: Producer[CountReached, CountReached] = Producer(_doubler, (CountReached,))
BASIC = Topology(
    producers=(COUNTER,),
    initial=(Initial(COUNTER, None),),
    termination=threshold_count(PRODUCER_COMPLETED, 1),
)


async def recorded_frames(topology: Topology, root: Path) -> list[dict[str, Any]]:
    await topology.run(root)
    return list(read_record(root))


def frames_of_kind(frames: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [frame for frame in frames if frame["kind"] == kind]


def _firings_of(frames: list[dict[str, Any]], trigger: Trigger[Any, Any]) -> list[dict[str, Any]]:
    fired = frames_of_kind(frames, TRIGGER_FIRED)
    return [frame for frame in fired if frame["payload"].get("trigger_id") == trigger.id]


async def check_1_retry_enrichment(root: Path) -> CheckResult:
    failing: Producer[None, CountReached] = Producer(_failing, (CountReached,))
    retrier: Producer[FailReason, CountReached] = Producer(_retrier, (CountReached,))
    retry_on_failure: Trigger[ProducerFailed, FailReason] = Trigger(
        on=ProducerFailed,
        start=retrier,
        input=lambda context: FailReason(reason=context.event.error),
        policy=PerEvent(),
    )
    topology = Topology(
        producers=(failing, retrier),
        triggers=(retry_on_failure,),
        initial=(Initial(failing, None),),
        termination=quiescence(),
    )
    frames = await recorded_frames(topology, root)
    failures = frames_of_kind(frames, PRODUCER_FAILED)
    firings = _firings_of(frames, retry_on_failure)
    if not failures or not firings:
        return _RETRY_ENRICHMENT.failed("no retry firing on ProducerFailed")
    reason = failures[0]["payload"].get("error", "")
    resolved = firings[0]["payload"].get("resolved_input") or {}
    if not isinstance(resolved, dict) or resolved.get("reason") != reason or not reason:
        return _RETRY_ENRICHMENT.failed(f"firing did not carry the failure reason: {resolved!r}")
    return _RETRY_ENRICHMENT.passed(
        "retry firing's resolved input carried the failure reason from the same event"
    )


def _is_first(context: Ctx[CountReached]) -> bool:
    return context.event.n == 1


async def check_2_single_cascade(root: Path) -> CheckResult:
    on_first: Trigger[CountReached, CountReached] = Trigger(
        on=CountReached,
        start=DOUBLER,
        when=Predicate(_is_first),
        input=lambda context: context.event,
        policy=Once(),
    )
    doubling = Topology(producers=(DOUBLER,), triggers=(on_first,)).namespaced(_Part.DOUBLING)
    (double,) = doubling.triggers
    topology = Topology(initial=BASIC.initial, termination=quiescence(), includes=(BASIC, doubling))
    frames = await recorded_frames(topology, root)
    seqs = [frame["seq"] for frame in frames]
    firings = _firings_of(frames, double)
    is_dense = seqs == list(range(len(seqs)))
    if not is_dense or len(firings) != 1 or "input_sha256" not in firings[0]["payload"]:
        return _SINGLE_CASCADE.failed(f"seqs={seqs[:5]}.. fired={len(firings)}")
    return _SINGLE_CASCADE.passed("dense seq; one firing; input hash recorded")


async def check_3_backpressure(root: Path) -> CheckResult:
    outside_counts = input_producer(CountReached)
    topology = Topology(
        producers=(outside_counts,),
        initial=BASIC.initial,
        termination=quiescence(),
        includes=(BASIC,),
    )
    runtime = Runtime(root, admission=1)

    async def count_from_outside() -> None:
        while not runtime.is_running():
            await asyncio.sleep(0)
        runtime.start_producer(Initial(outside_counts, CountReached(n=4)))

    async with asyncio.TaskGroup() as tasks:
        tasks.create_task(runtime.run(topology))
        tasks.create_task(count_from_outside())
    counted: defaultdict[str, list[int]] = defaultdict(list)
    for frame in frames_of_kind(list(read_record(root)), CountReached.__name__):
        counted[frame["producer"]["kind"]].append(frame["payload"]["n"])
    if counted != {COUNTER.kind: [1, 2, 3], outside_counts.kind: [4]}:
        return _BACKPRESSURE.failed("emissions lost under bound-1")
    return _BACKPRESSURE.passed("all emissions through bound-1")


async def check_4_invalid_emission(root: Path) -> CheckResult:
    undeclaring: Producer[None, Any] = Producer(_undeclaring, (CountReached,))
    topology = Topology(
        producers=(undeclaring,),
        initial=(Initial(undeclaring, None),),
        termination=quiescence(),
    )
    frames = await recorded_frames(topology, root)
    invalid = frames_of_kind(frames, PRODUCER_EMITTED_INVALID)
    is_reported = bool(invalid) and invalid[0]["payload"]["reason"] == InvalidReason.UNKNOWN_KIND
    if not is_reported or frames_of_kind(frames, Undeclared.__name__):
        return _INVALID_EMISSION.failed("invalid emission not recorded")
    return _INVALID_EMISSION.passed("undeclared kind -> sequenced invalid event")


async def check_5_quiescence(root: Path) -> CheckResult:
    result = await BASIC.run(root)
    *_, last = read_record(root)
    if result.status is not RunStatus.FINALISED or last["kind"] != RUN_FINALISED:
        return _QUIESCENCE.failed(f"status={result.status}")
    return _QUIESCENCE.passed("logical-cooldown run finalised on quiescence")


async def check_6_replay_roundtrip(root: Path) -> CheckResult:
    outside_counts = input_producer(CountReached)
    topology = Topology(
        producers=(outside_counts,),
        initial=BASIC.initial,
        termination=BASIC.termination,
        includes=(BASIC,),
    )
    await topology.run(root, persistent=True)
    one_run = replay(root, level="2")
    if one_run.mismatches:
        return _REPLAY_ROUNDTRIP.failed(
            f"Level 2 (which SHIPS, not deferred) had {len(one_run.mismatches)} mismatch(es): "
            f"first at seq {one_run.mismatches[0].seq}"
        )
    await topology.resume(root, Initial(outside_counts, CountReached(n=0)))
    two_runs = replay(root, level="2")
    if two_runs.mismatches or two_runs.decisions_verified != one_run.decisions_verified + 1:
        return _REPLAY_ROUNDTRIP.failed(
            f"Level 2 on the record's two runs verified {two_runs.decisions_verified} decisions "
            f"with {len(two_runs.mismatches)} mismatch(es); the first run alone verified "
            f"{one_run.decisions_verified}"
        )
    if not _is_level_3b_deferred(root):
        return _REPLAY_ROUNDTRIP.failed("Level 3(b) unexpectedly did not defer")
    return _REPLAY_ROUNDTRIP.deferred(
        f"Level 2 PASSED ({one_run.decisions_verified} decisions verified, on one run and on two); "
        f"Level 3(b) byte-identity deferred (spec amendment A1.1)"
    )


def _is_level_3b_deferred(root: Path) -> bool:
    try:
        replay(root, level="3b")
    except NotImplementedError:
        return True
    return False


async def check_7_export_boundary(root: Path) -> CheckResult:
    inner_run = topology_producer(
        BASIC,
        (Export(CountReached, OuterTick, lambda count: OuterTick(n=count.n)),),
        record_root=Path,
    )
    outer = Topology(
        producers=(inner_run,),
        initial=(Initial(inner_run, str(root.parent / "c7-inner")),),
        termination=quiescence(),
    )
    frames = await recorded_frames(outer, root)
    crossed = frames_of_kind(frames, OuterTick.__name__)
    if not crossed or frames_of_kind(frames, CountReached.__name__):
        return _EXPORT_BOUNDARY.failed("boundary leaked or dropped mapped kinds")
    return _EXPORT_BOUNDARY.passed("only mapped kinds crossed; inner kinds did not")


def _is_over_budget(_context: object) -> bool:
    time.sleep(_OVER_BUDGET_S)
    return False


def _finalise_on_quarantine(context: TermContext) -> Decision:
    has_quarantined = context.counts(PREDICATE_QUARANTINED) >= 1
    return Decision.FINALISE_RUN if has_quarantined else Decision.CONTINUE


async def check_8_quarantine(root: Path) -> CheckResult:
    never_started: Producer[None, CountReached] = Producer(_counter, (CountReached,), key="noop")
    slow: Trigger[CountReached, None] = Trigger(
        on=CountReached,
        start=never_started,
        when=Predicate(_is_over_budget),
        input=lambda context: None,
        policy=PerEvent(),
    )
    topology = Topology(
        producers=(COUNTER, never_started),
        triggers=(slow,),
        initial=(Initial(COUNTER, None),),
        termination=TerminationPolicy("escalate_on_quarantine", _finalise_on_quarantine),
    )
    frames = await recorded_frames(topology, root)
    quarantines = frames_of_kind(frames, PREDICATE_QUARANTINED)
    matches = frames_of_kind(frames, TERMINATION_MATCHED)
    is_quarantined = (
        bool(quarantines)
        and quarantines[0]["payload"]["reason"] == "budget"
        and quarantines[0]["payload"]["k"] == 3
    )
    is_escalated = bool(quarantines and matches) and matches[0]["seq"] > quarantines[0]["seq"]
    if not is_quarantined or not is_escalated:
        return _QUARANTINE.failed(f"quarantine_ok={is_quarantined} escalated={is_escalated}")
    return _QUARANTINE.passed(
        "over-budget predicate quarantined after k=3; TerminationPolicy escalated on it"
    )


async def check_9_determinism(root: Path) -> CheckResult:
    await BASIC.run(root)
    second_root = root.parent / "c9-b"
    await BASIC.run(second_root)
    is_replay_stable = replay(root, level="1").counts == replay(root, level="1").counts
    if not is_replay_stable or first_divergence(root, second_root) is not None:
        return _DETERMINISM.failed("replay or D-8 equivalence broken")
    return _DETERMINISM.passed("replay stable; two runs D-8-equivalent")
```

### Content assertions

- `sh -c '! grep -nE "CheckResult\(|inp\b|: Any\b" src/substrate_testing/conformance/run_checks.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_testing/conformance/run_checks.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 src/substrate_testing/conformance/run_checks.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_testing/conformance/run_checks.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_testing` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_testing/conformance tests/producer/test_composition.py tests/test_structure.py` returns 0

## observation contract

`uv run --locked --extra dev --python 3.12 substrate conformance --no-perf` exits 0 and prints checks 1 to 9 as before: 1 to 5 and 7 to 9 `PASS`, 6 `DEFERRED (spec-amended A1.1)`, with `Level 2 PASSED (1 decisions verified, on one run and on two)`.

## rules

- 12: the runs, the kinds and the firings of a record are read by one function each, and the body that doubles a count is written once. Checks 11 and 2 both had it.
- 14: each check builds, runs and judges, and returns a bad case first.
- 16: the input of a Producer is a Struct. `FailReason` was declared and not used.
- 17: no name is cut short.

## done criteria

No verdict of the module writes a number or a name, and no Producer takes `Any`.

## notes

Build correction (E5, 2026-12-20): check 1 keeps the existing dictionary-field comparison, which accepts extra fields, and its defaults for a missing error or a false-valued resolved input. The firing lookup keeps its `get` of `trigger_id`. Check 8 keeps the existing short-circuit order, so it does not read `k` when the reason is not `budget`. These preserve the checks and their failure details rather than tightening them.

The Producer that yields what it does not declare keeps `Any` as its output type, because the type checker would refuse it otherwise, and refusing it at run time is what check 4 asks.

`recorded_frames`, `frames_of_kind` and `DOUBLER` are public because `record_checks.py` uses them in card 1124. The form gives the folder no `utils.py`, and `record_checks.py` takes the shared topology from this module already.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.

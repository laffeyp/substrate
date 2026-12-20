---
id: 116
status: superseded
phase: 5
pass_kind: architecture
---

# Sprint 116 — the checks of a record are built from shared parts

Superseded under E5 on 2026-12-20 by cards 1124 and 1125 after two build stops. Do not execute this card. `DECK-recut-116.md` records the recut and review.

## scope

`src/substrate_testing/conformance/record_checks.py`, checks 10 to 17, says each check's number and name once and uses the shared reads of card 115. `performance.py`, which measures for check 15, holds no `Any` by itself and no name cut short.

## prerequisites

- 112 (moves both modules)
- 114 (writes `Check`)
- 115 (writes `recorded_frames`, `frames_of_kind` and `DOUBLER`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_testing/conformance/record_checks.py`, as card 112 leaves it
- `src/substrate_testing/conformance/performance.py`, as card 112 leaves it
- `src/substrate_testing/conformance/run_checks.py`, as card 115 leaves it
- `tests/substrate_testing/conformance/test_performance.py`

## signal contract

### Emits

- none; the checks read what their runs record

### Consumes

- the files under `context_files`

### Invariants

- Each check runs the same topology, asks the same things of its record, and gives the same status, name and detail.
- The eight functions keep their names and take the root of a record.
- `measure_append_rate(root, burst=…)` returns the rate and the number of events, and runs the same reference topology.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_testing/conformance/record_checks.py`
- `src/substrate_testing/conformance/performance.py`

### Edits

**`record_checks.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Holds conformance checks 10 to 17, from the lock on a record to a failed input build."""

from __future__ import annotations

import time
from collections.abc import AsyncIterator
from pathlib import Path

from substrate.event.kinds import INPUT_BUILD_FAILED, PRODUCER_COMPLETED, PRODUCER_STARTED
from substrate.exceptions import BusLockedError, ProducerNotFoundError
from substrate.producer.producer import Producer
from substrate.record import locking
from substrate.record.projections.divergence import first_divergence
from substrate.record.projections.provenance import trace_ancestry, view_at
from substrate.record.record_reader import hot_segment, read_record
from substrate.record.replay import replay
from substrate.termination.policy import quiescence
from substrate.termination.recipes import threshold_count
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Ctx, PerEvent, Trigger
from substrate.view.standard import kind_count

from .performance import measure_append_rate
from .result import Check, CheckResult
from .run_checks import (
    BASIC,
    COUNTER,
    DOUBLER,
    CountReached,
    frames_of_kind,
    recorded_frames,
)

PERFORMANCE_FLOOR = Check(15, "Performance floor (N-PERF-1)")
_LOCKING = Check(10, "Persistent-bus locking")
_PROVENANCE = Check(11, "Provenance closure")
_VIEW_AT = Check(12, "View-at fidelity")
_DIVERGENCE = Check(13, "Divergence localization")
_DIAGNOSTIC_INVARIANCE = Check(14, "Diagnostic invariance")
_TORN_TAIL = Check(16, "Torn-tail recovery")
_INPUT_BUILD_FAILED = Check(17, "InputBuildFailed visibility")

_FLOOR_PER_SECOND = 40_000
_TORN_BYTES = 5


async def check_10_locking(root: Path) -> CheckResult:
    locked_root = root.parent / "c10-persist"
    lock = locking.acquire_lock(locked_root, start_time=time.time())
    try:
        await BASIC.run(locked_root, persistent=True)
    except BusLockedError:
        return _LOCKING.passed("second runtime failed fast (BusLockedError)")
    finally:
        locking.release_lock(lock)
    return _LOCKING.failed("second runtime did not fail fast")


async def check_11_provenance(root: Path) -> CheckResult:
    cascade: Trigger[CountReached, CountReached] = Trigger(
        on=CountReached,
        start=DOUBLER,
        input=lambda context: context.event,
        policy=PerEvent(),
    )
    topology = Topology(
        producers=(COUNTER, DOUBLER),
        triggers=(cascade,),
        initial=(Initial(COUNTER, None),),
        termination=quiescence(),
    )
    started = frames_of_kind(await recorded_frames(topology, root), PRODUCER_STARTED)
    instances = [frame["payload"]["producer"]["instance"] for frame in started]
    try:
        untraced = next((name for name in instances if not _begins_with_the_run(root, name)), None)
    except ProducerNotFoundError as error:
        return _PROVENANCE.failed(f"dangling producer: {error}")
    if untraced is not None:
        return _PROVENANCE.failed(f"{untraced} does not trace to RunStarted")
    return _PROVENANCE.passed(f"all {len(started)} producers trace to RunStarted")


def _begins_with_the_run(root: Path, instance: str) -> bool:
    return trace_ancestry(root, instance)[-1].cause == "RunStarted"


async def check_12_view_at(root: Path) -> CheckResult:
    frames = await recorded_frames(BASIC, root)
    second_count = frames_of_kind(frames, CountReached.__name__)[1]
    counts = kind_count(CountReached)
    at_second = view_at(root, second_count["seq"], counts)
    at_last = view_at(root, frames[-1]["seq"], counts)
    if (at_second, at_last) != (2, 3):
        return _VIEW_AT.failed(f"view_at(2)={at_second} view_at(last)={at_last}")
    return _VIEW_AT.passed("view_at folds match observed counts")


async def _given_counts(values: list[int]) -> AsyncIterator[CountReached]:
    for n in values:
        yield CountReached(n=n)


def _counting(values: list[int]) -> Topology:
    given_counts: Producer[list[int], CountReached] = Producer(_given_counts, (CountReached,))
    return Topology(
        producers=(given_counts,),
        initial=(Initial(given_counts, values),),
        termination=threshold_count(PRODUCER_COMPLETED, 1),
    )


async def check_13_divergence(root: Path) -> CheckResult:
    perturbed_root = root.parent / "c13-b"
    await _counting([1, 2, 3]).run(root)
    await _counting([1, 2, 99]).run(perturbed_root)
    divergence = first_divergence(root, perturbed_root)
    if divergence is None or divergence.hash_a == divergence.hash_b:
        return _DIVERGENCE.failed("perturbed decision not localized")
    return _DIVERGENCE.passed(f"localized at index {divergence.index} (seq {divergence.seq})")


async def check_14_diagnostic_invariance(root: Path) -> CheckResult:
    diagnosed_root = root.parent / "c14-on"
    await BASIC.run(root)
    await BASIC.run(diagnosed_root, diagnostics=True)
    if first_divergence(root, diagnosed_root) is not None:
        return _DIAGNOSTIC_INVARIANCE.failed("diagnostics perturbed the bus")
    return _DIAGNOSTIC_INVARIANCE.passed("bus D-8-identical with diagnostics on/off")


async def check_15_perf(root: Path) -> CheckResult:
    rate, appended = await measure_append_rate(root)
    if rate < _FLOOR_PER_SECOND:
        return PERFORMANCE_FLOOR.failed(
            f"{rate:,.0f} appends/sec < floor {_FLOOR_PER_SECOND:,} on this hardware "
            f"(n={appended}) — measured, not fudged"
        )
    return PERFORMANCE_FLOOR.passed(
        f"{rate:,.0f} appends/sec (n={appended}, floor {_FLOOR_PER_SECOND:,})"
    )


def _tear_the_tail(root: Path) -> int:
    hot = hot_segment(root)
    if hot is None:
        raise FileNotFoundError(f"the record at {root} has no segment")
    recorded = hot.read_bytes()
    hot.write_bytes(recorded[:-_TORN_BYTES])
    return len(recorded.splitlines()) - 1


async def check_16_torn_tail(root: Path) -> CheckResult:
    await BASIC.run(root)
    complete = _tear_the_tail(root)
    recovered = list(read_record(root))
    replayed = replay(recovered, level="1").frame_count
    mismatches = replay(recovered, level="2").mismatches
    if not len(recovered) == complete == replayed or mismatches:
        return _TORN_TAIL.failed("did not recover to last complete frame / replay failed")
    return _TORN_TAIL.passed(
        f"recovered to last complete frame ({len(recovered)}); replay Levels 1+2 succeed"
    )


async def _one_count(_input: object) -> AsyncIterator[CountReached]:
    yield CountReached(n=1)


def _refuse_to_build(_context: Ctx[CountReached]) -> None:
    raise ValueError("input builder boom")


async def check_17_input_build_failed(root: Path) -> CheckResult:
    first: Producer[None, CountReached] = Producer(_one_count, (CountReached,), key="a")
    never_started: Producer[None, CountReached] = Producer(_one_count, (CountReached,), key="c")
    build_fails: Trigger[CountReached, None] = Trigger(
        on=CountReached, start=never_started, input=_refuse_to_build, policy=PerEvent()
    )
    topology = Topology(
        producers=(first, never_started),
        triggers=(build_fails,),
        initial=(Initial(first, None),),
        termination=quiescence(),
    )
    frames = await recorded_frames(topology, root)
    failed = [
        frame["payload"].get("trigger_id") for frame in frames_of_kind(frames, INPUT_BUILD_FAILED)
    ]
    started = [
        frame["payload"]["producer"]["kind"] for frame in frames_of_kind(frames, PRODUCER_STARTED)
    ]
    if build_fails.id not in failed or never_started.kind in started:
        return _INPUT_BUILD_FAILED.failed("InputBuildFailed not recorded or Producer started")
    return _INPUT_BUILD_FAILED.passed("input_builder raise -> sequenced event; no Producer started")
```

**`performance.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Measures how many events per second a run of the reference topology appends, for check 15."""

from __future__ import annotations

import time
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from msgspec import defstruct

from substrate.event.kinds import PRODUCER_COMPLETED
from substrate.predicate.predicate import Predicate
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.record.record_writer import NoFsync
from substrate.termination.recipes import threshold_count
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Trigger
from substrate.view.standard import kind_count

_BURST = 20_000
_ADMISSION = 4096
_KINDS = 10
_TRIGGERS_PER_KIND = 5
_BEAT_TYPES = tuple(defstruct(f"Beat{i}", [("n", int)], frozen=True) for i in range(_KINDS))


def _never(number: int) -> Predicate[object]:
    def never(_context: object) -> bool:
        return False

    never.__name__ = f"never{number}"
    return Predicate(never)


def _reference_topology(burst: int) -> Topology:
    async def beater(_input: object) -> AsyncIterator[Any]:
        for n in range(burst):
            yield _BEAT_TYPES[n % _KINDS](n=n)

    beat_producer: Producer[None, Any] = Producer(beater, _BEAT_TYPES, deterministic=True)
    return Topology(
        producers=(beat_producer,),
        views=tuple(kind_count(beat_type) for beat_type in _BEAT_TYPES),
        triggers=tuple(
            Trigger(
                on=beat_type,
                start=beat_producer,
                when=_never(number),
                input=lambda context: None,
            )
            for beat_type in _BEAT_TYPES
            for number in range(_TRIGGERS_PER_KIND)
        ),
        initial=(Initial(beat_producer, None),),
        termination=threshold_count(PRODUCER_COMPLETED, 1),
    )


async def measure_append_rate(root: Path, *, burst: int = _BURST) -> tuple[float, int]:
    topology = _reference_topology(burst)
    started = time.perf_counter()
    await topology.run(root, fsync=NoFsync(), admission=_ADMISSION)
    elapsed = time.perf_counter() - started
    appended = sum(1 for _ in read_record(root))
    return appended / elapsed, appended
```

### Content assertions

- `sh -c '! grep -nE "CheckResult\(|Status\." src/substrate_testing/conformance/record_checks.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_testing/conformance` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 src/substrate_testing/conformance/record_checks.py src/substrate_testing/conformance/performance.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_testing/conformance` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_testing` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_testing/conformance tests/test_structure.py` returns 0

## observation contract

`uv run --locked --extra dev --python 3.12 substrate conformance --no-perf` exits 0, and checks 10 to 14, 16 and 17 print `PASS`. `tests/substrate_testing/conformance/test_conformance.py` runs check 15 and reads a measured rate from its detail.

## rules

- 12: `hot_segment` finds the open segment, where check 16 looked for it by a pattern of its own; the body that doubles is check 2's.
- 14: the torn tail is made by one function, and the question whether an instance begins with the run is asked by another.
- 16: the floor and its check have one home, which card 117 reads.

## done criteria

No verdict of the module writes a number or a name, and no Producer takes `Any`.

## notes

Build correction (E5, 2026-12-20): check 17 keeps the original `get` of `trigger_id`, so an input-build failure without that field does not raise. The collected values are lists, preserving the original equality tests without adding a hashability requirement.

Check 11's Producer starts itself for each count it emits, and stops when the doubled number is too large to record. It did before: the record of either form holds 158 started Producers.

The clock cannot give an elapsed time of zero for a run that writes to a disk, so the branch for it is gone.

The seqs of a record have no hole and rise, so the last frame has the highest one, which check 12 worked out by `max`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

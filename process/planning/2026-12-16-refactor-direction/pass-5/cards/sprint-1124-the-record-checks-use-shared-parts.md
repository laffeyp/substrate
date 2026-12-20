---
id: 1124
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1124 — the record checks use shared parts

## scope

Finish `src/substrate_testing/conformance/record_checks.py` alone. Checks 10–17 use the existing `Check` and the shared parts of corrected 115. Each retains its topology, conditions, verdict and detail. The torn-tail command returns no count; the original physical lines supply the independent expected count before the command runs.

## prerequisites

- 112, 114, 115, corrected and built. This replaces the record-check half of 116; do not build 116.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_testing/conformance/record_checks.py`
- `src/substrate_testing/conformance/run_checks.py`
- `src/substrate_testing/conformance/result.py`
- `src/substrate/record/record_reader.py`, `hot_segment` and `read_record`
- `tests/substrate_testing/conformance/test_conformance.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- The files under `context_files`.

### Invariants

- All eight public check names and signatures stay. All status, name and detail strings stay.
- Check 11 retains the self-triggered doubling cascade. Check 13 retains `[1, 2, 3]` versus `[1, 2, 99]`. Check 15 retains the 40,000 floor.
- Check 16 removes five bytes from the final frame, expects all earlier frames, and checks replay levels 1 and 2. Check 17 retains missing-field `get` and list membership, with no hashability requirement.
- No test changes or disappears. No committed run record changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_testing/conformance/record_checks.py`

### Edits

The baseline is the file at `76ec9492`, after corrected 115. Card 112 moved it and changed imports; 114 and 115 supply its dependencies without editing this file. Its imports currently include `from typing import Any`, `from .result import CheckResult, Status` and `from .run_checks import BASIC, COUNTER, CountReached`. Its check functions begin at lines 30, 49, 84, 100, 129, 140, 158 and 185. Replace the module with the following complete text, preserving its header. This is the record module of corrected 116 with command/query separation at check 16 and the original performance comparison retained.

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
    at_last = view_at(root, max(frame["seq"] for frame in frames), counts)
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
    if not rate >= _FLOOR_PER_SECOND:
        return PERFORMANCE_FLOOR.failed(
            f"{rate:,.0f} appends/sec < floor {_FLOOR_PER_SECOND:,} on this hardware "
            f"(n={appended}) — measured, not fudged"
        )
    return PERFORMANCE_FLOOR.passed(
        f"{rate:,.0f} appends/sec (n={appended}, floor {_FLOOR_PER_SECOND:,})"
    )


def _tear_the_tail(segment: Path, lines: list[bytes]) -> None:
    torn = b"".join(lines[:-1]) + lines[-1][:-_TORN_BYTES]
    segment.write_bytes(torn)


async def check_16_torn_tail(root: Path) -> CheckResult:
    await BASIC.run(root)
    hot = hot_segment(root)
    if hot is None:
        raise FileNotFoundError(f"the record at {root} has no segment")
    lines = hot.read_bytes().splitlines(keepends=True)
    complete = len(lines) - 1
    _tear_the_tail(hot, lines)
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

### Content assertions

Each exits 0:

- `sh -c '! grep -nE "CheckResult\(|Status\." src/substrate_testing/conformance/record_checks.py'`
- `grep -Fq 'def _tear_the_tail(segment: Path, lines: list[bytes]) -> None:' src/substrate_testing/conformance/record_checks.py`
- `grep -Fq 'lines = hot.read_bytes().splitlines(keepends=True)' src/substrate_testing/conformance/record_checks.py`
- `grep -Fq 'complete = len(lines) - 1' src/substrate_testing/conformance/record_checks.py`
- `grep -Fq 'frame["payload"].get("trigger_id")' src/substrate_testing/conformance/record_checks.py`

### Command exit codes

All return 0, from the substrate repository root:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_testing/conformance/record_checks.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_testing/conformance/record_checks.py`
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 src/substrate_testing/conformance/record_checks.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_testing`
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_testing/conformance tests/test_structure.py`

## observation contract

Run `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`; it returns 0. Checks 10–14, 16 and 17 print `PASS`. The conformance tests above also run check 15 and require its measured-rate detail. No timing bound changes.

## rules

- 12: use existing `Check`, `DOUBLER`, `recorded_frames`, `frames_of_kind`, `hot_segment`, `read_record`, projection functions and `replay`. No substitute record parser or result class.
- 14: `_tear_the_tail` only changes the file. The caller reads the original physical lines and calculates their count before that command. The expected count remains independent of `read_record`, which the check tests.
- 15: corrected 114 supplies an ordinary `Check` with a visible constructor and read-only properties. No class is added.
- 19: lock release remains in `finally`; provenance catches only `ProducerNotFoundError`.

## done criteria

Every verdict uses its check's single name and number, the torn-tail mutation returns `None`, and the checks and observation pass.

## notes

Review correction, 2026-12-20: the expected count comes from the original raw bytes, as in the source before this card, rather than from `read_record`. Otherwise a reader that omitted the same complete frame before and after damage could pass. The command receives those lines and performs the original truncation expression, returning no value.

The original maximum-seq query and `not rate >= floor` preserve the original conditions, including a non-comparable rate such as NaN failing the floor. Keep corrected 116's `get` and lists in check 17. Do not simplify them to subscripting or sets. Commit through `git -c core.hooksPath=.githooks commit -m "pass 5, card 1124: the record checks use shared parts"`; never skip the hook. No BLACKBOARD, source outside the listed file, or test edits.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context names existing parts and the source baseline.
- [x] Signal contract is none — behavior-preserving.
- [x] Assertions and commands are runnable and require exit 0.
- [x] Observation contract retains 116's check.
- [x] One source module; no test removed.

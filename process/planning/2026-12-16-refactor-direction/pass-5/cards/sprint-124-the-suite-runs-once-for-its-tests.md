---
id: 124
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 124 — the conformance suite runs once for the tests of its report

## scope

`tests/substrate_testing/conformance/test_conformance.py` runs the suite without its probe once, and each test asks one thing of that report. Every import stands at the top, and `monkeypatch` puts the replaced `replay` back.

## prerequisites

- 112 (moves the file)
- 115, 1124, 1125, 117 (the modules under test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_testing/conformance/test_conformance.py`, as card 112 leaves it
- `src/substrate_testing/conformance/run_checks.py`, as card 115 leaves it
- `src/substrate_testing/conformance/report.py`, as card 117 leaves it

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the file stays.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_testing/conformance/test_conformance.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the conformance suite: the status of its checks, a replay mismatch, and its totals."""

import asyncio

import pytest

from substrate.record.replay import HashMismatch, ReplayResult
from substrate_testing.conformance import run_checks, run_conformance
from substrate_testing.conformance.result import Status

pytestmark = pytest.mark.timeout(60)


@pytest.fixture(scope="module")
def report():
    return asyncio.run(run_conformance(include_perf=False))


def _result(report, number):
    return next(result for result in report.results if result.number == number)


def test_the_seventeen_checks_run_in_order_and_none_fails(report):
    assert [result.number for result in report.results] == list(range(1, 18))
    assert [result for result in report.results if result.status is Status.FAIL] == []


def test_the_replay_of_bytes_is_deferred_and_level_2_is_said_to_pass(report):
    replay_check = _result(report, 6)

    assert replay_check.status is Status.DEFERRED
    assert "Level 2 PASSED" in replay_check.detail
    assert "Level 3(b)" in replay_check.detail


def test_the_probe_that_is_left_out_is_skipped_and_not_deferred(report):
    assert _result(report, 15).status is Status.SKIPPED


def test_a_report_without_a_failure_counts_what_is_no_pass(report):
    assert report.all_non_failing
    assert (report.passed, report.failed, report.deferred, report.skipped) == (15, 0, 1, 1)


async def test_a_mismatch_at_level_2_is_a_failure_and_not_a_deferral(tmp_path, monkeypatch):
    mismatch = HashMismatch(seq=3, trigger_id="t", recorded="sha256:a", recomputed="sha256:b")
    mismatched = ReplayResult(
        level="2",
        frame_count=1,
        counts={},
        complete=True,
        decisions_verified=1,
        mismatches=(mismatch,),
    )
    monkeypatch.setattr(run_checks, "replay", lambda record, level: mismatched)

    result = await run_checks.check_6_replay_roundtrip(tmp_path / "record")

    assert result.status is Status.FAIL
    assert "Level 2" in result.detail
    assert "first at seq 3" in result.detail


@pytest.mark.timeout(120)
async def test_the_probe_reports_the_rate_it_measured():
    measured = _result(await run_conformance(include_perf=True), 15)

    assert measured.status in (Status.PASS, Status.FAIL)
    assert "appends/sec" in measured.detail
```

### Content assertions

- `sh -c '! grep -nE "^ +(import|from) |try:" tests/substrate_testing/conformance/test_conformance.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_testing/conformance` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_testing` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_testing/conformance` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_testing/conformance` returns 0

## observation contract

None; the tests are the check. They run the seventeen checks.

## rules

- 12: `monkeypatch` does what a `try` and a `finally` did by hand.
- 21: each test asks one thing, and the suite of 1.5 seconds runs once where it ran four times.

## done criteria

Six tests stand for the seven, and no assertion is lost.

## notes

The two old tests of check 6 and check 15 that asked `is not PASS` and `is not DEFERRED` beside `is DEFERRED` and `is SKIPPED` are each one assertion, because a status is one member of its `Enum`. The totals were asked as a sum and three bounds, and are compared whole.

`test_performance.py` does not change. It names the variable that turns the floor on, and breaks no code.

A mismatch of a hash cannot come from a run that works, so `replay` is replaced for that one test.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

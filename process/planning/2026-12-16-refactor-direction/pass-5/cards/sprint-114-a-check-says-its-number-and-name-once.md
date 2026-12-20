---
id: 114
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 114 — a conformance check says its number and its name once

## scope

`src/substrate_testing/conformance/result.py` gains `Check`, the number and the name of one check, which makes the `CheckResult` of each of the four verdicts. Cards 115, 1124 and 117 move the checks over to it.

## prerequisites

- 112 (moves the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_testing/conformance/result.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Status`, `CheckResult` and `ConformanceReport` do not change.

## artifact contract

### Files created

- `tests/substrate_testing/conformance/test_result.py`

### Files modified

- `src/substrate_testing/conformance/result.py`

### Edits

Line numbers are those of `src/substrate/conformance/result.py` at `de6c351f`.

**`result.py`**, lines 3–8. Old:

```python
"""Defines the result of one conformance check, its status, and the report of a whole run."""

from __future__ import annotations

import enum
from dataclasses import dataclass
```

New:

```python
"""Defines a conformance check's name and number, its result, and the report of a whole run."""

from __future__ import annotations

import enum
from dataclasses import dataclass
```

**`result.py`**, lines 23–26. Old:

```python
    detail: str


@dataclass(frozen=True)
class ConformanceReport:
```

New:

```python
    detail: str


class Check:
    def __init__(self, number: int, name: str) -> None:
        self._number = number
        self._name = name

    @property
    def number(self) -> int:
        return self._number

    @property
    def name(self) -> str:
        return self._name

    def passed(self, detail: str) -> CheckResult:
        return CheckResult(self.number, self.name, Status.PASS, detail)

    def failed(self, detail: str) -> CheckResult:
        return CheckResult(self.number, self.name, Status.FAIL, detail)

    def deferred(self, detail: str) -> CheckResult:
        return CheckResult(self.number, self.name, Status.DEFERRED, detail)

    def skipped(self, detail: str) -> CheckResult:
        return CheckResult(self.number, self.name, Status.SKIPPED, detail)


@dataclass(frozen=True)
class ConformanceReport:
```

**`tests/substrate_testing/conformance/test_result.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the verdicts a conformance check gives, and the totals of a report."""

import pytest

from substrate_testing.conformance.result import Check, CheckResult, ConformanceReport, Status

_LOCKING = Check(10, "Persistent-bus locking")


@pytest.mark.parametrize(
    ("verdict", "status"),
    [
        (_LOCKING.passed, Status.PASS),
        (_LOCKING.failed, Status.FAIL),
        (_LOCKING.deferred, Status.DEFERRED),
        (_LOCKING.skipped, Status.SKIPPED),
    ],
)
def test_a_verdict_bears_the_number_and_the_name_of_its_check(verdict, status):
    assert verdict("why") == CheckResult(10, "Persistent-bus locking", status, "why")


def test_a_report_counts_each_status():
    report = ConformanceReport(
        (_LOCKING.passed(""), _LOCKING.passed(""), _LOCKING.deferred(""), _LOCKING.skipped(""))
    )

    totals = (report.passed, report.failed, report.deferred, report.skipped)
    assert totals == (2, 0, 1, 1)


def test_only_a_failed_check_makes_a_report_fail():
    without_failure = ConformanceReport((_LOCKING.deferred(""), _LOCKING.skipped("")))
    with_failure = ConformanceReport((_LOCKING.passed(""), _LOCKING.failed("")))

    assert without_failure.all_non_failing
    assert not with_failure.all_non_failing
```

### Content assertions

- `grep -q "^class Check:$" src/substrate_testing/conformance/result.py`
- `grep -q "def __init__(self, number: int, name: str) -> None:" src/substrate_testing/conformance/result.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_testing/conformance/result.py tests/substrate_testing/conformance/test_result.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,PT011 src/substrate_testing/conformance/result.py tests/substrate_testing/conformance/test_result.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_testing/conformance/result.py tests/substrate_testing/conformance/test_result.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_testing/conformance/result.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_testing/conformance/test_result.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 15: the class shows its constructor; its number and name are read-only properties.
- 16: the number and the name of a check have one home. Today each stands in two to five calls.

## done criteria

A check can give any verdict without writing its number or its name again.

## notes

Build correction (E5, 2026-12-20): `Check` has an explicit constructor under rule 15. Cards 115–117 construct it, read its named fields and call its verdict methods; none uses tuple operations. The constructor and read-only properties replace the earlier card's generated `NamedTuple` constructor.

The two `@dataclass` classes of the module stay. The plan takes the annotations out of both repositories after pass 6, and passes 4 to 6 write no new one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its test, one concept.

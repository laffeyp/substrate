---
id: 117
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 117 — the report reads the name of the skipped check

## scope

`src/substrate_testing/conformance/report.py` runs one check in one function and takes the number and the name of the skipped check from `record_checks.py`. `src/substrate_command_line/conformance.py` takes the same number from there, in place of a second `15`.

## prerequisites

- 113 (moves the command)
- 1124, 1125 (replace 116; 1124 writes `PERFORMANCE_FLOOR`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_testing/conformance/report.py`, as card 112 leaves it
- `src/substrate_testing/conformance/record_checks.py`, as card 1124 leaves it
- `src/substrate_command_line/conformance.py`, as cards 112 and 113 leave it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The seventeen checks run in the same order, each in a folder `check-NN`.
- A check that raises is a failed check, with the name of its function and `check raised: …` as its detail.
- `substrate conformance`, with and without `--no-perf`, prints the same text and exits with the same code.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_testing/conformance/report.py`
- `src/substrate_command_line/conformance.py`

### Edits

Line numbers are those of the files at `de6c351f`.

**`report.py`**, lines 5–22. Old:

```python
from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Awaitable, Callable

from .record_checks import (
    check_10_locking,
    check_11_provenance,
    check_12_view_at,
    check_13_divergence,
    check_14_diagnostic_invariance,
    check_15_perf,
    check_16_torn_tail,
    check_17_input_build_failed,
)
from .result import CheckResult, ConformanceReport, Status
from .run_checks import (
```

New:

```python
from __future__ import annotations

import tempfile
from collections.abc import Awaitable, Callable
from pathlib import Path

from .record_checks import (
    PERFORMANCE_FLOOR,
    check_10_locking,
    check_11_provenance,
    check_12_view_at,
    check_13_divergence,
    check_14_diagnostic_invariance,
    check_15_perf,
    check_16_torn_tail,
    check_17_input_build_failed,
)
from .result import Check, CheckResult, ConformanceReport
from .run_checks import (
```

**`report.py`**, lines 33–35. Old:

```python


_CHECKS: tuple[Callable[[Path], Awaitable[CheckResult]], ...] = (
```

New:

```python

_CHECKS: tuple[Callable[[Path], Awaitable[CheckResult]], ...] = (
```

**`report.py`**, lines 56–79, the function `run_conformance`. New:

```python
async def run_conformance(*, include_perf: bool = True) -> ConformanceReport:
    results: list[CheckResult] = []
    with tempfile.TemporaryDirectory(prefix="substrate-conformance-") as folder:
        for number, check in enumerate(_CHECKS, start=1):
            if check is check_15_perf and not include_perf:
                results.append(_skipped_performance())
            else:
                results.append(await _result_of(number, check, Path(folder)))
    return ConformanceReport(results=tuple(results))


def _skipped_performance() -> CheckResult:
    return PERFORMANCE_FLOOR.skipped(
        "skipped on this invocation (--no-perf); the dedicated benchmark + the "
        "default `substrate conformance` measure it for real"
    )


async def _result_of(
    number: int, check: Callable[[Path], Awaitable[CheckResult]], folder: Path
) -> CheckResult:
    try:
        return await check(folder / f"check-{number:02d}")
    except Exception as error:  # noqa: BLE001 — a check raising is itself a FAIL, with the error
        name = getattr(check, "__name__", type(check).__name__)
        return Check(number, name).failed(f"check raised: {error!r}")
```

**`src/substrate_command_line/conformance.py`**, lines 12–17. Old:

```python
from substrate_testing.conformance.report import run_conformance
from substrate_testing.conformance.result import CheckResult, ConformanceReport, Status

from .utils import EXIT_FAILED, EXIT_OK, console

_PERFORMANCE_CHECK = 15
```

New:

```python
from substrate_testing.conformance.record_checks import PERFORMANCE_FLOOR
from substrate_testing.conformance.report import run_conformance
from substrate_testing.conformance.result import CheckResult, ConformanceReport, Status

from .utils import EXIT_FAILED, EXIT_OK, console
```

**`src/substrate_command_line/conformance.py`**, line 29. Old:

```python
    if result.status is not Status.PASS or result.number == _PERFORMANCE_CHECK:
```

New:

```python
    if result.status is not Status.PASS or result.number == PERFORMANCE_FLOOR.number:
```

### Content assertions

- `sh -c '! grep -nE "\b15\b" src/substrate_testing/conformance/report.py src/substrate_command_line/conformance.py | grep -v "check 15"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_testing/conformance/report.py src/substrate_command_line/conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 src/substrate_testing/conformance` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_testing/conformance/report.py src/substrate_command_line/conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_testing src/substrate_command_line` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_testing/conformance tests/substrate_command_line/test_command_line.py tests/test_structure.py` returns 0

## observation contract

`uv run --locked --extra dev --python 3.12 substrate conformance --no-perf` exits 0, prints seventeen lines in order, and ends with `15 passed, 0 failed, 1 deferred, 1 skipped. No check FAILED.` and its two notes.

## rules

- 14: the loop chooses between a run and a skip, and one function does each.
- 16: the number 15 is written once, with the name of the check.
- 19: the broad catch is the boundary of a check, and the line says why.

## done criteria

The order of `_CHECKS` gives every other check its number, and check 15 has one name.

## notes

A check is declared as `Callable`, which the type checker does not give a `__name__`, so the report asks for it with a default.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

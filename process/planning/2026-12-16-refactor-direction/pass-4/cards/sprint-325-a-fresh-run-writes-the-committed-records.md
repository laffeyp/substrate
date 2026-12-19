---
id: 325
status: pending
phase: 4
pass_kind: functional
---

# Sprint 325 — a fresh run of every example writes its committed records

## scope

`tests/examples/test_committed_records.py` is created. It checks that each example that can be run has a committed `ci_mode.record`, and that fresh runs of its CI configuration match every record in its folder, event for event. `tests/examples/test_golden_master.py`, which did this for the old examples, is removed.

## prerequisites

- 014 (fixes what a `ci_configuration.py` offers)
- 119, 126, 133, 140, 166, 173, 180, 191, 199, 224, 230, 237, 244, 249, 256, 286, 291, 298 (the CI configurations and their records)
- 120, 127, 134, 141, 167, 174, 181, 192, 200, 226, 232, 239, 246, 251, 258, 287, 292, 299 (the `__main__.py` by which the test finds an example)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Cross-package"
- `tests/examples/test_golden_master.py`
- `src/substrate/testing_support/time_budget.py`
- `src/substrate/record/projections/divergence.py`

## signal contract

### Emits

- no tag of the vocabulary; the test reads records

### Consumes

- the files under `context_files`

### Invariants

- A record that no run writes, and a run whose record is not committed, both fail the test.

## artifact contract

### Files created

- `tests/examples/test_committed_records.py`

### Files modified

- `tests/examples/test_golden_master.py`, removed

### Edits

**`tests/examples/test_committed_records.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that every example has a committed record, and that a fresh run still writes it."""

from importlib import import_module
from pathlib import Path

import pytest

import examples
from substrate import all_divergences, read_record
from substrate.testing_support.time_budget import NO_BUDGET_US
from substrate.topology.runtime import BUDGET_US

EXAMPLES = Path(examples.__file__).parent
RUNNABLE = sorted(path.parent.name for path in EXAMPLES.glob("*/__main__.py"))


def _records(folder):
    return sorted(record.name for record in folder.glob("*.record"))


def _frames_at_the_usual_budget(record):
    frames = list(read_record(record))
    frames[0]["payload"]["config"]["budget_us"] = BUDGET_US
    return frames


@pytest.mark.parametrize("name", RUNNABLE)
def test_an_example_has_a_committed_record(name):
    assert "ci_mode.record" in _records(EXAMPLES / name / "records")


@pytest.mark.timeout(60)
@pytest.mark.parametrize("name", RUNNABLE)
async def test_a_fresh_run_writes_the_committed_records(name, tmp_path):
    configuration = import_module(f"examples.{name}.ci_configuration")

    for key, run in configuration.RUNS.items():
        await run(tmp_path / f"{key}.record", budget_us=NO_BUDGET_US)

    assert _records(tmp_path) == _records(configuration.RECORDS)
    for record in _records(tmp_path):
        fresh = _frames_at_the_usual_budget(tmp_path / record)
        committed = _frames_at_the_usual_budget(configuration.RECORDS / record)
        assert all_divergences(fresh, committed) == [], record
```

**`tests/examples/test_golden_master.py`**: `git rm` the file.

| Old test | Checked now in |
| --- | --- |
| `test_exactly_ten_examples_with_committed_records` | `test_an_example_has_a_committed_record`, for each example found |
| `test_fresh_ci_run_matches_committed_record` | `test_a_fresh_run_writes_the_committed_records` |

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 pytest tests/examples/test_committed_records.py --collect-only -q | grep -q "^36 tests collected"'`
- `sh -c '! test -e tests/examples/test_golden_master.py'`

### Command exit codes

- `git rm tests/examples/test_golden_master.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_committed_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_committed_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_committed_records.py` returns 0

## observation contract

### Input fixtures

- The 21 committed records of the 18 examples.

### Expected output

- 36 tests pass: two for each example.

## rules

- 12: uses `all_divergences`, the comparison of `scripts/diff_regenerated_records.py`; `NO_BUDGET_US`, which the tests of both repositories use; `BUDGET_US`, the default the committed records carry.
- 11: the test knows of an example only `RECORDS` and `RUNS`.
- 21: the test runs the example as the record script does, and reads the record.

## done criteria

An example whose code no longer writes its record fails the suite.

## notes

C12: the old file names paths that cards 347 to 358 remove.

The runs are given no time budget, so that a busy machine does not quarantine a Predicate. The budget is written into `RunStarted`, so both records are read with the usual one. `run_as_recorded` does this for the factory of a Topology, and an example offers a run.

The folder of an example is compared whole, so the record of an inner run is compared too. `code_evolution` runs its gate twice, which is why the limit is 60 seconds.

The examples are found by their `__main__.py`, so a new one is tested without a change here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

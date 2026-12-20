---
id: 288
status: pending
phase: 5
pass_kind: functional
---

# Sprint 288 — the tests of the harness ask for its extras by name

## scope

The tests that need `swebench` and `datasets` ask for them with `pytest.importorskip`, and everything else is imported at the top. The tests of the time limits read the limits from outside, where they read two private names.

## prerequisites

- 268 (changes `harness.py`)

## context_files

- `../standards/python-form.md`, rules 9 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/harness.py`, `research/swebench/predictions.py`
- `research/swebench/swebench_timeouts.json`
- `research/tests/swebench/test_assay_swebench_harness_binding.py`
- `research/tests/swebench/test_per_cell_timeout.py`

## signal contract

### Emits

- none — tests only

### Consumes

- the files under `context_files`

### Invariants

- The two tests that run the harness keep their marker, and are skipped without Docker, `swebench` or `datasets`. The test of the constants is skipped without `swebench`.
- Only the test of the gold patch loads the dataset. The test of the empty patch asks whether the three are there and needs no network, as today.
- Every assertion stays.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_assay_swebench_harness_binding.py`
- `research/tests/swebench/test_per_cell_timeout.py`

### Edits

1. **`research/tests/swebench/test_assay_swebench_harness_binding.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the SWE-bench harness binding against the installed package and live Docker runs."""

from __future__ import annotations

import shutil
from types import ModuleType

import pytest

from research.swebench.harness import grade_patch, run_swebench
from research.swebench.predictions import (
    DEFAULT_MODEL_NAME,
    make_prediction,
    read_resolved,
    verify_constants,
)

_ANCHOR_INSTANCE = "pallets__flask-4045"
_DATASET = "princeton-nlp/SWE-bench_Lite"


@pytest.fixture
def datasets() -> ModuleType:
    if shutil.which("docker") is None:
        pytest.skip("docker not on PATH — the harness runs each instance in Docker")
    pytest.importorskip("swebench", reason="the official harness is not installed")
    return pytest.importorskip("datasets", reason="needed to load the instance")


@pytest.fixture
def anchor(datasets: ModuleType) -> dict:
    rows = datasets.load_dataset(_DATASET, split="test")
    return next(row for row in rows if row["instance_id"] == _ANCHOR_INSTANCE)


def test_constants_verify_against_installed_swebench() -> None:
    pytest.importorskip("swebench", reason="the constants check needs the package installed")

    verify_constants()


@pytest.mark.swebench_harness
def test_gold_patch_grades_resolved(tmp_path, anchor) -> None:
    run_id = "harness-binding-gold"

    run_swebench(
        [make_prediction(_ANCHOR_INSTANCE, anchor["patch"])],
        dataset_name=_DATASET,
        run_id=run_id,
        instance_ids=[_ANCHOR_INSTANCE],
        report_dir=tmp_path,
        max_workers=1,
    )

    assert read_resolved(tmp_path, run_id, DEFAULT_MODEL_NAME, _ANCHOR_INSTANCE) is True, (
        f"gold patch on {_ANCHOR_INSTANCE} did NOT resolve — the binding drifted "
        f"(check docs/swebench/swebench-bridge-mapping.md against the installed swebench version)"
    )


@pytest.mark.swebench_harness
@pytest.mark.usefixtures("datasets")
def test_empty_patch_does_not_grade_resolved(tmp_path) -> None:
    resolved = grade_patch(_ANCHOR_INSTANCE, "", report_root=tmp_path, dataset_name=_DATASET)

    assert resolved is False, "empty patch grading True is a binding failure"
```

2. **`research/tests/swebench/test_per_cell_timeout.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the per-repository timeout table and its use in the confirmatory runner."""

from __future__ import annotations

import pytest

from research.swebench.harness import read_swebench_timeouts, timeout_for_instance

_ONE_HOUR = 60 * 60


@pytest.mark.parametrize(
    ("instance_id", "seconds"),
    [
        ("sympy__sympy-12345", 5400),
        ("django__django-98765", 2700),
        ("unknown__repo-1", _ONE_HOUR),
        ("no-owner-1", _ONE_HOUR),
    ],
)
def test_timeout_for_instance_reads_per_repo_from_table(instance_id, seconds):
    table = {"sympy/sympy": 5400, "django/django": 2700}

    assert timeout_for_instance(instance_id, table) == seconds


def test_default_when_table_missing_entry():
    assert timeout_for_instance("nonexistent__repo-99", {}) == _ONE_HOUR


def test_shipped_swebench_timeouts_table_parses():
    table = read_swebench_timeouts()

    assert table["sympy/sympy"] == timeout_for_instance("sympy__sympy-1")
    assert all(isinstance(repo, str) for repo in table)
    assert all(isinstance(seconds, int) and seconds > 0 for seconds in table.values())


def test_runner_wires_per_repo_timeout_via_budget_for_cell(research_root):
    runner = (research_root / "scripts" / "assay_swebench_confirmatory.py").read_text()

    assert "timeout_for_instance(" in runner
    assert "budget_for_cell=_budget_for_cell" in runner
    assert "min(" in runner and "RUN_TIMEOUT" in runner
```

### Content assertions

- `sh -c '! grep -nE "^ +(from|import) " research/tests/swebench/test_assay_swebench_harness_binding.py research/tests/swebench/test_per_cell_timeout.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

Named for the close, because it needs Docker, the network and the extra `swebench`: `SWEBENCH_HARNESS_ENABLE=1 uv run --locked --extra dev --extra swebench --python 3.12 pytest research/tests/swebench/test_assay_swebench_harness_binding.py`.

## observation contract

None here. The tests named for the close run the official harness.

## rules

- 9: pytest's own way to a package that may be missing is `importorskip`; the hand-made one imported inside functions.
- 21: the default limit is asserted as the hour it is.

## done criteria

The codes of the standard find nothing in `research/tests/swebench/`.

## notes

The last test reads the source of the confirmatory script, as `test_image_pull_events.py` does. The script imports `datasets` at its top, an extra that is not installed where the tests run, so it cannot be called here. Both tests stay. `test_image_pull_events.py` breaks no code and does not change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two tests of one module, one concept.

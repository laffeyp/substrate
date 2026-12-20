---
id: 234
status: pending
phase: 5
pass_kind: functional
---

# Sprint 234 — the cells tests write the files of a run in one place

## scope

`test_assay_cells.py` writes a cells file, its meta with a fingerprint and its sidecar three times by hand. One helper writes them. Its imports stand at the top, and the control of the two-arm report has a finished record.

## prerequisites

- 013 (changes the module's import), 229 (the module it tests), 230 (`finished_run`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_cells.py`, as card 013 leaves it
- `research/assay/cells.py`, as card 229 leaves it
- `research/tests/assay/case_results.py`, as card 233 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test goes, and no assertion goes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_cells.py`

### Edits

1. Old:

```python
import hashlib
import json
from pathlib import Path

import pytest

import msgspec

from research.assay.cells import (
    report_from_cells,
    suite_from_meta,
    write_report_file,
)
```

New:

```python
import json
from pathlib import Path

import msgspec
import pytest

from research.assay.cells import (
    caseresult_from_row,
    report_from_cells,
    suite_from_meta,
    write_report_file,
)
from research.assay.coding_problems import coding_problem_bank
from research.assay.preregistration import fingerprint
from research.tests.assay.case_results import finished_run
```

2. Old:

```python
def _write_swebench_fixture(tmp_path: Path, *, arm: str = "swebench_solver") -> Path:
```

New:

```python
def _write_run(cells: Path, configuration: dict, rows: list[dict], sidecar: list[dict]) -> Path:
    marks = {"config_fp": fingerprint(configuration), "run_id": "test-run"}
    cells.write_text("".join(json.dumps({**row, **marks}) + "\n" for row in rows))
    cells.with_suffix(".meta.json").write_text(json.dumps({**configuration, **marks}))
    if sidecar:
        cells.with_suffix(".cases.json").write_text(json.dumps(sidecar))
    return cells


def _write_swebench_fixture(tmp_path: Path, *, arm: str = "swebench_solver") -> Path:
```

3. Old:

```python
    fp = hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:12]
    meta = {"config_fp": fp, "run_id": "test-run", **cfg}
    cells = tmp_path / "swebench_cells.jsonl"
    rows = [
        {
            "arm": arm,
            "role": "full",
            "case_id": "pallets_1776_flask-4045",
            "trial": 0,
            "passed": True,
            "elapsed_ms": 1000,
            "config_fp": fp,
            "run_id": "test-run",
            "source": "run",
        },
        {
            "arm": arm,
            "role": "full",
            "case_id": "astropy_1776_astropy-12907",
            "trial": 0,
            "passed": False,
            "elapsed_ms": 2000,
            "config_fp": fp,
            "run_id": "test-run",
            "source": "run",
        },
    ]
    cells.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    (cells.with_suffix(".meta.json")).write_text(json.dumps(meta, indent=2, sort_keys=True))
    sidecar = [
```

New:

```python
    rows = [
        {
            "arm": arm,
            "role": "full",
            "case_id": "pallets_1776_flask-4045",
            "trial": 0,
            "passed": True,
            "elapsed_ms": 1000,
            "source": "run",
        },
        {
            "arm": arm,
            "role": "full",
            "case_id": "astropy_1776_astropy-12907",
            "trial": 0,
            "passed": False,
            "elapsed_ms": 2000,
            "source": "run",
        },
    ]
    sidecar = [
```

4. Old:

```python
    (tmp_path / "swebench_cells.cases.json").write_text(
        json.dumps(sidecar, indent=2, sort_keys=True)
    )
    return cells
```

New:

```python
    return _write_run(tmp_path / "swebench_cells.jsonl", cfg, rows, sidecar)
```

5. The two tests from `test_coding_dispatch_still_reads_a_coding_fixture` to the end of `test_swebench_two_arm_report_exercises_delta_verdict_and_ci`, as far as the report is built. Old:

```python
def test_coding_dispatch_still_reads_a_coding_fixture(tmp_path):
    from research.assay.coding_problems import coding_problem_bank

    cfg = {
        "strong_model": "s",
        "weak_models": ["w"],
        "trials": 1,
        "margin": 0.1,
        "n_problems": min(2, len(coding_problem_bank())),
    }
    fp = hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:12]
    meta = {"config_fp": fp, "run_id": "coding-r1", **cfg}
    cells = tmp_path / "coding_cells.jsonl"
    rows = [
        {
            "arm": "strong_ref",
            "role": "baseline",
            "case_id": coding_problem_bank()[0].problem_id,
            "trial": 0,
            "passed": True,
            "elapsed_ms": 100,
            "config_fp": fp,
            "run_id": "coding-r1",
        }
    ]
    cells.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    (cells.with_suffix(".meta.json")).write_text(json.dumps(meta, indent=2, sort_keys=True))
    report, meta_out = report_from_cells(cells)
    assert report.suite == "coding-firewalled"
    assert meta_out["_provenance"] == "verified"


def test_swebench_two_arm_report_exercises_delta_verdict_and_ci(tmp_path, monkeypatch):
    monkeypatch.setattr("research.assay.control_check._has_committed_record", lambda _root: True)
    cfg = {
        "assay_kind": SWEBENCH_ASSAY_KIND,
        "arm_name": "candidate",
        "role": "full",
        "control_arm": "control",
        "margin": 0.10,
        "pass_k": 1,
    }
    fp = hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:12]
    meta = {"config_fp": fp, "run_id": "two-arm-run", **cfg}
    cells = tmp_path / "two_arm.jsonl"

    case_ids = [f"case_{i:03d}" for i in range(6)]
    rows = []
    for cid in case_ids:
        rows.append(
            {
                "arm": "control",
                "role": "baseline",
                "case_id": cid,
                "trial": 0,
                "passed": False,
                "elapsed_ms": 100,
                "config_fp": fp,
                "run_id": "two-arm-run",
            }
        )
        rows.append(
            {
                "arm": "candidate",
                "role": "full",
                "case_id": cid,
                "trial": 0,
                "passed": True,
                "elapsed_ms": 200,
                "config_fp": fp,
                "run_id": "two-arm-run",
            }
        )
    cells.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    (cells.with_suffix(".meta.json")).write_text(json.dumps(meta, indent=2, sort_keys=True))
    sidecar = [
        {"case_id": cid, "instance_id": f"repo__thing-{i}"} for i, cid in enumerate(case_ids)
    ]
    (tmp_path / "two_arm.cases.json").write_text(json.dumps(sidecar, indent=2, sort_keys=True))

    report, _meta = report_from_cells(cells)
```

New:

```python
def test_coding_dispatch_still_reads_a_coding_fixture(tmp_path):
    cfg = {
        "strong_model": "s",
        "weak_models": ["w"],
        "trials": 1,
        "margin": 0.1,
        "n_problems": 2,
    }
    row = {
        "arm": "strong_ref",
        "role": "baseline",
        "case_id": coding_problem_bank()[0].problem_id,
        "trial": 0,
        "passed": True,
        "elapsed_ms": 100,
    }

    report, meta = report_from_cells(_write_run(tmp_path / "coding_cells.jsonl", cfg, [row], []))

    assert report.suite == "coding-firewalled"
    assert meta["_provenance"] == "verified"


async def test_swebench_two_arm_report_exercises_delta_verdict_and_ci(tmp_path):
    root = await finished_run(tmp_path / "control")
    cfg = {
        "assay_kind": SWEBENCH_ASSAY_KIND,
        "arm_name": "candidate",
        "role": "full",
        "control_arm": "control",
        "margin": 0.10,
        "pass_k": 1,
    }
    case_ids = [f"case_{i:03d}" for i in range(6)]
    control = {"arm": "control", "role": "baseline", "trial": 0, "passed": False, "root": root}
    candidate = {"arm": "candidate", "role": "full", "trial": 0, "passed": True}
    rows = [{**arm, "case_id": cid} for cid in case_ids for arm in (control, candidate)]
    sidecar = [
        {"case_id": cid, "instance_id": f"repo__thing-{i}"} for i, cid in enumerate(case_ids)
    ]

    report, _meta = report_from_cells(
        _write_run(tmp_path / "two_arm.jsonl", cfg, rows, sidecar)
    )

```

6. Old:

```python
def test_caseresult_from_row_reads_recall_columns_when_present():
    from research.assay.cells import caseresult_from_row

    row = {
```

New:

```python
def test_caseresult_from_row_reads_recall_columns_when_present():
    row = {
```

Old:

```python
def test_caseresult_from_row_recall_none_on_pre_F2_row():
    from research.assay.cells import caseresult_from_row

    row = {"arm"
```

New:

```python
def test_caseresult_from_row_recall_none_on_a_row_without_the_columns():
    row = {"arm"
```

Old:

```python
def test_caseresult_from_row_recall_explicit_null():
    from research.assay.cells import caseresult_from_row

    row = {
```

New:

```python
def test_caseresult_from_row_recall_explicit_null():
    row = {
```

7. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/test_assay_cells.py
```

### Content assertions

- `sh -c '! grep -nE "_has_committed_record|hashlib|^ +(import|from) " research/tests/assay/test_assay_cells.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/assay/test_assay_cells.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_cells.py` returns 0

## observation contract

The tests write the files of a run and read them back, as the scripts do.

## rules

- 9: every import is at the top.
- 12: `fingerprint` is the project's, which the tests wrote out three times; a test of card 222 holds it to the bytes it hashes.
- 21: the control has a finished record, where a private function was replaced by its name in a string.

## done criteria

The files of a run are written by `_write_run` alone.

## notes

In the last part of step 5 the assertions that follow the report stay as they are. The old text ends at the line that builds the report, and the new text at an empty line after it.

The quoted lines of step 6 that end in `{` or `"arm"` are the beginning of a line; the rest of each test stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.

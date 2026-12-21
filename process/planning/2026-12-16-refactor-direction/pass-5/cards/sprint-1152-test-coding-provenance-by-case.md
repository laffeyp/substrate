---
id: 1152
status: pending
phase: 5
pass_kind: functional
---

# Sprint 1152 — test coding provenance by case

## scope

Move the coding test's imports to the top and express its four provenance outcomes as cases using the existing fingerprint function. This is the first of three stages replacing 238.

## prerequisites

- 013, 162, 221, 223, 237

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_coding.py`
- `research/assay/preregistration.py`
- `src/substrate_assays/assay_format.py`
- `example_topologies/coding_flow/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- All oracle, suite, sanitizer and real subprocess gate assertions remain.
- All four provenance outcomes remain.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_coding.py`

### Edits

Apply the literal old/new text directly with `apply_patch`. Do not parse or extract Markdown fences to generate source. Run numbered actions in order, from the repository root. Stop on a mismatch or failed command under E4.

1. Replace the imports, lines 5–12 of the source at `9d18692b`. Old:

```python
from research.assay.coding import CodingProblem, coding_oracle, coding_suite
from research.assay.coding_problems import coding_problem_bank
from research.assay.oracle import EXTERNAL_GRADER
from example_topologies.coding_flow.gate import (
    parse_artifacts,
    run_gate,
    sanitize_candidate_artifacts,
)
```

New:

```python
import pytest

from example_topologies.coding_flow import parse_artifacts, run_gate, sanitize_candidate_artifacts
from research.assay.coding import CodingProblem, coding_oracle, coding_suite
from research.assay.coding_problems import coding_problem_bank
from research.assay.oracle import EXTERNAL_GRADER
from research.assay.preregistration import fingerprint
from substrate_assays.assay_format import provenance_status
```

2. Replace the entire provenance test. Old:

```python
def test_provenance_detects_a_tampered_margin():
    import hashlib
    import json as _json

    from substrate_assays.assay_format import provenance_status

    cfg = {"strong_model": "s", "weak_models": ["w"], "trials": 10, "margin": 0.1}
    fp = hashlib.sha256(_json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:12]
    meta = {"config_fp": fp, "run_id": "r1", **cfg}
    rows = [{"config_fp": fp}, {"config_fp": fp}]
    assert provenance_status(meta, rows) == "verified"
    assert provenance_status({**meta, "margin": 0.30}, rows) == "tampered"
    assert provenance_status(meta, [{"config_fp": "deadbeef0000"}]) == "tampered"
    assert provenance_status({}, [{"config_fp": None}]) == "unverified"
```

New:

```python
_CONFIGURATION = {"strong_model": "s", "weak_models": ["w"], "trials": 10, "margin": 0.1}
_META = {"config_fp": fingerprint(_CONFIGURATION), "run_id": "r1", **_CONFIGURATION}
_ROWS = [{"config_fp": _META["config_fp"]}] * 2


@pytest.mark.parametrize(
    ("meta", "rows", "status"),
    [
        (_META, _ROWS, "verified"),
        ({**_META, "margin": 0.30}, _ROWS, "tampered"),
        (_META, [{"config_fp": "deadbeef0000"}], "tampered"),
        ({}, [{"config_fp": None}], "unverified"),
    ],
)
def test_provenance_detects_a_changed_configuration(meta, rows, status):
    assert provenance_status(meta, rows) == status
```

3. Format before any check:

```
uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/test_assay_coding.py
```

4. Run every command under Content assertions and Command exit codes, in that order.

5. Commit only this source file through the normal hook:

```
git add research/tests/assay/test_assay_coding.py
git -c core.hooksPath=.githooks commit -m "pass 5, card 1152: test coding provenance by case"
```

### Content assertions

Expected exit 0:

```
uv run --locked --extra dev --python 3.12 python -c 'from research.tests.assay.test_assay_coding import _META, _ROWS; from substrate_assays.assay_format import provenance_status; assert provenance_status(_META, _ROWS) == "verified"'
```

### Command exit codes

Every command returns 0:

```
uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_coding.py
uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/assay/test_assay_coding.py
uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_coding.py
uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_coding.py
```

## observation contract

The whole affected test file runs, including its real child-process gates. No model is called.

## done criteria

The four provenance cases pass; all existing coding cases still pass.

## notes

Rules 9, 12 and 21: imports at the top, reuse `fingerprint`, one provenance outcome per case. Helpers and imports have consumers in this stage. No new class or annotation constructs code.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context files cover the edits.
- [x] Emits names no new tag.
- [x] Assertions and commands require exit 0.
- [x] Observation contract is present.
- [x] One file, one concept.

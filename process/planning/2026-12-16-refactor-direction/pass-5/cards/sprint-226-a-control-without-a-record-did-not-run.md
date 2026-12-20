---
id: 226
status: pending
phase: 5
pass_kind: functional
---

# Sprint 226 — a control without a readable record did not run

## scope

`_has_committed_record` catches the errors that reading a record raises, where it caught every `Exception`, and takes the name of the last event from the library.

## prerequisites

- 221 (the last card before this one that changes `research/assay/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/assay/control_check.py`
- `src/substrate/exceptions.py`, `src/substrate/event/kinds.py`
- `research/tests/assay/test_assay_control_plane.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A record that is not there, is damaged, or ends without `RunFinalised` still means that the control did not run.
- `ControlRanCheck`, `PASS`, `FAIL`, `NO_CONTROL` and each text stay.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/control_check.py`

### Edits

1. **`research/assay/control_check.py`**. Old:

```python
from research.assay.run import CaseResult
from research.assay.suite import Suite
from substrate import read_record

RUN_FINALISED = "substrate.RunFinalised"
PASS = "pass"  # noqa: S105 — a verdict word, not a credential
```

New:

```python
from research.assay.run import CaseResult
from research.assay.suite import Suite
from substrate import SubstrateError, read_record
from substrate.event.kinds import RUN_FINALISED

PASS = "pass"  # noqa: S105 — a verdict word, not a credential
```

Old:

```python
def _has_committed_record(root: str) -> bool:
    try:
        return any(e["kind"] == RUN_FINALISED for e in read_record(Path(root)))
    except Exception:  # noqa: BLE001 - any unreadable/absent record means "did not run"
        return False
```

New:

```python
def _has_committed_record(root: str) -> bool:
    try:
        return any(event["kind"] == RUN_FINALISED for event in read_record(Path(root)))
    except (OSError, SubstrateError):
        return False
```

2. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/assay/control_check.py
```

### Content assertions

- `sh -c '! grep -nE "BLE001|except Exception" research/assay/control_check.py'`
- A record that is not there and one that is damaged are both read as no run:

```
uv run --locked --extra dev --python 3.12 python -c '
import tempfile
from pathlib import Path
from research.assay import control_check
from research.assay.oracle import Result
from research.assay.run import CaseResult, UsageTotals
from research.assay.suite import Arm, Case, Suite
damaged = Path(tempfile.mkdtemp())
(damaged / "events-000001.jsonl").write_text("{\"crc\":\"00000000\",\"seq\":0}\n")
suite = Suite("s", "0.1", (Case("a", {}, None),), (Arm("control", None),), None, "m", "n", "control")
for root in (str(damaged), str(damaged / "absent")):
    result = CaseResult("control", "full", "a", 0, Result(1.0, "m", "external-grader", False), UsageTotals(0, 0, 0, 0, False), 0, root)
    assert control_check.check_control_ran([result], suite).state == control_check.FAIL
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python -c 'from substrate import SubstrateError'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check research/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_cells.py` returns 0

## observation contract

The second content assertion reads a damaged record and an absent one; card 235 makes a test of each.

## rules

- 12: the kind's name is in `event/kinds.py`.
- 19: the errors caught are the ones that mean what the function answers. `read_record` raises `CRCMismatchError`, `RecordGapError` and their kin, all `SubstrateError`s, and the operating system an `OSError`.

## done criteria

An error of the code itself is no longer read as a control that did not run.

## notes

`ControlRanCheck` keeps its `@dataclass` until the annotations come out, after pass 6.

The three states and the four roles of `suite.py` stay strings. `research/swebench/` and its tests import the roles by name, and that group quotes its files as they are.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.

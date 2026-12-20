---
id: 287
status: pending
phase: 5
pass_kind: functional
---

# Sprint 287 — the reasons of a failed cell are tested with imports at the top

## scope

The two test files that ask for the reason of a failed cell import `classify_cell_error` at their top.

## prerequisites

- 013 (changes the imports of `test_log_projection_oracle_producer_failed.py`)
- 1148 (changes `research/assay/run.py`, which one of the tests reads)
- 269, 281 (change what they test)

## context_files

- `../standards/python-form.md`, rules 9 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/test_log_projection_oracle_producer_failed.py`
- `research/tests/swebench/test_confirmatory_runner_exception_scope.py`

## signal contract

### Emits

- none — tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion stays.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_log_projection_oracle_producer_failed.py`
- `research/tests/swebench/test_confirmatory_runner_exception_scope.py`

### Edits

1. **`research/tests/swebench/test_log_projection_oracle_producer_failed.py`**. Its imports, as card 013 leaves them. Old:

```python
from __future__ import annotations


from substrate_assays.assay_format import Verdict
from research.swebench.oracles import swebench_log_projection_oracle
from substrate_assays.assay_format import (
    REASON_DOCKER_ERROR,
    REASON_GIT_ERROR,
    REASON_HARNESS_ERROR,
    classify_reason_string,
)
```

New:

```python
from __future__ import annotations

import subprocess

from research.swebench.confirmatory import classify_cell_error
from research.swebench.oracles import swebench_log_projection_oracle
from substrate_assays.assay_format import (
    REASON_DOCKER_ERROR,
    REASON_GIT_ERROR,
    REASON_HARNESS_ERROR,
    Verdict,
    classify_reason_string,
)
```

Old:

```python
def test_runner_and_oracle_share_the_classifier():
    import subprocess

    from research.swebench.confirmatory import classify_cell_error

    docker_exc = subprocess.CalledProcessError(125, ["docker", "run"])
```

New:

```python
def test_runner_and_oracle_share_the_classifier():
    docker_exc = subprocess.CalledProcessError(125, ["docker", "run"])
```

2. **`research/tests/swebench/test_confirmatory_runner_exception_scope.py`**. Old:

```python
import ast
from pathlib import Path

```

New:

```python
import ast
from pathlib import Path

import pytest

from research.swebench.confirmatory import classify_cell_error

```

The two last tests become one. Old, from here to the end of the file:

```python
def test_classify_cell_error_halts_on_keyboard_interrupt() -> None:
```

New:

```python
@pytest.mark.parametrize("stop", [KeyboardInterrupt(), SystemExit(1)])
def test_classify_cell_error_halts_when_the_run_is_stopped(stop: BaseException) -> None:
    assert classify_cell_error(stop) == ("unclassified_error", True)
```

### Content assertions

- `sh -c '! grep -nE "^ +(from|import) " research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_confirmatory_runner_exception_scope.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_confirmatory_runner_exception_scope.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_confirmatory_runner_exception_scope.py` returns 0

## observation contract

None; the card changes tests of pure functions.

## rules

- 9: the imports stand at the top.
- 21: `test_classify_cell_error_halts_on_keyboard_interrupt` and `test_classify_cell_error_halts_on_system_exit` asked the same of two stops, and are its two cases.

## done criteria

Neither file imports inside a function.

## notes

The first two tests of the second file read the source of `research/assay/run.py` and of the confirmatory script, and ask that neither catches `BaseException`. That holds for the whole text of a file, which no run shows, so they stay.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two test files, one concept.

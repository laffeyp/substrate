---
id: 187
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 187 — finish the coding flow topology and its gate

## scope

Finish `src/substrate/topologies/coding_flow/__init__.py` and `src/substrate/topologies/coding_flow/gate.py`: `__init__.py` imports `describe_error` from `substrate/utils.py` and lists in `__all__` the names of `gate.py` and `task.py` that code outside the package imports, with the types they return; `gate.py` opens with one plain sentence and has every import at its top.

## prerequisites

- 002 (moves `describe_error` into `src/substrate/utils.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/coding_flow/__init__.py`
- `src/substrate/topologies/coding_flow/gate.py`
- `src/substrate/topologies/coding_flow/task.py`
- `src/substrate/utils.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The docstring of the package does not change, and `__all__` keeps its three names.
- Every name keeps its module path: `coding_flow.gate` and `coding_flow.task` still give what they gave.
- `gate_environment` reads `os.environ` and `sys.executable` at each call, as before.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/coding_flow/__init__.py`
- `src/substrate/topologies/coding_flow/gate.py`

### Edits

**`src/substrate/topologies/coding_flow/__init__.py`**, line 40. Old:

```
from ..._support.errors import describe_error
```

New:

```
from ...utils import describe_error
```

**`src/substrate/topologies/coding_flow/__init__.py`**, lines 49–56. Old:

```
from .gate import parse_artifacts, run_gate, sanitize_candidate_artifacts
from .task import CodingTask, kvstore_task

__all__ = [
    "coding_flow_topology",
    "ci_responders",
    "walkthrough_responders",
]
```

New:

```
from .gate import GateResult, parse_artifacts, run_gate, sanitize_candidate_artifacts
from .task import CodingTask, kvstore_task

__all__ = [
    "CodingTask",
    "GateResult",
    "ci_responders",
    "coding_flow_topology",
    "kvstore_task",
    "parse_artifacts",
    "run_gate",
    "sanitize_candidate_artifacts",
    "walkthrough_responders",
]
```

**`src/substrate/topologies/coding_flow/gate.py`**, lines 3–24. Old:

```
"""The deterministic core of the coding-flow topology: parse a candidate's artifacts, write them to
a throwaway sandbox, run the task's GATE command, and return a normalized verdict.

This is the "build-validation" the precursor (prompt-factory) did with a project build —
generalized: the gate is a free-form shell command the task declares (`ruff check . && mypy . &&
pytest`, `cargo build && cargo test`, `npm run build`, …). The flow never inspects the code; the
gate's exit code IS the truth. Pure deterministic code — no model anywhere near the validation, by
the heterogeneous-producers rule (truth is a test run, not an LLM's opinion).

The verdict PAYLOAD is NORMALIZED (temp paths and timings stripped) so a fixed candidate + gate
yields a byte-identical VERDICT. That is verdict-stability, not record reproducibility:
coding_flow's run as a whole is NOT replay-deterministic (the gate is a real subprocess — see
coding_flow's own docstring), so only the Verdict payload is byte-stable, not the record.
"""

from __future__ import annotations

import re
import subprocess
import tempfile
from collections.abc import Mapping
from pathlib import Path
```

New:

```
"""The coding flow's gate: run a candidate's files through the gate command in a sandbox."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import sysconfig
import tempfile
from collections.abc import Mapping
from pathlib import Path
```

**`src/substrate/topologies/coding_flow/gate.py`**, lines 103–108 before the edit above. Old:

```
def gate_environment(environment: Mapping[str, str] | None = None) -> dict[str, str]:
    import os
    import sys
    import sysconfig

    env = dict(os.environ if environment is None else environment)
```

New:

```
def gate_environment(environment: Mapping[str, str] | None = None) -> dict[str, str]:
    env = dict(os.environ if environment is None else environment)
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/topologies/coding_flow/__init__.py'`
- `sh -c '! grep -qE "^ +(import|from) " src/substrate/topologies/coding_flow/gate.py'`
- `grep -qx 'from ...utils import describe_error' src/substrate/topologies/coding_flow/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.topologies.coding_flow as p; assert all(hasattr(p, n) for n in p.__all__) and {'CodingTask', 'GateResult', 'kvstore_task', 'parse_artifacts', 'run_gate', 'sanitize_candidate_artifacts'} <= set(p.__all__)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/coding_flow/gate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/coding_flow/gate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/coding_flow/gate.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/coding_flow/gate.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topologies/coding_flow/__init__.py or topologies/coding_flow/gate.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_declared.py tests/agents/patterns/test_coding_flow_drafter_failure.py tests/agents/patterns/test_coding_gate_kills_its_group.py tests/agents/patterns/test_coding_gate_python_home.py -m "not realmodel"` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The package names no `_support` module and lists its nine public names, no import sits inside a function of `gate.py`, and the checks above exit 0.

## notes

The form's `PLC0415` list names `gate.py` lines 104–106; the three are standard-library modules, so no cycle can form. `tests/agents/patterns/test_coding_gate_kills_its_group.py` patches `killpg` on the `os` module itself, which the move does not touch. The package docstring's first line is already one sentence and cites no number, so it stays. The six names the face gains are those `src/substrate/examples/code_evolution.py` (lines 68–73) and `research/assay/coding.py` (lines 39–44) import from the package's modules, and `GateResult`, which `run_gate` returns.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

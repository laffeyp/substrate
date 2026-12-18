---
id: 195
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 195 — finish the coding flow's gate

## scope

Finish `src/substrate/topologies/coding_flow/gate.py`: it opens with one plain sentence and has every import at its top.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/coding_flow/gate.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `gate_environment` reads `os.environ` and `sys.executable` at each call, as before.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/coding_flow/gate.py`

### Edits

Every line number below is the number before any edit of this card.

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

**`src/substrate/topologies/coding_flow/gate.py`**, lines 103–108. Old:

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

- `sh -c '! grep -qE "^ +(import|from) " src/substrate/topologies/coding_flow/gate.py'`
- `grep -qxF "\"\"\"The coding flow's gate: run a candidate's files through the gate command in a sandbox.\"\"\"" src/substrate/topologies/coding_flow/gate.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/coding_flow/gate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/coding_flow/gate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topologies/coding_flow/gate.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/coding_flow/gate.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topologies/coding_flow/gate.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_gate_kills_its_group.py tests/agents/patterns/test_coding_gate_python_home.py -m "not realmodel"` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The module opens with its one sentence, no import sits inside a function, and the checks above exit 0.

## notes

The form's `PLC0415` list names lines 104–106; the three are standard-library modules, so no cycle can form. `tests/agents/patterns/test_coding_gate_kills_its_group.py` patches `killpg` on the `os` module itself, which the move does not touch.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

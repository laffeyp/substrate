---
id: 413
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 413 — the demo records come from the class `ToolLoop`

*Committed in substrate-ui.*

## scope

`demo_topologies.py` builds its scripted calls with the class `ToolLoop` of `example_topologies.tool_loop`, and takes `model_step` from its module there. `substrate_boundary.py` gives neither the old function nor `model_step` any more.

## prerequisites

- 392 (leaves the boundary this card changes)
- 1145 (completes the installation checks for the substrate that has the class)
- 410, 411 (change `substrate_boundary.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `demo_topologies.py`
- `gen_demo_records.py`
- `substrate_boundary.py`, as card 411 leaves it
- `../substrate/example_topologies/tool_loop/topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The loop gets what it gets today: the scripted model, the tools, `max_steps=4` and `deterministic=False`.
- `substrate_boundary.py` keeps every other name it gives.

## artifact contract

### Files created

- none

### Files modified

- `demo_topologies.py`
- `substrate_boundary.py`

### Edits

Line numbers are those of `c8944615`.

**`demo_topologies.py`**, lines 14–30. Old:

```python
from msgspec import Struct
from substrate_boundary import (
    Initial,
    ModelRequest,
    ModelResponse,
    ModelUsage,
    PerEvent,
    Producer,
    Tool,
    Topology,
    Trigger,
    any_of,
    pause_await_input,
    model_step,
    quiescence,
    tool_loop_topology,
)
```

New:

```python
from msgspec import Struct

from example_topologies.tool_loop import ToolLoop
from example_topologies.tool_loop.model_step import model_step
from substrate_boundary import (
    Initial,
    ModelRequest,
    ModelResponse,
    ModelUsage,
    PerEvent,
    Producer,
    Tool,
    Topology,
    Trigger,
    any_of,
    pause_await_input,
    quiescence,
)
```

Lines 102–110. Old:

```python
def scripted_calls_topology(
    calls: list[tuple[str, dict[str, Any]]], tools: dict[str, Tool]
) -> Topology:
    return tool_loop_topology(
        model_step=model_step(ScriptedCalls(calls), tools, "make the scripted calls"),
```

New:

```python
def scripted_calls_topology(
    calls: list[tuple[str, dict[str, Any]]], tools: dict[str, Tool]
) -> ToolLoop:
    return ToolLoop(
        model_step=model_step(ScriptedCalls(calls), tools, "make the scripted calls"),
```

**`substrate_boundary.py`**. These two lines go:

```python
from substrate.topologies.tool_loop.model_step import model_step
from substrate.topologies.tool_loop.topology import tool_loop_topology
```

In `__all__`, these two lines go:

```python
    "model_step",
```

```python
    "tool_loop_topology",
```

### Content assertions

- `sh -c '! git grep -nP "\bsubstrate\.topologies\b|tool_loop_topology" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)harness/fixtures"'`
- The demo records are written, and the calls of the loop are on them:

```
runs=$(mktemp -d)
uv run --project . python gen_demo_records.py "$runs"
uv run --project . python - "$runs" <<'PY'
import sys
from pathlib import Path

from substrate import read_record

runs = Path(sys.argv[1])
called = {
    name: [e["payload"]["tool"] for e in read_record(runs / f"{name}.record") if e["kind"] == "ToolCall"]
    for name in ("demo_delegate", "demo_delegate_child", "demo_delegate_child2")
}
assert called == {
    "demo_delegate": ["delegate", "delegate"],
    "demo_delegate_child": ["list_dir"],
    "demo_delegate_child2": ["list_dir"],
}, called
PY
```

### Command exit codes

- `uv run --project . ruff check demo_topologies.py substrate_boundary.py` returns 0
- `uv run --project . ruff format --check demo_topologies.py substrate_boundary.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check demo_topologies.py substrate_boundary.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python -m pytest tests/test_server.py tests/test_server_records_bundles.py tests/test_substrate_import_boundary.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

The second content assertion runs the loop three times, with the file tools and with a delegate, and reads its calls back from the records.

## rules

- 12: there is one tool loop, and the demo uses it.
- 15: the demo calls a class whose constructor says what it takes.

## done criteria

No file of the app names `substrate.topologies`.

## notes

The demo records are made for each test run and none is committed. In them a `ToolProgress` names its Producer and a `ToolCall` has no `origin`, as `DECK-example-topologies.md` says.

The other names still come through the boundary, because `tests/test_substrate_import_boundary.py` holds the modules at the root to it until card 419.

The group `app-scripts` moves both demo files to `scripts/generate/`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

---
id: 189
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 189 — finish the tool runner and the tool loop's topology

## scope

Finish `src/substrate/topologies/tool_loop/tool_runner.py` and `src/substrate/topologies/tool_loop/topology.py`: neither imports `substrate._support`; each name comes from the module that defines it. Only import lines change.

## prerequisites

- 002 (moves `describe_error` into `src/substrate/utils.py`)
- 008 (moves `canonical_bytes` into `src/substrate/encoding.py`)
- 028 (defines `ViewName` in `src/substrate/view/definition.py`)
- 114 (creates `src/substrate/tools/utils.py` with `resolve_path`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/tool_loop/tool_runner.py`
- `src/substrate/topologies/tool_loop/topology.py`
- `src/substrate/encoding.py`
- `src/substrate/tools/utils.py`
- `src/substrate/utils.py`
- `src/substrate/view/definition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only import lines change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/tool_loop/tool_runner.py`
- `src/substrate/topologies/tool_loop/topology.py`

### Edits

**`src/substrate/topologies/tool_loop/tool_runner.py`**, lines 14–27. Old:

```
from substrate.tools.tool import (
    TOOL_NAME_READ_FILE,
    TOOL_NAME_WRITE_FILE,
    Tool,
    ToolContext,
    resolve_path,
)
from substrate.tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    decode_arguments,
    required_parameters,
)
from substrate._support.encoding import canonical_bytes
from substrate._support.errors import describe_error
```

New:

```
from substrate.tools.tool import (
    TOOL_NAME_READ_FILE,
    TOOL_NAME_WRITE_FILE,
    Tool,
    ToolContext,
)
from substrate.tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    decode_arguments,
    required_parameters,
)
from substrate.tools.utils import resolve_path
from substrate.encoding import canonical_bytes
from substrate.utils import describe_error
```

**`src/substrate/topologies/tool_loop/topology.py`**, lines 24–31. Old:

```
from substrate.tools.tool import Tool
from substrate._support.names import ViewName
from substrate.producer.definition import Producer
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.trigger.context import Ctx
from substrate.trigger import PerEvent, Trigger
from substrate.view.definition import View
```

New:

```
from substrate.tools.tool import Tool
from substrate.producer.definition import Producer
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.trigger.context import Ctx
from substrate.trigger import PerEvent, Trigger
from substrate.view.definition import View, ViewName
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/topologies/tool_loop/tool_runner.py src/substrate/topologies/tool_loop/topology.py'`
- `grep -qx 'from substrate.view.definition import View, ViewName' src/substrate/topologies/tool_loop/topology.py`

- `grep -qx 'from substrate.tools.utils import resolve_path' src/substrate/topologies/tool_loop/tool_runner.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/tool_loop/tool_runner.py src/substrate/topologies/tool_loop/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/tool_loop/tool_runner.py src/substrate/topologies/tool_loop/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topologies/tool_loop/tool_runner.py src/substrate/topologies/tool_loop/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/tool_loop/tool_runner.py src/substrate/topologies/tool_loop/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topologies/tool_loop/tool_runner.py or topologies/tool_loop/topology.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tool_loop` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Neither module names `_support`, and the checks above exit 0.

## notes

Both docstrings open with one sentence and hold no history, so they stay.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

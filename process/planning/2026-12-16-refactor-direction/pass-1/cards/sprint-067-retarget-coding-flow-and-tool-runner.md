# Sprint 067 — the `coding_flow` topology and the tool runner leave `_support` and `producer.failure`

```yaml
---
id: 067
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the two imports in `src/substrate/topologies/coding_flow/__init__.py` that name `substrate._support.errors` and `substrate.producer.failure`, and the two in `src/substrate/topologies/tool_loop/tool_runner.py` that name `substrate._support`, so they name `substrate.exceptions`, `substrate.producer` and `substrate.encoding`. The property to check: neither file contains `_support` or `producer.failure`.

## prerequisites

- 001 (`describe_error` in `substrate.exceptions`), 005 (`substrate.encoding`)
- 015 (`substrate.producer` lists `on_failure`), 051 (`on_failure` is defined in `src/substrate/producer/__init__.py`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/coding_flow/__init__.py` (175 lines)
- `src/substrate/topologies/tool_loop/tool_runner.py` (184 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: two in each file.
- The two `# noqa: BLE001 ...` comments in `tool_runner.py` (lines 169 and 173) stay on their lines.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/coding_flow/__init__.py`
- `src/substrate/topologies/tool_loop/tool_runner.py`

### Steps

1. In `src/substrate/topologies/coding_flow/__init__.py`, change lines 40–41.

   Old:

```python
from ..._support.errors import describe_error
from ...producer.failure import on_failure
```

   New:

```python
from ...exceptions import describe_error
from ...producer import on_failure
```

2. In `src/substrate/topologies/tool_loop/tool_runner.py`, change lines 26–27.

   Old:

```python
from substrate._support.encoding import canonical_bytes
from substrate._support.errors import describe_error
```

   New:

```python
from substrate.encoding import canonical_bytes
from substrate.exceptions import describe_error
```

### Content assertions

- `sh -c "! grep -qE '_support|producer\.failure' src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/tool_loop/tool_runner.py"` returns 0.
- `grep -c '^from ...exceptions import describe_error$' src/substrate/topologies/coding_flow/__init__.py` prints `1`.
- `grep -c '^from ...producer import on_failure$' src/substrate/topologies/coding_flow/__init__.py` prints `1`.
- `grep -c '^from substrate.encoding import canonical_bytes$' src/substrate/topologies/tool_loop/tool_runner.py` prints `1`.
- `grep -c '^from substrate.exceptions import describe_error$' src/substrate/topologies/tool_loop/tool_runner.py` prints `1`.
- `grep -c 'noqa: BLE001' src/substrate/topologies/tool_loop/tool_runner.py` prints `2`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.encoding as e, substrate.topologies.coding_flow as c, substrate.topologies.tool_loop.tool_runner as t; assert c.on_failure is substrate.on_failure and c.describe_error is substrate.describe_error is t.describe_error and t.canonical_bytes is e.canonical_bytes"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/tool_loop/tool_runner.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/tool_loop/tool_runner.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/tool_loop/tool_runner.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_declared.py tests/agents/patterns/test_coding_flow_drafter_failure.py tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_output_caps.py tests/agents/tool_loop/test_tool_runner_write_guard.py -q`

## observation contract

- No record changes by design; the tool runner caps and encodes a tool's output with the same `canonical_bytes`. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support` or `producer.failure`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `coding_flow/__init__.py` is one of the two files outside the chunk that import `substrate.producer.failure` (sprint 013, notes); sprint 115 removes that module and names this card as a prerequisite.
- `from ...producer import on_failure` names the package, not a module inside it, so the line holds when `producer/` becomes `producer.py` (sprint 126).
- The docstring of `coding_flow/__init__.py` is chunk 2's to rewrite; this card touches imports only.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

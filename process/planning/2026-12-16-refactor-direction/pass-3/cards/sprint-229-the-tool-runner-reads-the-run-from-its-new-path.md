---
id: 229
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 229 — the tool runner reads the current run from its new path

## scope

`topologies/tool_loop/tool_runner.py` and `tests/topologies/tool_loop/test_tool_context.py` import `CURRENT_RUNTIME` and `current_record_root` from `topology/run_result.py`.

## prerequisites

- 146 (creates `topology/run_result.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/run_result.py`
- `src/substrate/topologies/tool_loop/tool_runner.py`
- `tests/topologies/tool_loop/test_tool_context.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A tool call has the same context, and its progress reaches the record as before.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/tool_loop/tool_runner.py`
- `tests/topologies/tool_loop/test_tool_context.py`

### Edits

**`src/substrate/topologies/tool_loop/tool_runner.py`**, line 28. Old:

```python
from substrate.runtime.run_result import CURRENT_RUNTIME, current_record_root
```

New:

```python
from substrate.topology.run_result import CURRENT_RUNTIME, current_record_root
```

**`tests/topologies/tool_loop/test_tool_context.py`**, line 14. Old:

```python
from substrate.runtime.run_result import CURRENT_RUNTIME, current_record_root
```

New:

```python
from substrate.topology.run_result import CURRENT_RUNTIME, current_record_root
```

### Content assertions

- `sh -c '! grep -n "runtime\.run_result" src/substrate/topologies/tool_loop/tool_runner.py tests/topologies/tool_loop/test_tool_context.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/tool_loop/tool_runner.py tests/topologies/tool_loop/test_tool_context.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/tool_loop/tool_runner.py tests/topologies/tool_loop/test_tool_context.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/tool_loop tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: each importer names the module that has the definition.

## done criteria

Neither file imports from `runtime/run_result.py`.

## notes

`producer/embedded.py`, `scripts/run_tool_agent.py` and two tests of `tests/record/` still take `RunStatus` from the old path, which works until pass 6.

`emit_tool_progress` still appends its event with `Runtime.inject_event`, which is deprecated. Its new form is an input Producer that the Topology declares, and every topology that runs these tools would have to declare it, the session of substrate-ui among them. The plan moves the session's outside input in pass 5, and this call moves with it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

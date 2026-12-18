# Sprint 404 — coding_flow and the tool loop's model step use the Producer's own `Body` type

```yaml
---
id: 404
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (a restated part type gives way to the part's own). Written against substrate `fbddbee4`, as card 401 leaves `coding_flow/__init__.py`.

## scope

Remove the private alias `_Body = Callable[[Any], AsyncIterator[Any]]` from `src/substrate/topologies/coding_flow/__init__.py` and annotate its uses with `Body[Any, Any]`; in `src/substrate/topologies/tool_loop/model_step.py`, define the public alias `ModelStep` as `Body[Any, ToolCall | FinalAnswer]` in place of `Callable[[Any], AsyncIterator[ToolCall | FinalAnswer]]`. `Body` is imported from `substrate.producer`. The property to check: neither file restates the Producer body as a `Callable`, the name `ModelStep` still exists, and both files import `Body` from the Producer module.

## prerequisites

- 401

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/coding_flow/__init__.py`, in full (148 lines after card 401)
- `src/substrate/topologies/tool_loop/model_step.py`, in full (152 lines)
- `src/substrate/producer.py`, lines 20–40 and 92 (`class Body[In, Out](Protocol)` and `__all__`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Annotations and one alias value only; no statement inside a function changes.
- The public name `substrate.topologies.tool_loop.model_step.ModelStep` stays; `src/substrate/examples/tool_loop/calculator.py` and `src/substrate/topologies/tool_loop/topology.py` import it.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/coding_flow/__init__.py`
- `src/substrate/topologies/tool_loop/model_step.py`

### Steps

1. In `src/substrate/topologies/coding_flow/__init__.py` (line numbers as card 401 leaves it):
   - line 8, `from collections.abc import AsyncIterator, Callable, Mapping`, becomes `from collections.abc import AsyncIterator, Mapping`;
   - line 14, `from ...producer import on_failure`, becomes `from ...producer import Body, on_failure`;
   - delete line 31, `_Body = Callable[[Any], AsyncIterator[Any]]`, and the blank line 32 after it, so that `__all__`'s closing `]` (line 29) is followed by two blank lines and `def _drafter_body(`;
   - `_Body` becomes `Body[Any, Any]` at line 34, `def _drafter_body(task: CodingTask, responders: list[Responder]) -> _Body:`; at line 62, `) -> _Body:` (closing the signature of `_validator_body`); and at line 83, `def _judge_body(n: int, max_rounds: int) -> _Body:` (numbers before the deletion).
2. In `src/substrate/topologies/tool_loop/model_step.py`:
   - line 7, `from collections.abc import AsyncIterator, Callable, Mapping`, becomes `from collections.abc import AsyncIterator, Mapping`;
   - after line 11, `from substrate.models.model_capabilities import ToolCallingResponder`, insert the line `from substrate.producer import Body`;
   - line 18 (19 after the insertion), `ModelStep = Callable[[Any], AsyncIterator[ToolCall | FinalAnswer]]`, becomes `ModelStep = Body[Any, ToolCall | FinalAnswer]`.

### Content assertions

- `sh -c "! grep -n '_Body\|Callable' src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/tool_loop/model_step.py"` returns 0.
- `grep -qx 'from ...producer import Body, on_failure' src/substrate/topologies/coding_flow/__init__.py` returns 0.
- `grep -qx 'from substrate.producer import Body' src/substrate/topologies/tool_loop/model_step.py` returns 0.
- `grep -qx 'ModelStep = Body\[Any, ToolCall | FinalAnswer\]' src/substrate/topologies/tool_loop/model_step.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.topologies.tool_loop.model_step import ModelStep; from substrate.producer import Body; assert ModelStep.__origin__ is Body"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/tool_loop/model_step.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/tool_loop/model_step.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/tool_loop/model_step.py src/substrate/topologies/tool_loop/topology.py src/substrate/examples/tool_loop/calculator.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_coding_flow_declared.py tests/agents/patterns/test_coding_flow_drafter_failure.py tests/agents/tool_loop/test_model_step_wrap_up.py tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file restates the Producer body as a `Callable`, `ModelStep` is `Body[Any, ToolCall | FinalAnswer]`, and every command above returns 0.

## notes

- Inventory instances T-P3 and T-P4 (`DECK-chunk-2-topologies.md`).
- `Callable` leaves both import lines because nothing else in either file uses it; `AsyncIterator` stays (the inner `async def` bodies use it), and `Mapping` stays (`_validator_body`'s `environment`, `_last_bash_nonzero`).
- `mypy` also runs on `topology.py` and `examples/tool_loop/calculator.py`, which annotate with `ModelStep`. A scratch probe (recorded in the deck) showed `mypy --strict` accepts an `async def` function returned where a `Body` protocol is declared, and a `Body` passed where a `Callable` is expected.
- `substrate.topologies` already imports the Producer module through `substrate.topologies.coding_flow`; the new import in `model_step.py` adds no new package edge, and no contract in `pyproject.toml` forbids it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present.
- [x] Sprint sweet spot honored: 2 files, one concept.

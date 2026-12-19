---
id: 203
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 203 — the tests own the scripted model step they share

## scope

`tests/support/tool_loop.py` holds the scripted model step itself. It no longer imports `substrate.examples.tool_loop`, which the closing group removes. `scripted_loop` takes what it took and does what it did. `test_tool_loop_declared.py` no longer compares a run with the old example's record.

## prerequisites

- 199 (the new record, which the record scripts compare)
- 201 (takes over what the removed comparison checked of the run)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/support/tool_loop.py`
- `tests/topologies/tool_loop/test_tool_loop_declared.py`
- `src/substrate/examples/tool_loop/calculator.py`, lines 27–51
- `src/substrate/topologies/tool_loop/model_step.py`, `step_input`, `answer_text`, `stopped_answer`, `trailing_failures`
- `src/substrate/tools/calculator.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `SUITE` and the signature of `scripted_loop` do not change, so their eight users need no other change.
- The kind of the Producer is still `model`.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/tool_loop.py`
- `tests/topologies/tool_loop/test_tool_loop_declared.py`

### Edits

Line numbers are those of the files at `14874fa1`.

**`tests/support/tool_loop.py`**, lines 3–34, the rest of the file. Old:

```python
"""Builds the tool loop on the calculator example's scripted model step, for the tests."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from substrate.examples.tool_loop import calculator
from substrate.testing_support.calculator import CALCULATOR
from substrate.topologies.tool_loop.topology import tool_loop_topology
from substrate.tools.background_tasks import TaskTable
from substrate.tools.suite import file_and_shell_suite
from substrate.tools.tool import Tool
from substrate.installation.home import substrate_home
from substrate.topology.definition import Topology
from tests.support.shell_exclusions import SHELL_EXCLUSIONS

SUITE = file_and_shell_suite(
    Path("."),
    owner="test",
    tasks=TaskTable(substrate_home() / "bash"),
    environment_exclusions=SHELL_EXCLUSIONS,
)


def scripted_loop(
    *,
    script: list[tuple[str, list[Any]]] | None = None,
    tools: dict[str, Tool] = CALCULATOR,
    **options: Any,
) -> Topology:
    return tool_loop_topology(model_step=calculator.model_step(script), tools=tools, **options)
```

New:

```python
"""Builds the tool loop on a scripted model step, for the tests."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

from substrate.installation.home import substrate_home
from substrate.tools.background_tasks import TaskTable
from substrate.tools.calculator import CALCULATOR
from substrate.tools.suite import file_and_shell_suite
from substrate.tools.tool import Tool
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall
from substrate.topologies.tool_loop.model_step import (
    ModelStep,
    answer_text,
    step_input,
    stopped_answer,
    trailing_failures,
)
from substrate.topologies.tool_loop.topology import tool_loop_topology
from substrate.topology.topology import Topology
from tests.support.shell_exclusions import SHELL_EXCLUSIONS

type Call = tuple[str, list[Any]]
type Script = Callable[[int, list[dict[str, Any]]], Call | None]

SUITE = file_and_shell_suite(
    Path("."),
    owner="test",
    tasks=TaskTable(substrate_home() / "bash"),
    environment_exclusions=SHELL_EXCLUSIONS,
)


def scripted_loop(
    *,
    script: list[Call] | None = None,
    tools: dict[str, Tool] = CALCULATOR,
    **options: Any,
) -> Topology:
    next_call = _add_then_multiply if script is None else _listed(script)
    return tool_loop_topology(model_step=_scripted_step(next_call), tools=tools, **options)


def _add_then_multiply(step: int, results: list[dict[str, Any]]) -> Call | None:
    if step == 0:
        return "add", [2, 3]
    if step == 1:
        return "mul", [results[-1]["output"], 4]
    return None


def _listed(calls: list[Call]) -> Script:
    return lambda step, _results: calls[step] if step < len(calls) else None


def _scripted_step(next_call: Script) -> ModelStep:

    async def model(inp: Any) -> AsyncIterator[ToolCall | FinalAnswer]:
        step, results, is_last = step_input(inp)
        if trailing_failures(results) and not is_last:
            yield stopped_answer(results, step)
            return
        call = None if is_last else next_call(step, results)
        if call is None:
            yield FinalAnswer(text=answer_text(results), steps=step)
            return
        tool, arguments = call
        yield ToolCall(call_id=f"c{step}", tool=tool, args=list(arguments), step=step)

    return model
```

**`tests/topologies/tool_loop/test_tool_loop_declared.py`**, lines 3–26, from the docstring to the end of `_name_map`. Old:

```python
"""Tests that tool_loop is a Topology of typed parts whose CI run matches its record."""

from __future__ import annotations

import json
from pathlib import Path

import substrate.examples
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.record.projections.divergence import all_divergences
from substrate.topology.definition import Topology
from substrate.topologies.tool_loop.tool_runner import tool_runner
from tests.support.tool_loop import scripted_loop
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult

_GOLDEN = Path(__file__).parent.parent.parent / "golden"
_COMMITTED = (
    Path(substrate.examples.__file__).resolve().parent / "tool_loop" / "records" / "ci_mode.record"
)


def _name_map() -> dict[str, str]:
    return json.loads((_GOLDEN / "name_map_tool_loop_387.json").read_text())
```

New:

```python
"""Tests that tool_loop is a Topology of typed parts whose runs are all alike."""

from __future__ import annotations

from pathlib import Path

from substrate.runtime.execution import Runtime
from substrate.record.projections.divergence import all_divergences
from substrate.topology.definition import Topology
from substrate.topologies.tool_loop.tool_runner import tool_runner
from tests.support.tool_loop import scripted_loop
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult
```

**`tests/topologies/tool_loop/test_tool_loop_declared.py`**, lines 55–69, one test and the two empty lines after it, removed. Old:

```python
async def test_declaration_equals_committed_record_under_name_map(tmp_path: Path) -> None:
    new_root = tmp_path / "tool_loop"
    await Runtime(new_root).run(scripted_loop())

    started = {
        e["payload"]["producer"]["kind"]
        for e in read_record(str(new_root))
        if e["kind"] == "substrate.ProducerStarted"
    }
    assert {"model", "tool"} <= started

    diffs = all_divergences(str(_COMMITTED), str(new_root), _name_map())
    assert diffs == [], f"tool_loop: {diffs}"


async def test_run_is_reproducible(tmp_path: Path) -> None:
```

New:

```python
async def test_run_is_reproducible(tmp_path: Path) -> None:
```

### Content assertions

- `sh -c '! grep -nE "substrate\.examples|testing_support" tests/support/tool_loop.py tests/topologies/tool_loop/test_tool_loop_declared.py'`
- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/topologies/tool_loop/test_tool_loop_declared.py)" -eq 4'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/tool_loop.py tests/topologies/tool_loop/test_tool_loop_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/tool_loop.py tests/topologies/tool_loop/test_tool_loop_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/tool_loop/test_tool_loop.py tests/topologies/tool_loop/test_tool_loop_declared.py tests/topologies/tool_loop/test_parse_tool_call.py tests/topologies/tool_loop/test_tool_context.py tests/topologies/tool_loop/test_tool_output_caps.py tests/topologies/tool_loop/test_tool_progress.py tests/tools/test_file_tools.py research/tests/assay/test_assay_oracle.py` returns 0

## observation contract

None; the card changes no behavior, and the users of the module are run.

## rules

- 7: the step is a helper of tests in several folders, so it is in `tests/support/`.
- 12: the four helpers of the library's model step are used as before.
- 13: the two scripts are interchangeable, so each is a function that gives the next call.

## done criteria

The eight users pass, and neither file imports an example.

## notes

`test_tool_loop.py` checks that the second call multiplies the first result, so the default script must read the results and cannot be a list.

C12: one test is removed, `test_declaration_equals_committed_record_under_name_map`, because it names the record of the old example, which this pass moves. `scripts/diff_regenerated_records.py` compares the new record (card 199), and `test_the_model_calls_the_tools_and_answers` checks that both Producers start (card 201). The test could not stay: it compares the qualified name of the body, `model_step.<locals>.model`, which is now `_scripted_step.<locals>.model`. So both files change in one card.

`CALCULATOR` and `Topology` come from their own modules and no longer from the deprecated paths.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

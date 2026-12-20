---
id: 178
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 178 — there is one tool loop

## scope

`src/substrate/topologies/tool_loop/` comes into `example_topologies/tool_loop/`, and the function and the example's class become one class, `ToolLoop(Topology)`, with every parameter the function takes. The calculator is given to it by its configuration and its command. The tests, the callers and the settings follow in the same commit, and `Dockerfile.arena` copies the folder. At the old path stay the three modules substrate-ui imports.

## prerequisites

- 171 (leaves the face and the contracts this card changes)
- 176, 177 (the loop as it moves)
- 111 (changes the imports of two tests)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/RUNBOOK.md`, "How a Topology is written"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The example topologies" and "The examples"
- `src/substrate/topologies/tool_loop/`, its four modules, as card 177 leaves them
- `example_topologies/tool_loop/`, its modules, as card 161 leaves them
- `tests/support/tool_loop.py`, `tests/example_topologies/tool_loop/test_topology.py`
- `tests/test_guides_import.py`, `docs/tool-loop/tool-loop-agent.md`
- `pyproject.toml`, as card 174 leaves it
- `Dockerfile.arena`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The function takes `model_step`, `tools`, `max_steps` (4) and `deterministic` (`True`), all by name, and the class has every one, with the same defaults. A loop is deterministic only if every tool is.
- The class takes every `max_steps` the function takes. Below 1 it does what the function does: one tool call, and then the last answer.
- `python -m example_topologies.tool_loop --max-steps 0` ends as a usage error with the message it has today, `max_steps must be >= 1, got 0`. The command refuses, and not the class.
- The Producers `model` and `tool`, the Triggers `run-tool`, `continue` and `wrap-up`, the View `results`, the first input and the end are the same.
- The events, `scripted_step`, `listed`, `add_then_multiply` and the two CI configurations stay, and neither record changes.
- The command keeps `--root`, `--model`, `--task` and `--max-steps`.
- `substrate.topologies.tool_loop.events`, `.model_step` and `.topology` still give what substrate-ui imports, and `tool_loop_topology` still takes what it took.

## artifact contract

### Files created

- `example_topologies/tool_loop/events.py` and `model_step.py`, by `git mv`
- seven tests in `tests/example_topologies/tool_loop/`, by `git mv`
- `src/substrate/topologies/tool_loop/events.py`, `model_step.py` and `topology.py`, the old path

### Files modified

- `example_topologies/tool_loop/topology.py`, `__init__.py`, `script.py`, `ci_configuration.py` and `command_line.py`
- `src/substrate/topologies/__init__.py` and `src/substrate/topologies/tool_loop/__init__.py`
- `tests/support/tool_loop.py`, `tests/example_topologies/tool_loop/test_topology.py`, `tests/test_guides_import.py`
- `pyproject.toml`, `Dockerfile.arena`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one tree (checklist F4)
- every other file that names the loop, by the command of step 2

### Edits

Run from the root of the repository, in this order.

1. The move:

```
git mv src/substrate/topologies/tool_loop/events.py example_topologies/tool_loop/events.py
git mv src/substrate/topologies/tool_loop/model_step.py example_topologies/tool_loop/model_step.py
git mv tests/topologies/tool_loop/test_*.py tests/example_topologies/tool_loop/
find tests/topologies -name __pycache__ -prune -exec rm -r {} +
find tests/topologies -depth -type d -empty -delete
```

`git mv` of single files leaves their folder. The last two commands take away the compiled files and then the empty folders, and leave any folder that still holds a file.

2. The imports and the name, in code and in the guides:

```
git grep -lzE 'substrate\.topologies\.tool_loop|tool_loop_topology|src/substrate/topologies/tool_loop/' -- ':(exclude)process' ':(exclude)src/substrate/topologies' ':(exclude)docs/specs' ':(exclude)CHANGELOG.md' |
  xargs -0 perl -pi -e 's/\bsubstrate\.topologies\.tool_loop\b/example_topologies.tool_loop/g; s/\btool_loop_topology\b/ToolLoop/g; s#src/substrate/topologies/tool_loop/#example_topologies/tool_loop/#g'
perl -pi -e 's/^from example_topologies\.tool_loop\.events /from .events /' example_topologies/tool_loop/model_step.py
```

3. **`example_topologies/tool_loop/topology.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool-using loop as a Topology: model -> tool -> model, until a FinalAnswer.

The `model` Producer reads the task and the tool results so far and emits a `ToolCall` (it wants a
tool run) or a `FinalAnswer`. A Trigger starts the `tool` Producer on each ToolCall; the
`ToolResult` re-fires the model with the result appended. Each model call and each tool call is its
own Producer firing, so every step is independently inspectable and replayable on the record.

A failed tool is an observation, not a crash: an unknown tool, a bad call or a non-encodable result
is a typed `ToolResult` with `ok=False` and an `error` the model reads. The step budget ends
gracefully: at `max_steps` the loop fires the model once more with tools disabled (`final=True`) so
the run ends on a `FinalAnswer`, never a silent quiescence stop.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from contextlib import aclosing
from enum import StrEnum
from typing import Any

from msgspec import convert
from msgspec.structs import asdict

from substrate import (
    Ctx,
    Initial,
    Predicate,
    Producer,
    Topology,
    Trigger,
    any_of,
    kind_buffer,
    quiescence,
    threshold_count,
)
from substrate_tools import Tool, ToolOutcome, ToolOutput, ToolRunner

from .events import FinalAnswer, ToolCall, ToolProgress, ToolResult
from .model_step import ModelStep

type ToolBody = Callable[[dict[str, object]], AsyncIterator[ToolProgress | ToolResult]]


class _Vocab(StrEnum):
    TOOL = "tool"
    RUN_TOOL = "run-tool"
    CONTINUE = "continue"
    WRAP_UP = "wrap-up"
    RESULTS = "results"


_RESULTS = kind_buffer(ToolResult, _Vocab.RESULTS)


class ToolLoop(Topology):
    def __init__(
        self,
        *,
        model_step: ModelStep,
        tools: dict[str, Tool],
        max_steps: int = 4,
        deterministic: bool = True,
    ) -> None:
        repeatable = deterministic and all(tool.deterministic for tool in tools.values())
        model: Producer[Any, Any] = Producer(
            model_step, (ToolCall, FinalAnswer), deterministic=repeatable
        )
        body_of_a_run = _tool_body_for_each_run(tools)
        tool: Producer[Any, Any] = Producer(
            body_of_a_run(),
            (ToolProgress, ToolResult),
            name=_Vocab.TOOL,
            deterministic=repeatable,
            state=body_of_a_run,
        )

        def has_steps_left(context: Ctx[ToolResult]) -> bool:
            return context.event.step + 1 < max_steps

        steps_left = Predicate(has_steps_left)
        super().__init__(
            producers=(model, tool),
            views=(_RESULTS,),
            triggers=(
                Trigger(
                    on=ToolCall,
                    start=tool,
                    input=lambda context: asdict(context.event),
                    name=_Vocab.RUN_TOOL,
                ),
                Trigger(
                    on=ToolResult,
                    start=model,
                    when=steps_left,
                    input=lambda context: _next_step(context, final=False),
                    name=_Vocab.CONTINUE,
                ),
                Trigger(
                    on=ToolResult,
                    start=model,
                    when=~steps_left,
                    input=lambda context: _next_step(context, final=True),
                    name=_Vocab.WRAP_UP,
                ),
            ),
            initial=(Initial(model, {"step": 0, "results": [], "final": False}),),
            termination=any_of(threshold_count(FinalAnswer.__name__, 1), quiescence()),
        )


def _next_step(context: Ctx[ToolResult], *, final: bool) -> dict[str, object]:
    return {"step": context.event.step + 1, "results": list(context[_RESULTS]), "final": final}


def _tool_body_for_each_run(tools: dict[str, Tool]) -> Callable[[], ToolBody]:
    def body_of_a_run() -> ToolBody:
        runner = ToolRunner(tools)

        async def run_tool(given: dict[str, object]) -> AsyncIterator[ToolProgress | ToolResult]:
            call = convert(given, ToolCall)
            async with aclosing(runner.run(call.tool, call.args, call.call_id)) as pieces:
                async for piece in pieces:
                    yield _event_of(call, piece)

        return run_tool

    return body_of_a_run


def _event_of(call: ToolCall, piece: ToolOutput | ToolOutcome) -> ToolProgress | ToolResult:
    if isinstance(piece, ToolOutput):
        return ToolProgress(
            call_id=call.call_id,
            tool=call.tool,
            step=call.step,
            chunk=piece.chunk,
            offset=piece.offset,
            eof=piece.eof,
        )
    return ToolResult(
        call_id=call.call_id,
        tool=call.tool,
        output=piece.output,
        step=call.step,
        ok=piece.ok,
        error=piece.error,
    )
```

4. **`example_topologies/tool_loop/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop: a model calls tools until it gives a final answer, and the events it records."""

from .events import (
    FINAL_ANSWER,
    TOOL_CALL,
    TOOL_RESULT,
    FinalAnswer,
    ToolCall,
    ToolProgress,
    ToolResult,
)
from .model_step import ModelStep, answer_text, step_input, stopped_answer, trailing_failures
from .script import add_then_multiply, listed, scripted_step
from .topology import ToolLoop

__all__ = [
    "FINAL_ANSWER",
    "TOOL_CALL",
    "TOOL_RESULT",
    "FinalAnswer",
    "ModelStep",
    "ToolCall",
    "ToolLoop",
    "ToolProgress",
    "ToolResult",
    "add_then_multiply",
    "answer_text",
    "listed",
    "scripted_step",
    "step_input",
    "stopped_answer",
    "trailing_failures",
]
```

**`script.py`**, its imports. Old:

```python
from example_topologies.tool_loop import FinalAnswer, ToolCall
from example_topologies.tool_loop.model_step import (
```

New:

```python
from .events import FinalAnswer, ToolCall
from .model_step import (
```

**`ci_configuration.py`**. Its import of `model_step` goes from the third group, and becomes the first of the folder's own. Old:

```python
from example_topologies.tool_loop.model_step import model_step

from .script import scripted_step
```

New:

```python

from .model_step import model_step
from .script import scripted_step
```

Old:

```python
async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    loop = ToolLoop(model_step(scripted_model(), CALCULATOR, TASK), deterministic=True)
    return await loop.run(record_root, **options)


async def scripted(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await ToolLoop(scripted_step(), deterministic=True).run(record_root, **options)
```

New:

```python
async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    step = model_step(scripted_model(), CALCULATOR, TASK)
    return await ToolLoop(model_step=step, tools=CALCULATOR).run(record_root, **options)


async def scripted(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    loop = ToolLoop(model_step=scripted_step(), tools=CALCULATOR)
    return await loop.run(record_root, **options)
```

**`command_line.py`**. Old:

```python
from example_topologies.tool_loop.model_step import model_step

from .ci_configuration import TASK, scripted_model
from .topology import ToolLoop
```

New:

```python

from .ci_configuration import TASK, scripted_model
from .model_step import model_step
from .topology import ToolLoop
```

Old:

```python
    model = scripted_model() if arguments.model is None else model_responder(arguments.model)
    try:
        loop = ToolLoop(
            model_step(model, CALCULATOR, arguments.task),
            max_steps=arguments.max_steps,
            deterministic=arguments.model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(loop.run(arguments.root))
```

New:

```python
    if arguments.max_steps < 1:
        parser.error(f"max_steps must be >= 1, got {arguments.max_steps}")
    model = scripted_model() if arguments.model is None else model_responder(arguments.model)
    loop = ToolLoop(
        model_step=model_step(model, CALCULATOR, arguments.task),
        tools=CALCULATOR,
        max_steps=arguments.max_steps,
        deterministic=arguments.model is None,
    )
    return run_example(loop.run(arguments.root))
```

5. The old path. Each file begins with these two lines, which are not repeated below:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

**`src/substrate/topologies/__init__.py`**, whole:

```python
"""The old path of two example topologies, kept for the modules that still import them."""

__all__ = ["code_review", "tool_loop"]
```

**`src/substrate/topologies/tool_loop/__init__.py`**, whole:

```python
"""The old path of `example_topologies.tool_loop`."""

__all__ = ["events", "model_step", "topology"]
```

**`src/substrate/topologies/tool_loop/events.py`**, new:

```python
"""The old path of `example_topologies.tool_loop.events`."""

from example_topologies.tool_loop.events import (
    FINAL_ANSWER,
    TOOL_CALL,
    TOOL_RESULT,
    FinalAnswer,
    ToolCall,
    ToolProgress,
    ToolResult,
)

__all__ = [
    "FINAL_ANSWER",
    "TOOL_CALL",
    "TOOL_RESULT",
    "FinalAnswer",
    "ToolCall",
    "ToolProgress",
    "ToolResult",
]
```

**`src/substrate/topologies/tool_loop/model_step.py`**, new:

```python
"""The old path of `example_topologies.tool_loop.model_step`."""

from example_topologies.tool_loop.model_step import ModelStep, model_step

__all__ = ["ModelStep", "model_step"]
```

**`src/substrate/topologies/tool_loop/topology.py`**, the whole file:

```python
"""The old name of `example_topologies.tool_loop.ToolLoop`, a function that returns the class."""

from __future__ import annotations

from example_topologies.tool_loop import ModelStep, ToolLoop
from substrate_tools.tool import Tool


def tool_loop_topology(
    *,
    model_step: ModelStep,
    tools: dict[str, Tool],
    max_steps: int = 4,
    deterministic: bool = True,
) -> ToolLoop:
    return ToolLoop(
        model_step=model_step, tools=tools, max_steps=max_steps, deterministic=deterministic
    )
```

6. The tests. **`tests/support/tool_loop.py`**, as step 2 leaves it. Old:

```python
from example_topologies.tool_loop.script import Call, add_then_multiply, listed, scripted_step
```

New:

```python
from example_topologies.tool_loop import ToolLoop, add_then_multiply, listed, scripted_step
from example_topologies.tool_loop.script import Call
```

Three things go: the line `from example_topologies.tool_loop.topology import ToolLoop`, the line `from substrate.topology.topology import Topology`, and in the signature of `scripted_loop` the type `Topology`, which becomes `ToolLoop`.

**`tests/example_topologies/tool_loop/test_topology.py`**. Old:

```python
from example_topologies.tool_loop import ToolLoop, listed, scripted_step
```

New:

```python
from example_topologies.tool_loop import (
    FinalAnswer,
    ToolCall,
    ToolLoop,
    ToolResult,
    listed,
    scripted_step,
)
```

The line `from example_topologies.tool_loop import FinalAnswer, ToolCall, ToolResult` goes. Old:

```python
    return ToolLoop(step, max_steps=max_steps, deterministic=True)
```

New:

```python
    return ToolLoop(model_step=step, tools=CALCULATOR, max_steps=max_steps)
```

Then, for the three calls that are left:

```
perl -pi -e 's/ToolLoop\(scripted_step\((script)?\)\)/"ToolLoop(model_step=scripted_step(" . ($1 \/\/ "") . "), tools=CALCULATOR)"/e' tests/example_topologies/tool_loop/test_topology.py
```

**`tests/test_guides_import.py`**. Old:

```python
"""Tests that the `substrate` imports in the Python blocks of three guides resolve."""
```

New:

```python
"""Tests that the imports of the installed packages in the Python blocks of three guides resolve."""
```

Old:

```python
PYTHON_BLOCK = re.compile(r"^```python\n(.*?)^```", re.M | re.S)
```

New:

```python
PYTHON_BLOCK = re.compile(r"^```python\n(.*?)^```", re.M | re.S)
INSTALLED = ("substrate", "example_topologies")
```

Old:

```python
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("substrate"):
```

New:

```python
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith(INSTALLED):
```

7. **`Dockerfile.arena`**. Old:

```
COPY src ./src
RUN uv sync --extra openai-compat --no-dev --frozen
```

New:

```
COPY src ./src
COPY example_topologies ./example_topologies
RUN uv sync --extra openai-compat --no-dev --frozen
```

8. **`FORM-substrate.md`**, in the tree of "The examples", under `tool_loop/`. Old:

```
    command_line.py
    script.py
    topology.py
```

New:

```
    command_line.py
    events.py
    model_step.py
    script.py
    topology.py
```

9. **`pyproject.toml`**. The ignores. Old:

```toml
"src/substrate/topologies/**" = ["ANN401"]
```

New:

```toml
"example_topologies/tool_loop/model_step.py" = ["ANN401"]
```

"production code imports no test support", inside its `source_modules`. Old:

```
"substrate_tools", "substrate.topologies", "substrate_command_line"]
```

New:

```
"substrate_tools", "example_topologies", "substrate_command_line"]
```

This contract goes, because the folder it spoke of holds only old paths:

```toml
[[tool.importlinter.contracts]]
name = "reusable topologies import no examples, research or CLI"
type = "forbidden"
source_modules = ["substrate.topologies"]
forbidden_modules = ["research", "substrate_command_line"]
allow_indirect_imports = true

```

"examples do not import CLI" takes over what it forbade. Old:

```toml
source_modules = ["example_topologies"]
forbidden_modules = ["substrate_command_line"]
```

New:

```toml
source_modules = ["example_topologies"]
forbidden_modules = ["research", "substrate_command_line"]
```

"the packages beside the core stand in layers, and the core imports none of them", in its `ignore_imports`, the line goes:

```toml
  "substrate.topologies.** -> substrate_language_models.**",
```

The line `"substrate.topologies.** -> substrate_tools.*"` stays: the old function names the type `Tool`.

10. The format:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

### Content assertions

- `sh -c '! git grep -nE "substrate\.topologies\.tool_loop|tool_loop_topology" -- "*.py" "docs/*.md" ":(exclude)process" ":(exclude)src/substrate/topologies" ":(exclude)docs/specs"'`
- `sh -c 'test ! -e tests/topologies && test "$(git ls-files -co --exclude-standard "src/substrate/topologies/*.py" | wc -l)" -eq 6'`
- The class takes what the function took, and the old paths give the objects of the new ones:

```
uv run --locked --extra dev --python 3.12 python -c '
import inspect
from example_topologies.tool_loop import ToolLoop, events, model_step as new_step, scripted_step
from substrate.topologies.tool_loop import events as old_events, model_step as old_step, topology
from substrate_tools.calculator import CALCULATOR
taken = {name: given.default for name, given in inspect.signature(ToolLoop).parameters.items()}
empty = inspect.Parameter.empty
assert taken == {"model_step": empty, "tools": empty, "max_steps": 4, "deterministic": True}
assert all(getattr(old_events, name) is getattr(events, name) for name in old_events.__all__)
assert old_step.model_step is new_step.model_step
for max_steps in (2, 0, -1):
    loop = topology.tool_loop_topology(
        model_step=scripted_step(), tools=CALCULATOR, max_steps=max_steps
    )
    assert type(loop) is ToolLoop
'
```

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py example_topologies.tool_loop` returns 0

### Command exit codes

- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/tool_loop tests/example_topologies/test_committed_records.py tests/example_topologies/test_examples_as_commands.py tests/scripts/test_run_tool_agent.py tests/test_structure.py tests/test_guides_import.py tests/test_installed_public_examples.py research/tests/assay/test_agency.py` returns 0

## observation contract

The tests run the loop with the calculator and with the file and shell tools, and `python -m example_topologies.tool_loop` in a process of its own. Where Docker runs, `docker build -f Dockerfile.arena -t substrate-arena .` and `docker run --rm substrate-arena --help` show that the script of the arena finds the loop.

## rules

- 5: the old face lists its modules and imports none.
- 11: the loop is given its tools, where the example's class held the calculator.
- 12: there is one class, where a function and a class that wrapped it stood.
- 13: the third Trigger fires where the second does not, which `~` says; two functions said it.
- 15: the class shows its own `__init__`.

## done criteria

Every example topology is in `example_topologies/`, once.

## notes

`tool_loop_topology` cannot be a re-export, because the app calls it by that name, so it is a function that returns the class (`CHUNKS.md`). In substrate-ui, after card 393, `substrate_boundary.py` and `demo_topologies.py` use it and `model_step`, and `command_line/chat_stream.py` and one test use the three strings.

Where the function and the example's class differed, the one class does what the function does:

- `max_steps` below 1. The function makes one call and then asks for the last answer; the example's class raised a `ValueError`. The class now runs, and card 182 tests it. The refusal moves to the command, which gave the person that message, and `test_no_steps_is_a_usage_error` still holds it.
- `deterministic`. Its default is `True` in the function and was `False` in the example's class. Every caller of that class gave it.
- The tools. The example's class held the calculator and took its step by place; the function takes both by name. The configuration and the command give the calculator, as the form says.

hatch finds the packages of an editable install by their files, so the arena copies the folder before `uv sync`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One folder moves whole, one concept.

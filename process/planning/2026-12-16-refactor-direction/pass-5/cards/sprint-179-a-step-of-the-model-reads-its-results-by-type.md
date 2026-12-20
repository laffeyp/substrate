---
id: 179
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 179 — a step of the model reads its results by their type

## scope

In `example_topologies/tool_loop/model_step.py`, `step_input` gives a `StepInput` whose results are `ToolResult`s, and each way a step can end is one function: the wrap-up, the native tool call and the reply in text. `script.py` reads the same type.

## prerequisites

- 178 (moves both modules)
- 070 (types `parse_tool_call`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `example_topologies/tool_loop/model_step.py`, `script.py` and `events.py`, as card 178 leaves them
- `src/substrate_language_models/model_capabilities.py`, `ToolCallingResponder`
- `src/substrate_tools/tool_arguments.py`, `parse_tool_call` and `ollama_tools`
- `tests/example_topologies/tool_loop/test_model_step_wrap_up.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `model_step(responder, tools, task)`, `ModelStep`, `step_input`, `answer_text`, `stopped_answer`, `trailing_failures`, `scripted_step`, `listed` and `add_then_multiply` keep their names and parameters.
- Every prompt is the same, letter for letter, and so is every `ToolCall` and `FinalAnswer`.
- The order of the cases stays: the budget is spent, three calls in a row have failed, the Responder calls tools, or it answers in text. An answer after a failed command is asked for once more, and then marked as unverified.
- The bodies keep their qualified names, so neither record changes.

## artifact contract

### Files created

- none

### Files modified

- `example_topologies/tool_loop/model_step.py`
- `example_topologies/tool_loop/script.py`
- `tests/example_topologies/tool_loop/test_model_step_wrap_up.py`, its input
- `pyproject.toml`, one ignore

### Edits

**`model_step.py`**. Everything from the imports to the line before `_LOOP_DISCIPLINE = (`. New:

```python
from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Mapping, Sequence
from typing import Any

from msgspec import Struct, convert

from substrate_language_models.model_call import ModelRequest, Responder
from substrate_language_models.model_capabilities import ToolCallingResponder
from substrate_tools.tool import TOOL_NAME_BASH, Tool
from substrate_tools.tool_arguments import describe_suite, ollama_tools, parse_tool_call

from .events import FinalAnswer, ToolCall, ToolResult

_MAX_CONSECUTIVE_FAILS = 3
_UNVERIFIED_MARK = "[unverified — last run exited non-zero] "

type ModelStep = Callable[[Any], AsyncIterator[ToolCall | FinalAnswer]]

```

The text `_LOOP_DISCIPLINE` stays as it is. Everything after it. New:

```python


class StepInput(Struct, frozen=True):
    step: int = 0
    results: tuple[ToolResult, ...] = ()
    final: bool = False


def step_input(given: Mapping[str, object] | None) -> StepInput:
    return StepInput() if given is None else convert(given, StepInput)


def model_step(responder: Responder, tools: dict[str, Tool], task: str) -> ModelStep:
    async def model(given: dict[str, object]) -> AsyncIterator[ToolCall | FinalAnswer]:
        asked = step_input(given)
        if asked.final:
            yield await _wrap_up(responder, task, asked)
        elif trailing_failures(asked.results) >= _MAX_CONSECUTIVE_FAILS:
            yield stopped_answer(asked.results, asked.step)
        elif isinstance(responder, ToolCallingResponder):
            yield await _native_step(responder, tools, task, asked)
        else:
            yield await _text_step(responder, tools, task, asked)

    return model


def answer_text(results: Sequence[ToolResult]) -> str:
    return str(results[-1].output) if results and results[-1].ok else "no result"


def trailing_failures(results: Sequence[ToolResult]) -> int:
    count = 0
    for result in reversed(results):
        if result.ok:
            break
        count += 1
    return count


def stopped_answer(results: Sequence[ToolResult], step: int) -> FinalAnswer:
    failed = trailing_failures(results)
    return FinalAnswer(
        text=f"stopped after {failed} failed tool call(s): {results[-1].error}", steps=step
    )


async def _wrap_up(responder: Responder, task: str, asked: StepInput) -> FinalAnswer:
    prompt = (
        f"{_told(task, asked.results)}\n"
        "The step budget is spent and no tool can be called. Answer in plain text from "
        "the results above, and say what is unfinished."
    )
    reply = await responder.respond(ModelRequest(prompt=prompt))
    mark = _UNVERIFIED_MARK if _last_command_failed(asked.results) else ""
    return FinalAnswer(text=f"{mark}{reply.text}", steps=asked.step)


async def _native_step(
    responder: ToolCallingResponder, tools: dict[str, Tool], task: str, asked: StepInput
) -> ToolCall | FinalAnswer:
    prompt = f"{_told(task, asked.results)}\n{_LOOP_DISCIPLINE}"
    message = await responder.achat_tools(prompt, ollama_tools(tools))
    chosen = _chosen_move(message, tools, asked.step)
    if isinstance(chosen, ToolCall) or not _last_command_failed(asked.results):
        return chosen
    firm = (
        f"{prompt}\n\nDO NOT answer yet. Your last bash command exited NON-ZERO — "
        "you have NOT verified success. Call a tool to fix the problem and re-run it."
    )
    message = await responder.achat_tools(firm, ollama_tools(tools))
    chosen = _chosen_move(message, tools, asked.step)
    if isinstance(chosen, ToolCall):
        return chosen
    return FinalAnswer(text=f"{_UNVERIFIED_MARK}{chosen.text}", steps=asked.step)


async def _text_step(
    responder: Responder, tools: dict[str, Tool], task: str, asked: StepInput
) -> ToolCall | FinalAnswer:
    prompt = (
        f"{task}\n\nTools you MAY use:\n{describe_suite(tools)}\n"
        f"Tool results so far, in order: {_progress(asked.results)}\n{_LOOP_DISCIPLINE}\n"
        'Reply with EITHER a single JSON object {"name": "<tool>", "arguments": {...}} to '
        "call a tool, OR your final answer as plain text. Output only one of those."
    )
    reply = await responder.respond(ModelRequest(prompt=prompt))
    return _chosen_move({"content": reply.text, "tool_calls": []}, tools, asked.step)


def _chosen_move(
    message: dict[str, object], tools: dict[str, Tool], step: int
) -> ToolCall | FinalAnswer:
    kind, chosen = parse_tool_call(message, tools)
    if kind != "tool":
        return FinalAnswer(text=str(chosen), steps=step)
    name, arguments = chosen
    return ToolCall(call_id=f"c{step}", tool=name, args=list(arguments), step=step)


def _told(task: str, results: Sequence[ToolResult]) -> str:
    return f"{task}\n\nTool results so far, in order: {_progress(results)}"


def _progress(results: Sequence[ToolResult]) -> list[dict[str, object]]:
    return [{"tool": result.tool, "ok": result.ok, "output": result.output} for result in results]


def _last_command_failed(results: Sequence[ToolResult]) -> bool:
    ran = (result for result in reversed(results) if result.tool == TOOL_NAME_BASH and result.ok)
    last = next(ran, None)
    if last is None or not isinstance(last.output, Mapping):
        return False
    return int(last.output.get("exit", 0) or 0) != 0
```

**`script.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A model step that calls no model: it makes the tool calls of a script, one for each step."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Mapping, Sequence

from .events import FinalAnswer, ToolCall, ToolResult
from .model_step import ModelStep, answer_text, step_input, stopped_answer, trailing_failures

type Call = tuple[str, Sequence[object]]
type Results = Sequence[ToolResult]
type Script = Callable[[int, Results], Call | None]


def listed(calls: Sequence[Call]) -> Script:
    return lambda step, _results: calls[step] if step < len(calls) else None


def add_then_multiply(step: int, results: Results) -> Call | None:
    if step == 0:
        return "add", [2, 3]
    if step == 1:
        return "mul", [results[-1].output, 4]
    return None


def scripted_step(script: Script = add_then_multiply) -> ModelStep:
    async def model(given: Mapping[str, object]) -> AsyncIterator[ToolCall | FinalAnswer]:
        asked = step_input(given)
        if trailing_failures(asked.results) and not asked.final:
            yield stopped_answer(asked.results, asked.step)
            return
        call = None if asked.final else script(asked.step, asked.results)
        if call is None:
            yield FinalAnswer(text=answer_text(asked.results), steps=asked.step)
            return
        tool, arguments = call
        yield ToolCall(call_id=f"c{asked.step}", tool=tool, args=list(arguments), step=asked.step)

    return model
```

**`test_model_step_wrap_up.py`**. Old:

```python
    results = [{"tool": "bash", "ok": True, "output": {"exit": exit_code, "stdout": ""}}]
```

New:

```python
    ran = {"call_id": "c3", "tool": "bash", "step": 3, "output": {"exit": exit_code, "stdout": ""}}
    results = [ran]
```

**`pyproject.toml`**. The line goes:

```toml
"example_topologies/tool_loop/model_step.py" = ["ANN401"]
```

The format:

```
uv run --locked --extra dev --python 3.12 ruff format example_topologies/tool_loop tests/example_topologies/tool_loop
```

### Content assertions

- `sh -c '! grep -nE "hasattr|\.get\(\"(tool|ok|output|error|step|results)\"" example_topologies/tool_loop/*.py'`
- `sh -c '! grep -nE "^\"(src/substrate/topologies|example_topologies)" pyproject.toml'`
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py example_topologies.tool_loop` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,INP001,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 example_topologies src/substrate/topologies examples` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check example_topologies/tool_loop tests/example_topologies/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/tool_loop tests/test_structure.py tests/scripts/test_run_tool_agent.py` returns 0

## observation contract

The comparison of the records runs both loops on the new step. The tests give it a Responder that calls tools and one that answers in text, after a command that failed and at the end of the budget.

## rules

- 12: a tool call was built in four places, and the first lines of two prompts were written twice.
- 14: `model` names the cases; it was one function of 60 lines.
- 16: a result is a `ToolResult`, as it is on the record, where each reader gave a dict's keys defaults of its own.

## done criteria

No ignore of a code is left for the example topologies, nor for what is left of `src/substrate/topologies/`.

## notes

The input of a step is still recorded and handed over as the dict it was, so a `ModelStep` written by somebody else is given what it was given. `step_input` is how one reads it. A step that is started with nothing, `None`, still begins at step 0 without results.

Three things differ for code that calls these functions itself, because a result now has its type (rule 16). `step_input` gives a `StepInput`, where it gave three values in a tuple. `answer_text`, `stopped_answer`, `trailing_failures` and a `Script` read `result.output`, where they read `result["output"]`. And a result without `call_id`, `tool`, `output` or `step` is refused, where each reader had a default of its own. Nothing in either repository does any of the three but `script.py` and one test, which change here.

`stopped_answer` is given results that end in a failure, and a failed `ToolResult` always holds its error, so the words `tool failed` could not be reached.

With `_LOOP_DISCIPLINE` the one prompt text, the module keeps its one description at the top.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two modules, one concept.

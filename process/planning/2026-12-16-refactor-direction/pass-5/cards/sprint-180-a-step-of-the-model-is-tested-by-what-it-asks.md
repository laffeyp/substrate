---
id: 180
status: superseded
phase: 5
pass_kind: architecture
---

# Sprint 180 — a step of the model is tested by what it asks

Superseded under E5 by cards 1141 and 1142. Build those in order between 179 and 181; do not build this card. `../DECK-recut-180.md` records the recut and independent review.

## scope

`tests/example_topologies/tool_loop/test_model_step.py` tests every case of `model_step`, with stand-ins for native and text tool calls. The three tests of `test_tool_loop.py` that are about the model's step come into it.

## prerequisites

- 179 (writes the steps)
- 076 (`file_and_shell_tools`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `example_topologies/tool_loop/model_step.py`, as card 179 leaves it
- `tests/example_topologies/tool_loop/test_model_step_wrap_up.py` and `test_tool_loop.py`
- `tests/support/model_call_stubs.py`, `recorded_events.py` and `tool_argument_suite.py`
- `research/assay/agency.py`, `score_agency`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the moved tests check is still checked; the notes say where.

## artifact contract

### Files created

- `tests/example_topologies/tool_loop/test_model_step.py`, by `git mv` from `test_model_step_wrap_up.py`

### Files modified

- `tests/example_topologies/tool_loop/test_tool_loop.py`, three tests go

### Edits

```
git mv tests/example_topologies/tool_loop/test_model_step_wrap_up.py tests/example_topologies/tool_loop/test_model_step.py
```

**`test_model_step.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what a model is asked at a step of the tool loop, and what becomes of its reply."""

import pytest

from example_topologies.tool_loop import FinalAnswer, ToolCall, ToolLoop, ToolResult
from example_topologies.tool_loop.model_step import model_step
from research.assay.agency import score_agency
from substrate import RunStatus, read_record
from substrate_language_models.model_call import ModelResponse
from substrate_tools.calculator import CALCULATOR
from tests.support.model_call_stubs import USAGE, Remembers
from tests.support.recorded_events import recorded
from tests.support.tool_argument_suite import file_and_shell_tools

TASK = "add 1 and 1"
UNVERIFIED = "[unverified — last run exited non-zero] "


class CallsTools(Remembers):
    def __init__(self, *messages, text="done"):
        super().__init__(text)
        self._messages = messages
        self.prompts = []
        self.offered = []

    async def achat_tools(self, prompt, tools, *, system=""):
        self.prompts.append(prompt)
        self.offered.append(len(tools))
        return self._messages[min(len(self.prompts), len(self._messages)) - 1]

    async def achat_tools_metered(self, prompt, tools, *, system=""):
        return await self.achat_tools(prompt, tools, system=system), USAGE


class CallsInText:
    def __init__(self):
        self.requests = []
        self.offered = []

    async def respond(self, request):
        self.requests.append(request)
        text = (
            '{"name": "add", "arguments": {"a": 1, "b": 1}}'
            if "Tools you MAY use" in request.prompt
            else "The sum is 2."
        )
        return ModelResponse(text=text, usage=USAGE)


def _call(tool, **arguments):
    return {"content": "", "tool_calls": [{"function": {"name": tool, "arguments": arguments}}]}


def _command(exit_code):
    return ToolResult("c0", "bash", {"exit": exit_code, "stdout": ""}, 0)


async def _step(responder, *results, final=False, tools=CALCULATOR):
    given = {"step": len(results), "results": results, "final": final}
    (event,) = [event async for event in model_step(responder, tools, TASK)(given)]
    return event


async def test_a_tool_the_model_calls_is_the_next_step():
    responder = CallsTools(_call("add", a=1, b=1))

    assert await _step(responder) == ToolCall(call_id="c0", tool="add", args=[1, 1], step=0)
    assert responder.offered == [2]
    assert responder.prompts[0].startswith(f"{TASK}\n\nTool results so far, in order: []\n")


async def test_a_reply_without_a_call_is_the_answer():
    responder = CallsTools({"content": "The sum is 2."})

    assert await _step(responder) == FinalAnswer(text="The sum is 2.", steps=0)


@pytest.mark.parametrize(
    ("reply", "event"),
    [
        (
            '{"name": "add", "arguments": {"a": 1, "b": 1}}',
            ToolCall(call_id="c1", tool="add", args=[1, 1], step=1),
        ),
        ("The sum is 2.", FinalAnswer(text="The sum is 2.", steps=1)),
    ],
)
async def test_a_model_without_tool_calls_names_its_tool_in_text(reply, event):
    responder = Remembers(reply)

    assert await _step(responder, ToolResult("c0", "add", 2, 0)) == event
    (request,) = responder.requests
    assert "Tools you MAY use:" in request.prompt
    assert "[{'tool': 'add', 'ok': True, 'output': 2}]" in request.prompt


async def test_three_failures_in_a_row_end_the_loop_without_the_model():
    failed = [ToolResult(f"c{step}", "add", "", step, False, "no") for step in range(3)]
    responder = CallsTools(_call("add", a=1, b=1))

    event = await _step(responder, *failed)

    assert event == FinalAnswer(text="stopped after 3 failed tool call(s): no", steps=3)
    assert responder.prompts == []


async def test_an_answer_after_a_failed_command_is_asked_for_again(tmp_path):
    tools = file_and_shell_tools(tmp_path)
    responder = CallsTools({"content": "All done."}, _call("bash", cmd="echo ok"))

    event = await _step(responder, _command(3), tools=tools)

    assert event == ToolCall(call_id="c1", tool="bash", args=["echo ok"], step=1)
    first, second = responder.prompts
    assert second.startswith(f"{first}\n\nDO NOT answer yet.")


async def test_an_answer_that_is_repeated_after_a_failed_command_is_marked(tmp_path):
    tools = file_and_shell_tools(tmp_path)
    responder = CallsTools(_call("bash", cmd="exit 3"), {"content": "All done."})
    loop = ToolLoop(
        model_step=model_step(responder, tools, "build it and prove it runs"),
        tools=tools,
        deterministic=False,
        max_steps=6,
    )

    result = await loop.run(tmp_path / "run")

    ran = [event for event in recorded(tmp_path / "run", ToolResult) if event.tool == "bash"]
    assert result.status is RunStatus.FINALISED
    assert ran and ran[-1].output["exit"] == 3
    assert recorded(tmp_path / "run", FinalAnswer) == [
        FinalAnswer(text=f"{UNVERIFIED}All done.", steps=1)
    ]


async def test_an_answer_after_a_command_that_worked_is_not_marked():
    responder = CallsTools({"content": "All done."})

    assert await _step(responder, _command(0)) == FinalAnswer(text="All done.", steps=1)
    assert len(responder.prompts) == 1


@pytest.mark.parametrize("responder", [CallsTools({}, text="It is 2."), Remembers("It is 2.")])
async def test_the_last_answer_is_asked_for_without_tools(responder):
    event = await _step(responder, ToolResult("c0", "add", 2, 0), final=True)

    assert event == FinalAnswer(text="It is 2.", steps=1)
    (request,) = responder.requests
    assert request.prompt.startswith(f"{TASK}\n\nTool results so far, in order: [{{'tool': 'add'")
    assert "no tool can be called" in request.prompt
    assert "Tools you MAY use" not in request.prompt


@pytest.mark.parametrize(("exit_code", "mark"), [(1, UNVERIFIED), (0, "")])
async def test_the_last_answer_is_marked_when_the_last_command_failed(exit_code, mark):
    event = await _step(Remembers("All done."), _command(exit_code), final=True)

    assert event == FinalAnswer(text=f"{mark}All done.", steps=1)


async def test_a_model_that_is_asked_again_mends_its_work(tmp_path):
    tools = file_and_shell_tools(tmp_path)
    responder = CallsTools(
        _call("bash", cmd="exit 3"),
        {"content": "All done."},
        _call("bash", cmd="echo ok"),
        {"content": "Fixed and verified."},
    )
    loop = ToolLoop(
        model_step=model_step(responder, tools, "run it"),
        tools=tools,
        deterministic=False,
        max_steps=8,
    )

    result = await loop.run(tmp_path / "run")

    ran = [result.output["exit"] for result in recorded(tmp_path / "run", ToolResult)]
    score = score_agency(read_record(tmp_path / "run"))
    assert result.status is RunStatus.FINALISED
    assert ran == [3, 0]
    assert recorded(tmp_path / "run", FinalAnswer) == [FinalAnswer("Fixed and verified.", steps=2)]
    assert score.label == "VERIFIED"
    assert score.resilient


@pytest.mark.timeout(15)
@pytest.mark.parametrize("native", [True, False])
async def test_a_model_that_never_stops_calling_is_asked_for_its_answer(tmp_path, native):
    responder = (
        CallsTools(_call("add", a=1, b=1), text="The sum is 2.") if native else CallsInText()
    )
    step = model_step(responder, CALCULATOR, TASK)

    result = await ToolLoop(
        model_step=step, tools=CALCULATOR, deterministic=False, max_steps=2
    ).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert len(recorded(tmp_path, ToolCall)) == 2
    assert responder.offered == ([2, 2] if native else [])
    assert recorded(tmp_path, FinalAnswer) == [FinalAnswer(text="The sum is 2.", steps=2)]
    assert "Tools you MAY use" not in responder.requests[-1].prompt
    assert TASK in responder.requests[-1].prompt
```

**`test_tool_loop.py`**. Three tests go whole, with the two constants above the third:

- `test_refuse_done_when_the_last_run_exited_nonzero`
- `test_reprompt_CONVERTS_an_answer_attempt_into_a_fix`
- `WRAP_UP_REPLY`, `TOOL_LISTING` and `test_wrap_up_calls_the_responder_with_no_tools`

and so do the three imports only they used:

```python
from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage
from example_topologies.tool_loop.model_step import model_step
from example_topologies.tool_loop.topology import ToolLoop
```

### Content assertions

- `sh -c '! grep -nE "achat_tools|model_step" tests/example_topologies/tool_loop/test_tool_loop.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/example_topologies/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,RUF006,PT011 tests/example_topologies/tool_loop/test_model_step.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/example_topologies/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/tool_loop/test_model_step.py tests/example_topologies/tool_loop/test_tool_loop.py` returns 0

## observation contract

The refusal and repair tests run whole loops with real commands. The wrap-up test runs two tool calls with both native and text responders under the original 15-second limit. Each reads its record and checks finalised status.

## rules

- 9: `score_agency` is imported at the top; it was imported inside its test.
- 12: one stand-in calls tools, where three tests had a class of their own.
- 21: a case of the step is tested by one step, and a run is made only where the run is the behavior.

## done criteria

Each case `model` names has a test.

## notes

E5 correction, 2026-12-20: the first build stop found missing whole-loop checks. The refusal still runs the actual failed command and checks its exit code; refusal and repair both retain finalised status. The wrap-up still runs two tool calls for each responder type, retains its 15-second limit and finalised status, and checks the exact final answer, final prompt and offered tools. These whole runs retain `deterministic=False`.

Where the old tests are now. `test_a_wrap_up_after_a_failed_command_is_marked` is `test_the_last_answer_is_marked_when_the_last_command_failed`. `test_refuse_done_when_the_last_run_exited_nonzero` is `test_an_answer_that_is_repeated_after_a_failed_command_is_marked`. `test_reprompt_CONVERTS_an_answer_attempt_into_a_fix` is `test_a_model_that_is_asked_again_mends_its_work`, with both questions to `score_agency`. `test_wrap_up_calls_the_responder_with_no_tools` is `test_the_last_answer_is_asked_for_without_tools`, for a model of either kind, and `test_a_model_that_never_stops_calling_is_asked_for_its_answer`, with the tools it was offered.

`_step` hands over `ToolResult`s, which `convert` takes as they are; a run hands over their dicts, which the whole runs show.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

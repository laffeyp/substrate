---
id: 1141
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1141 — a step of the model is tested by what it asks

## scope

Move `test_model_step_wrap_up.py` to `test_model_step.py` and give it corrected 180's replacement tests. Leave `test_tool_loop.py` unchanged until 1142. Native and text wrap-up each retain two calls under a 15-second limit.

## prerequisites

- 179 (typed model step and existing test input)
- 076 (`file_and_shell_tools`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `example_topologies/tool_loop/model_step.py`
- `tests/example_topologies/tool_loop/test_model_step_wrap_up.py`
- `tests/example_topologies/tool_loop/test_tool_loop.py` (read only)
- `tests/support/model_call_stubs.py`, `recorded_events.py`, `tool_argument_suite.py`
- `research/assay/agency.py`, `score_agency`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- The files under `context_files`.

### Invariants

- Keep corrected 180's actual `exit 3`, refusal and repair integrations, statuses, exact final-answer lists, offered tools and final prompts.
- Keep both native/text two-call integrations and their 15-second limit.
- The three old model-step tests remain until 1142. No runtime code, defaults or records change.

## artifact contract

### Files created

- `tests/example_topologies/tool_loop/test_model_step.py`, moved from `test_model_step_wrap_up.py`.

### Files modified

- Only the moved file.

### Edits

From the substrate root:

```sh
test ! -e tests/example_topologies/tool_loop/test_model_step.py
git mv tests/example_topologies/tool_loop/test_model_step_wrap_up.py tests/example_topologies/tool_loop/test_model_step.py
```

Old whole file, lines 1–29 at `e95fa342`, as 178 and 179 leave it:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""At the step budget the model's last answer keeps the mark for an unverified run."""

from __future__ import annotations

import pytest

from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage
from example_topologies.tool_loop.events import FinalAnswer
from example_topologies.tool_loop.model_step import model_step


class _Done:
    async def respond(self, request: ModelRequest) -> ModelResponse:
        return ModelResponse(text="All done.", usage=ModelUsage("stub", 1, 1, 0, True))


@pytest.mark.parametrize(
    ("exit_code", "expected"),
    [(1, "[unverified — last run exited non-zero] All done."), (0, "All done.")],
)
async def test_a_wrap_up_after_a_failed_command_is_marked(exit_code: int, expected: str) -> None:
    ran = {"call_id": "c3", "tool": "bash", "step": 3, "output": {"exit": exit_code, "stdout": ""}}
    results = [ran]
    step = model_step(_Done(), {}, "build it")
    (answer,) = [event async for event in step({"step": 4, "results": results, "final": True})]
    assert isinstance(answer, FinalAnswer)
    assert answer.text == expected
```

The old EOF is one newline after the final assertion. Replace the whole moved file with:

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

EOF is exactly one newline after the last assertion, with no blank line. Format before checking:

```sh
uv run --locked --extra dev --python 3.12 ruff format tests/example_topologies/tool_loop/test_model_step.py
```

### Content assertions

Each returns 0:

```sh
test -s tests/example_topologies/tool_loop/test_model_step.py
git diff --exit-code HEAD -- tests/example_topologies/tool_loop/test_tool_loop.py
```

### Command exit codes

Each returns 0:

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/example_topologies/tool_loop/test_model_step.py
uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/example_topologies/tool_loop/test_model_step.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/example_topologies/tool_loop/test_model_step.py
uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/tool_loop/test_model_step.py tests/example_topologies/tool_loop/test_tool_loop.py tests/test_structure.py
```

## observation contract

The refusal and repair integrations run real shell commands. Native and text wrap-up each run two calls and check their final answer and status. Pytest also runs the old tests during this stage.

## done criteria

The moved module passes while all three old tests remain intact.

## notes

Rule 12 reuses `Remembers`, `USAGE`, `recorded`, `file_and_shell_tools`, `score_agency`, the public `model_step`, `ToolLoop` and event types. Stand-ins replace only the model. Tests exercise public behavior (rule 21). The replacement module is corrected 180's text. The old wrap-up check moves to `test_the_last_answer_is_marked_when_the_last_command_failed`; 1142 removes the other three old locations after this card passes. INP001 is excluded because tests are not packages.

Commit through the normal hook after all checks pass. `git mv` already staged the old path's removal:

```sh
git add tests/example_topologies/tool_loop/test_model_step.py
git -c core.hooksPath=.githooks commit -m "pass 5, card 1141: test the model step through its requests"
```

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context names source and existing helpers.
- [x] Signal contract is behavior-preserving.
- [x] Assertions and commands pass only on exit 0.
- [x] Observation contract preserves the integrations.
- [x] One moved file, one concept.

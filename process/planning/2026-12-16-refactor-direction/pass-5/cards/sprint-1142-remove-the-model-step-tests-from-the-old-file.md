---
id: 1142
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1142 — remove the model-step tests from the old file

## scope

Remove the three model-step tests, their three imports and two constants from `tests/example_topologies/tool_loop/test_tool_loop.py` after 1141 passes. Keep all other tests and assertions. The moved behaviors remain in `test_model_step.py`.

## prerequisites

- 1141 (the replacement tests pass before the old locations go)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/example_topologies/tool_loop/test_tool_loop.py`, unchanged by 1141
- `tests/example_topologies/tool_loop/test_model_step.py`, as 1141 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- The files under `context_files`.

### Invariants

- Refusal still executes `exit 3` and checks its result; repair still checks `[3, 0]`, finalised status, the final answer, VERIFIED and resilient.
- Native and text wrap-up each retain two calls, the 15-second limit, offered-tool counts, finalised status, the exact final answer and the final prompt checks.
- No other test, assertion or marker changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/example_topologies/tool_loop/test_tool_loop.py`

### Edits

Line numbers are from `e95fa342`, unchanged by 1141. Run commands from the substrate root.

1. Lines 8–10, old:

```python
from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage
from example_topologies.tool_loop.model_step import model_step
from example_topologies.tool_loop.topology import ToolLoop
```

New: empty text. The retained adjacent lines become:

```python
from substrate_tools.calculator import CALCULATOR
from substrate.record.record_reader import read_record
```

2. Lines 143–238, old, including two blank lines after the final assertion:

```python
async def test_refuse_done_when_the_last_run_exited_nonzero(tmp_path):
    class _Stub:
        def __init__(self) -> None:
            self.n = 0

        async def achat_tools(self, prompt: str, tools: list) -> dict:  # noqa: ANN001, ARG002
            self.n += 1
            if self.n == 1:
                return {
                    "content": "",
                    "tool_calls": [{"function": {"name": "bash", "arguments": {"cmd": "exit 3"}}}],
                }
            return {"content": "All done — the program works great."}

        async def achat_tools_metered(
            self, prompt: str, tools: list, *, system: str = ""
        ) -> tuple[dict, ModelUsage]:  # noqa: ANN001, ARG002
            message = await self.achat_tools(prompt, tools)
            return message, ModelUsage(
                model="stub",
                prompt_tokens=len(prompt.split()),
                completion_tokens=len(str(message.get("content", "")).split()),
                wall_ms=0,
                estimated=True,
            )

    result = await Runtime(tmp_path / "run").run(
        ToolLoop(
            model_step=model_step(_Stub(), SUITE, "build it and prove it runs"),
            tools=SUITE,
            deterministic=False,
            max_steps=6,
        )
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    bash = [e for e in envs if e["kind"] == "ToolResult" and e["payload"]["tool"] == "bash"]
    assert bash and bash[-1]["payload"]["output"]["exit"] == 3
    finals = [e for e in envs if e["kind"] == "FinalAnswer"]
    assert finals and "unverified" in finals[-1]["payload"]["text"].lower()


async def test_reprompt_CONVERTS_an_answer_attempt_into_a_fix(tmp_path):
    from research.assay.agency import score_agency

    class _Stub:
        def __init__(self) -> None:
            self.n = 0

        async def achat_tools(self, prompt: str, tools: list) -> dict:  # noqa: ANN001, ARG002
            self.n += 1
            if self.n == 1:
                return {
                    "tool_calls": [{"function": {"name": "bash", "arguments": {"cmd": "exit 3"}}}]
                }
            if self.n == 2:
                return {"content": "All done."}
            if self.n == 3:
                return {
                    "tool_calls": [{"function": {"name": "bash", "arguments": {"cmd": "echo ok"}}}]
                }
            return {"content": "Fixed and verified — it runs cleanly now."}

        async def achat_tools_metered(
            self, prompt: str, tools: list, *, system: str = ""
        ) -> tuple[dict, ModelUsage]:  # noqa: ANN001, ARG002
            message = await self.achat_tools(prompt, tools)
            return message, ModelUsage(
                model="stub",
                prompt_tokens=len(prompt.split()),
                completion_tokens=len(str(message.get("content", "")).split()),
                wall_ms=0,
                estimated=True,
            )

    result = await Runtime(tmp_path / "run").run(
        ToolLoop(
            model_step=model_step(_Stub(), SUITE, "run it, fix it, verify"),
            tools=SUITE,
            deterministic=False,
            max_steps=8,
        )
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    bash = [
        e["payload"]["output"]["exit"]
        for e in envs
        if e["kind"] == "ToolResult" and e["payload"]["tool"] == "bash"
    ]
    assert bash == [3, 0]
    finals = [e for e in envs if e["kind"] == "FinalAnswer"]
    assert finals and "unverified" not in finals[-1]["payload"]["text"].lower()
    assert score_agency(envs).label == "VERIFIED" and score_agency(envs).resilient


```

New: empty text. Keep exactly two blank lines between the retained boundaries:

```python
    assert f.read_text(encoding="utf-8") == "v1"


def test_edit_file_replace_all_is_the_explicit_opt_out_for_renames(tmp_path):
```

3. Lines 312–365, old tail through EOF:

```python
    assert not [e for e in envs if e["kind"] == "substrate.ProducerEmittedInvalidEvent"]


WRAP_UP_REPLY = "wrapped up: the sum is 2"
TOOL_LISTING = "Tools you MAY use"


@pytest.mark.timeout(15)
@pytest.mark.parametrize("native", [True, False])
async def test_wrap_up_calls_the_responder_with_no_tools(tmp_path, native):
    offered: list[int] = []
    requests: list[ModelRequest] = []

    class _Text:
        async def respond(self, request: ModelRequest) -> ModelResponse:
            requests.append(request)
            usage = ModelUsage("stub", 1, 1, 0, True)
            if TOOL_LISTING in request.prompt:
                return ModelResponse('{"name": "add", "arguments": {"a": 1, "b": 1}}', usage)
            return ModelResponse(WRAP_UP_REPLY, usage)

    class _Native(_Text):
        async def achat_tools(self, prompt: str, tools: list) -> dict:  # noqa: ANN001, ARG002
            offered.append(len(tools))
            return {
                "content": "",
                "tool_calls": [{"function": {"name": "add", "arguments": {"a": 1, "b": 1}}}],
            }

        async def achat_tools_metered(
            self,
            prompt: str,
            tools: list,
            *,
            system: str = "",  # noqa: ANN001, ARG002
        ) -> tuple[dict, ModelUsage]:
            return await self.achat_tools(prompt, tools), ModelUsage("stub", 1, 1, 0, True)

    result = await Runtime(tmp_path / "run").run(
        ToolLoop(
            model_step=model_step(_Native() if native else _Text(), CALCULATOR, "add 1 and 1"),
            tools=CALCULATOR,
            deterministic=False,
            max_steps=2,
        )
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    finals = [e for e in envs if e["kind"] == "FinalAnswer"]
    assert [e["payload"]["text"] for e in finals] == [WRAP_UP_REPLY]
    assert len([e for e in envs if e["kind"] == "ToolCall"]) == 2
    assert TOOL_LISTING not in requests[-1].prompt
    assert "add 1 and 1" in requests[-1].prompt
    assert offered == ([2, 2] if native else [])
```

New tail through EOF:

```python
    assert not [e for e in envs if e["kind"] == "substrate.ProducerEmittedInvalidEvent"]
```

EOF is exactly one newline after that assertion; no blank line follows. Run the formatter before the format check:

```sh
uv run --locked --extra dev --python 3.12 ruff format tests/example_topologies/tool_loop/test_tool_loop.py
```

### Content assertions

Each returns 0:

```sh
sh -c '! grep -nE "achat_tools|model_step" tests/example_topologies/tool_loop/test_tool_loop.py'
git diff --exit-code HEAD -- tests/example_topologies/tool_loop/test_model_step.py
```

### Command exit codes

Each returns 0:

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/example_topologies/tool_loop/test_tool_loop.py tests/example_topologies/tool_loop/test_model_step.py
uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/example_topologies/tool_loop/test_model_step.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/example_topologies/tool_loop/test_tool_loop.py tests/example_topologies/tool_loop/test_model_step.py
uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/tool_loop/test_model_step.py tests/example_topologies/tool_loop/test_tool_loop.py tests/test_structure.py
```

Cards 181–182 finish the remaining old test bodies; this card does not remove their existing ignores. The finished model-step file receives the isolated check; INP001 does not apply to tests.

## observation contract

The affected pytest pair runs the real refusal and repair commands and both native/text two-call wrap-up integrations.

## done criteria

The files have corrected 180's final allocation of tests, and the old file ends with exactly one newline.

## notes

Rule 12 uses the tests and helpers written by 1141. No new function or class is written here. No behavior is discarded under C12: this completes the move after destination checks pass. Refusal maps to `test_an_answer_that_is_repeated_after_a_failed_command_is_marked`; repair to `test_a_model_that_is_asked_again_mends_its_work`; wrap-up to `test_the_last_answer_is_asked_for_without_tools` and `test_a_model_that_never_stops_calling_is_asked_for_its_answer`.

After checks pass, commit only this file through the normal hook:

```sh
git add tests/example_topologies/tool_loop/test_tool_loop.py
git -c core.hooksPath=.githooks commit -m "pass 5, card 1142: remove the moved model-step tests"
```

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context names both sides of the move.
- [x] Signal contract is behavior-preserving.
- [x] Assertions and commands pass only on exit 0.
- [x] Observation contract preserves the integrations.
- [x] One file, one concept.

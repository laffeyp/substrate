# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tool-using loop — CI structural + determinism tests (Wave 14).

Covers the three behaviors the loop is built around: the model -> tool -> model chain with the
result fed back in; a failed tool surfacing as a typed observation (not a crash); and the step
budget ending the run on a FinalAnswer rather than a silent stop.
"""

import pytest

from examples.tool_loop import calculator
from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.agents.tool_loop.model_step import model_step
from substrate.agents.tool_loop.topology import tool_loop_topology
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.record_views.divergence import first_divergence
from tests.support.tool_loop import SUITE, scripted_loop


@pytest.mark.timeout(15)
async def test_tool_loop_runs_to_final_answer(tmp_path):
    result = await Runtime(tmp_path / "run").run(scripted_loop())
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    calls = [e for e in envs if e["kind"] == "ToolCall"]
    results = [e for e in envs if e["kind"] == "ToolResult"]
    finals = [e for e in envs if e["kind"] == "FinalAnswer"]
    assert [c["payload"]["tool"] for c in calls] == ["add", "mul"]
    assert [r["payload"]["output"] for r in results] == [5, 20]
    assert all(r["payload"]["ok"] for r in results)
    assert len(finals) == 1 and finals[0]["payload"]["text"] == "20"
    assert calls[1]["payload"]["args"] == [5, 4]
    continued = [
        e
        for e in envs
        if e["kind"] == "substrate.TriggerFired" and e["payload"].get("trigger_id") == "continue"
    ]
    assert len(continued) == 2
    assert envs[-1]["kind"] == "substrate.RunFinalised"


@pytest.mark.timeout(15)
async def test_failed_tool_is_an_observation_not_a_crash(tmp_path):
    result = await Runtime(tmp_path / "run").run(scripted_loop(script=[("divide", [1, 0])]))
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    bad = [e for e in envs if e["kind"] == "ToolResult" and not e["payload"]["ok"]]
    assert len(bad) == 1 and "unknown tool 'divide'" in bad[0]["payload"]["error"]
    finals = [e for e in envs if e["kind"] == "FinalAnswer"]
    assert len(finals) == 1 and "stopped" in finals[0]["payload"]["text"]
    assert not [e for e in envs if e["kind"] == "substrate.ProducerFailed"]


@pytest.mark.timeout(15)
async def test_step_budget_ends_on_a_final_answer(tmp_path):
    result = await Runtime(tmp_path / "run").run(
        scripted_loop(script=[("add", [1, 1])] * 9, max_steps=3)
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    calls = [e for e in envs if e["kind"] == "ToolCall"]
    finals = [e for e in envs if e["kind"] == "FinalAnswer"]
    assert len(calls) == 3
    assert len(finals) == 1
    assert envs[-1]["kind"] == "substrate.RunFinalised"


@pytest.mark.timeout(15)
async def test_tool_loop_is_deterministic(tmp_path):
    await Runtime(tmp_path / "a").run(scripted_loop())
    await Runtime(tmp_path / "b").run(scripted_loop())
    assert first_divergence(tmp_path / "a", tmp_path / "b") is None


@pytest.mark.timeout(20)
async def test_real_tools_run_and_errors_stay_observations(tmp_path):
    f = tmp_path / "work.txt"
    result = await Runtime(tmp_path / "run").run(
        scripted_loop(
            tools=SUITE,
            deterministic=False,
            max_steps=8,
            script=[
                ("write_file", [str(f), "alpha\nbeta\n"]),
                ("read_file", [str(f)]),
                ("edit_file", [str(f), "beta", "BETA"]),
                ("read_file", [str(f)]),
                ("edit_file", [str(f), "nope", "x"]),
            ],
        )
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    results = [e for e in envs if e["kind"] == "ToolResult"]
    reads = [
        r["payload"]["output"]
        for r in results
        if r["payload"]["tool"] == "read_file" and r["payload"]["ok"]
    ]
    assert reads == ["1\talpha\n2\tbeta", "1\talpha\n2\tBETA"]
    bad = [r for r in results if not r["payload"]["ok"]]
    assert len(bad) == 1 and "search text not found" in bad[0]["payload"]["error"]
    assert not [e for e in envs if e["kind"] == "substrate.ProducerFailed"]


@pytest.mark.timeout(20)
async def test_edit_file_rejects_ambiguous_match_instead_of_mis_splicing(tmp_path):
    f = tmp_path / "code.py"
    original = "x = 1\ny = x = 12\n"
    f.write_text(original, encoding="utf-8")
    result = await Runtime(tmp_path / "run").run(
        scripted_loop(
            tools=SUITE,
            deterministic=False,
            max_steps=4,
            script=[("edit_file", [str(f), "x = 1", "x = 99"])],
        )
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    results = [e for e in envs if e["kind"] == "ToolResult"]
    bad = [r for r in results if not r["payload"]["ok"]]
    assert len(bad) == 1 and "not unique" in bad[0]["payload"]["error"]
    assert f.read_text(encoding="utf-8") == original
    assert not [e for e in envs if e["kind"] == "substrate.ProducerFailed"]


async def test_consecutive_rewrite_of_the_same_file_is_a_typed_observation_not_a_spin(tmp_path):
    f = tmp_path / "app.py"
    result = await Runtime(tmp_path / "run").run(
        scripted_loop(
            tools=SUITE,
            deterministic=False,
            max_steps=4,
            script=[("write_file", [str(f), "v1"]), ("write_file", [str(f), "v2"])],
        )
    )
    assert result.status == "finalised"
    results = [e for e in read_record(tmp_path / "run") if e["kind"] == "ToolResult"]
    assert results[0]["payload"]["ok"] is True
    assert results[1]["payload"]["ok"] is False
    assert "verify" in results[1]["payload"]["error"] or "run" in results[1]["payload"]["error"]
    assert f.read_text(encoding="utf-8") == "v1"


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
        tool_loop_topology(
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
        tool_loop_topology(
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


def test_edit_file_replace_all_is_the_explicit_opt_out_for_renames(tmp_path):
    from substrate.agents.tools.file_tools import EditFile
    from substrate.agents.testing.tool_arguments import positional

    def edit(a):
        return SUITE["edit_file"].run(positional(EditFile, a))

    f = tmp_path / "code.py"
    f.write_text("old = 1\nold = old + old\n", encoding="utf-8")
    import pytest as _pytest

    with _pytest.raises(ValueError, match="not unique"):
        edit([str(f), "old", "new"])
    assert f.read_text(encoding="utf-8") == "old = 1\nold = old + old\n"
    assert edit([str(f), "old", "new", True]) == f"edited {f} (4 replacements)"
    assert f.read_text(encoding="utf-8") == "new = 1\nnew = new + new\n"


def test_edit_file_stringified_false_does_not_enable_replace_all(tmp_path):
    import pytest as _pytest

    from substrate.agents.tools.file_tools import EditFile
    from substrate.agents.testing.tool_arguments import positional

    def edit(a):
        return SUITE["edit_file"].run(positional(EditFile, a))

    f = tmp_path / "code.py"
    original = "old = 1\nold = old\n"
    for falsey in ("false", "False", "0", "no", "", "off"):
        f.write_text(original, encoding="utf-8")
        with _pytest.raises(ValueError, match="not unique"):
            edit([str(f), "old", "new", falsey])
        assert f.read_text(encoding="utf-8") == original
    assert edit([str(f), "old", "new", "true"]) == f"edited {f} (3 replacements)"
    assert f.read_text(encoding="utf-8") == "new = 1\nnew = new\n"


@pytest.mark.timeout(20)
async def test_under_specified_tool_call_is_a_clear_typed_error(tmp_path):
    result = await Runtime(tmp_path / "run").run(
        scripted_loop(
            tools=SUITE,
            deterministic=False,
            max_steps=4,
            script=[("write_file", [str(tmp_path / "x.txt")])],
        )
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    bad = [e for e in envs if e["kind"] == "ToolResult" and not e["payload"]["ok"]]
    assert len(bad) == 1
    err = bad[0]["payload"]["error"]
    assert "missing required argument(s): text" in err and "IndexError" not in err
    assert not [e for e in envs if e["kind"] == "substrate.ProducerFailed"]


@pytest.mark.timeout(15)
async def test_non_encodable_tool_output_is_an_observation_not_an_emit_crash(tmp_path):
    from substrate.agents.tools.tool import Tool
    from examples.tool_loop.calculator import CALCULATOR

    suite = dict(CALCULATOR)
    suite["rogue"] = Tool(
        "rogue", "rogue() -> a non-encodable NaN", False, lambda a, ctx=None: float("nan")
    )
    result = await Runtime(tmp_path / "run").run(
        scripted_loop(tools=suite, deterministic=False, script=[("rogue", [])])
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    bad = [e for e in envs if e["kind"] == "ToolResult" and not e["payload"]["ok"]]
    assert len(bad) == 1
    assert not [e for e in envs if e["kind"] == "substrate.ProducerFailed"]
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
        tool_loop_topology(
            model_step=model_step(
                _Native() if native else _Text(), calculator.CALCULATOR, "add 1 and 1"
            ),
            tools=calculator.CALCULATOR,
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

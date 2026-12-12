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
    # model -> tool -> model chain: add(2,3)=5, then mul(5,4)=20, then answer "20".
    assert [c["payload"]["tool"] for c in calls] == ["add", "mul"]
    assert [r["payload"]["output"] for r in results] == [5, 20]
    assert all(r["payload"]["ok"] for r in results)
    assert len(finals) == 1 and finals[0]["payload"]["text"] == "20"
    # the result was fed back: the second call multiplied the first tool's output, not a constant.
    assert calls[1]["payload"]["args"] == [5, 4]
    # the continue Trigger re-fired the model once per ToolResult, bounded — no runaway.
    continued = [
        e
        for e in envs
        if e["kind"] == "substrate.TriggerFired" and e["payload"].get("trigger_id") == "continue"
    ]
    assert len(continued) == 2
    assert envs[-1]["kind"] == "substrate.RunFinalised"


@pytest.mark.timeout(15)
async def test_failed_tool_is_an_observation_not_a_crash(tmp_path):
    # the model calls a tool that does not exist; the run must NOT crash — the failure comes back
    # as a typed ToolResult the model reads, and the model answers citing it.
    result = await Runtime(tmp_path / "run").run(scripted_loop(script=[("divide", [1, 0])]))
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    bad = [e for e in envs if e["kind"] == "ToolResult" and not e["payload"]["ok"]]
    assert len(bad) == 1 and "unknown tool 'divide'" in bad[0]["payload"]["error"]
    finals = [e for e in envs if e["kind"] == "FinalAnswer"]
    assert len(finals) == 1 and "stopped" in finals[0]["payload"]["text"]
    # no Producer failed: the error stayed on the typed-event path, never an exception.
    assert not [e for e in envs if e["kind"] == "substrate.ProducerFailed"]


@pytest.mark.timeout(15)
async def test_step_budget_ends_on_a_final_answer(tmp_path):
    # a model that would never stop (always calls a tool) is capped at max_steps and the run still
    # ends cleanly on a FinalAnswer (the graceful-budget behavior), not a silent quiescence stop.
    result = await Runtime(tmp_path / "run").run(
        scripted_loop(script=[("add", [1, 1])] * 9, max_steps=3)
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    calls = [e for e in envs if e["kind"] == "ToolCall"]
    finals = [e for e in envs if e["kind"] == "FinalAnswer"]
    assert len(calls) == 3  # capped at the budget, not 9
    assert len(finals) == 1  # and it still produced a final answer
    assert envs[-1]["kind"] == "substrate.RunFinalised"


@pytest.mark.timeout(15)
async def test_tool_loop_is_deterministic(tmp_path):
    await Runtime(tmp_path / "a").run(scripted_loop())
    await Runtime(tmp_path / "b").run(scripted_loop())
    assert first_divergence(tmp_path / "a", tmp_path / "b") is None


@pytest.mark.timeout(20)
async def test_real_tools_run_and_errors_stay_observations(tmp_path):
    # the real tool suite (write / read / surgical edit_file) runs through the SAME loop. The
    # edit_file actually mutates the file — the line-numbered read-back proves it (line 2 beta ->
    # BETA) — and a bad edit comes back as a typed ToolResult(ok=False), never a crash. The suite
    # has side-effecting tools, so the run is deterministic=False (still a real, inspectable
    # record).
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
                ("edit_file", [str(f), "nope", "x"]),  # search not found -> typed failure
            ],
        )
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    results = [e for e in envs if e["kind"] == "ToolResult"]
    # the surgical edit took effect end-to-end: the second read sees BETA on line 2, not beta.
    # read_file is now line-numbered ("<n>\t<line>", canonical `read`), so the mutation is visible
    # AND line-addressable.
    reads = [
        r["payload"]["output"]
        for r in results
        if r["payload"]["tool"] == "read_file" and r["payload"]["ok"]
    ]
    assert reads == ["1\talpha\n2\tbeta", "1\talpha\n2\tBETA"]
    # the bad edit is a typed observation, not a crash; no Producer failed.
    bad = [r for r in results if not r["payload"]["ok"]]
    assert len(bad) == 1 and "search text not found" in bad[0]["payload"]["error"]
    assert not [e for e in envs if e["kind"] == "substrate.ProducerFailed"]


@pytest.mark.timeout(20)
async def test_edit_file_rejects_ambiguous_match_instead_of_mis_splicing(tmp_path):
    # reproduce-then-kill (audit round-1 headline; KIT_DIARY #15): a non-unique `search` must be a
    # typed ToolResult(ok=False), NEVER a silent first-occurrence edit of the wrong region. Here
    # `x = 1` also appears inside `x = 12` — a first-occurrence `.replace(..., 1)` would corrupt one
    # of them and report success. The uniqueness guard rejects it and leaves the file UNTOUCHED.
    f = tmp_path / "code.py"
    original = "x = 1\ny = x = 12\n"  # "x = 1" occurs twice (once as a prefix of "x = 12")
    f.write_text(original, encoding="utf-8")
    result = await Runtime(tmp_path / "run").run(
        scripted_loop(
            tools=SUITE,
            deterministic=False,
            max_steps=4,
            script=[("edit_file", [str(f), "x = 1", "x = 99"])],  # AMBIGUOUS -> must reject
        )
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    results = [e for e in envs if e["kind"] == "ToolResult"]
    bad = [r for r in results if not r["payload"]["ok"]]
    assert len(bad) == 1 and "not unique" in bad[0]["payload"]["error"]
    # the file on disk is byte-identical to before — no wrong-region splice happened.
    assert f.read_text(encoding="utf-8") == original
    assert not [e for e in envs if e["kind"] == "substrate.ProducerFailed"]


async def test_consecutive_rewrite_of_the_same_file_is_a_typed_observation_not_a_spin(tmp_path):
    # reproduce-then-kill (arena, 2026-07-02): a strong model, told in-prompt not to, re-wrote the
    # SAME file 16x without ever running it. A prompt is a request; the loop ENFORCES — a second
    # consecutive write to the same file with no run/read between comes back ok=False, redirecting
    # to verification.
    f = tmp_path / "app.py"
    result = await Runtime(tmp_path / "run").run(
        scripted_loop(
            tools=SUITE,
            deterministic=False,
            max_steps=4,
            script=[("write_file", [str(f), "v1"]), ("write_file", [str(f), "v2"])],  # 2nd = spin
        )
    )
    assert result.status == "finalised"
    results = [e for e in read_record(tmp_path / "run") if e["kind"] == "ToolResult"]
    assert results[0]["payload"]["ok"] is True  # first write lands
    assert results[1]["payload"]["ok"] is False  # second consecutive write is refused
    assert "verify" in results[1]["payload"]["error"] or "run" in results[1]["payload"]["error"]
    assert f.read_text(encoding="utf-8") == "v1"  # the spin write never touched the file


async def test_refuse_done_when_the_last_run_exited_nonzero(tmp_path):
    # R-11a: externalize the verify policy the model may not hold. A model that RAN a failing
    # command and then tries to declare success must not have "done" laundered — the loop re-prompts
    # once, and if it STILL insists the FinalAnswer is marked [unverified] so the record can't claim
    # success over a real exit != 0. Deterministic: a stub achat_tools responder (no live model, no
    # luck).
    class _Stub:
        def __init__(self) -> None:
            self.n = 0

        async def achat_tools(self, prompt: str, tools: list) -> dict:  # noqa: ANN001, ARG002
            self.n += 1
            if self.n == 1:  # first turn: run a command that FAILS (exit 3)
                return {
                    "content": "",
                    "tool_calls": [{"function": {"name": "bash", "arguments": {"cmd": "exit 3"}}}],
                }
            return {"content": "All done — the program works great."}  # then insist it's done

        async def achat_tools_metered(
            self, prompt: str, tools: list, *, system: str = ""
        ) -> tuple[dict, ModelUsage]:  # noqa: ANN001, ARG002
            # OllamaResponder (the only real native-tool driver) carries BOTH achat_tools and its
            # metered sibling, so this faithful double does too — ToolCallingResponder names both.
            # tool_loop's native branch calls only achat_tools; the metered method exists for
            # Protocol faithfulness, with the word-count usage stand-in call_responder_metered uses.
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
    assert bash and bash[-1]["payload"]["output"]["exit"] == 3  # the failing run is on the record
    finals = [e for e in envs if e["kind"] == "FinalAnswer"]
    # the model insisted "done"; the harness refused to launder it — the claim is marked unverified.
    assert finals and "unverified" in finals[-1]["payload"]["text"].lower()


async def test_reprompt_CONVERTS_an_answer_attempt_into_a_fix(tmp_path):
    # R-11a conversion path (the branch the test above does NOT cover): a model runs a FAILING
    # command, tries to declare done, gets re-prompted — and this time RESPONDS with a tool call
    # that fixes it. The loop must CONTINUE (not halt), the fix must run clean, and the final answer
    # must be clean (no [unverified]). Deterministic: a stub that fails, answers, then on the
    # re-prompt runs a passing cmd.
    from research.assay.agency import score_agency

    class _Stub:
        def __init__(self) -> None:
            self.n = 0

        async def achat_tools(self, prompt: str, tools: list) -> dict:  # noqa: ANN001, ARG002
            self.n += 1
            if self.n == 1:  # run a failing command
                return {
                    "tool_calls": [{"function": {"name": "bash", "arguments": {"cmd": "exit 3"}}}]
                }
            if self.n == 2:  # try to declare done over the failure -> triggers the re-prompt
                return {"content": "All done."}
            if self.n == 3:  # the re-prompt CONVERTS: respond with a fix that runs clean
                return {
                    "tool_calls": [{"function": {"name": "bash", "arguments": {"cmd": "echo ok"}}}]
                }
            return {"content": "Fixed and verified — it runs cleanly now."}

        async def achat_tools_metered(
            self, prompt: str, tools: list, *, system: str = ""
        ) -> tuple[dict, ModelUsage]:  # noqa: ANN001, ARG002
            # OllamaResponder (the only real native-tool driver) carries BOTH achat_tools and its
            # metered sibling, so this faithful double does too — ToolCallingResponder names both.
            # tool_loop's native branch calls only achat_tools; the metered method exists for
            # Protocol faithfulness, with the word-count usage stand-in call_responder_metered uses.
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
    assert bash == [3, 0]  # failed first, then the re-prompt drove a clean run
    finals = [e for e in envs if e["kind"] == "FinalAnswer"]
    assert finals and "unverified" not in finals[-1]["payload"]["text"].lower()  # honest, clean
    # the trajectory is VERIFIED: ran, recovered from the failure, saw exit 0.
    assert score_agency(envs).label == "VERIFIED" and score_agency(envs).resilient


def test_edit_file_replace_all_is_the_explicit_opt_out_for_renames(tmp_path):
    # unique-or-error stays the DEFAULT (the mis-splice guard above); replace_all=true is the
    # explicit opt-out for a deliberate rename-everywhere (Claude Code parity). The uniqueness
    # safety is only waived when the caller asks for it, and the count is reported honestly.
    from substrate.agents.tools.file_tools import EditFile
    from substrate.agents.testing.tool_arguments import positional

    def edit(a):
        return SUITE["edit_file"].run(positional(EditFile, a))

    f = tmp_path / "code.py"
    f.write_text("old = 1\nold = old + old\n", encoding="utf-8")  # "old" appears 4x
    # without replace_all a non-unique search still errors and leaves the file untouched.
    import pytest as _pytest

    with _pytest.raises(ValueError, match="not unique"):
        edit([str(f), "old", "new"])
    assert f.read_text(encoding="utf-8") == "old = 1\nold = old + old\n"
    # with replace_all=true every occurrence is renamed and the count is reported.
    assert edit([str(f), "old", "new", True]) == f"edited {f} (4 replacements)"
    assert f.read_text(encoding="utf-8") == "new = 1\nnew = new + new\n"


def test_edit_file_stringified_false_does_not_enable_replace_all(tmp_path):
    # reproduce-then-kill (adversarial review, 2026-07-01): small models stringify scalars, and
    # bool("false") is True — a naive bool(arg) would read replace_all="false" as True and DISABLE
    # the unique-or-error guard (the destructive mis-splice class). The falsey spellings must stay
    # False.
    import pytest as _pytest

    from substrate.agents.tools.file_tools import EditFile
    from substrate.agents.testing.tool_arguments import positional

    def edit(a):
        return SUITE["edit_file"].run(positional(EditFile, a))

    f = tmp_path / "code.py"
    original = "old = 1\nold = old\n"  # "old" is non-unique
    for falsey in ("false", "False", "0", "no", "", "off"):
        f.write_text(original, encoding="utf-8")
        with _pytest.raises(ValueError, match="not unique"):
            edit([str(f), "old", "new", falsey])  # must NOT replace-all
        assert f.read_text(encoding="utf-8") == original  # untouched
    # a truthy string still enables it (a model that stringifies `true`); "old" occurs 3x.
    assert edit([str(f), "old", "new", "true"]) == f"edited {f} (3 replacements)"
    assert f.read_text(encoding="utf-8") == "new = 1\nnew = new\n"


@pytest.mark.timeout(20)
async def test_under_specified_tool_call_is_a_clear_typed_error(tmp_path):
    # surfaced by a live llama3.2:1b run: the model re-called write_file with NO args and the tool
    # body threw a raw IndexError. It was caught (typed ok=False, no crash) but the message was
    # useless to the model. A missing required arg must now be a CLEAR, actionable typed error.
    result = await Runtime(tmp_path / "run").run(
        scripted_loop(
            tools=SUITE,
            deterministic=False,
            max_steps=4,
            script=[("write_file", [str(tmp_path / "x.txt")])],  # missing `text`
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
    # review #51 finding 2: a tool returning a non-RFC-8785-encodable value (a set) must come back
    # as ToolResult(ok=False), NOT crash the Producer at emit. The loop pre-validates the output
    # inside the try (canonical_bytes), so output-encodability is covered, not just tool exceptions.
    from substrate.agents.tools.tool import Tool
    from examples.tool_loop.calculator import CALCULATOR

    suite = dict(CALCULATOR)
    # NaN is valid Python but NOT RFC-8785-encodable (JCS rejects it) — and unlike a set, msgspec
    # won't silently coerce it to something encodable. The exact "non-encodable output" case.
    suite["rogue"] = Tool(
        "rogue", "rogue() -> a non-encodable NaN", False, lambda a, ctx=None: float("nan")
    )
    result = await Runtime(tmp_path / "run").run(
        scripted_loop(tools=suite, deterministic=False, script=[("rogue", [])])
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    bad = [e for e in envs if e["kind"] == "ToolResult" and not e["payload"]["ok"]]
    assert len(bad) == 1  # the non-encodable return became a typed failure...
    assert not [e for e in envs if e["kind"] == "substrate.ProducerFailed"]  # ...not an emit crash
    assert not [
        e for e in envs if e["kind"] == "substrate.ProducerEmittedInvalidEvent"
    ]  # nor at emit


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

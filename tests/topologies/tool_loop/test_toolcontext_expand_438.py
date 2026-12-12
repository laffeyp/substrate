# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 438 — the producer builds a `ToolContext` per call and passes it as the body's second
argument. This probe body reads `call_id`, `runtime`, `record_root`, and checks
that `report_progress` reaches the chunk emit (the caller passes the offset and eof) and
`on_cancel` appends to the producer's `cancel_hooks` list."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.run_result import CURRENT_RUNTIME, current_record_root
from examples.tool_loop import calculator
from substrate.agents.tool_loop.topology import tool_loop_topology
from substrate.agents.tools.tool import Tool, ToolContext


@pytest.mark.timeout(30)
async def test_producer_builds_tool_context_wired_to_the_producer_state(tmp_path: Path) -> None:
    seen: dict[str, Any] = {}

    def hook() -> None:  # registered, never run: the call is not cancelled
        pass

    def probe(args: Any, ctx: ToolContext | None = None) -> str:
        assert ctx is not None
        seen["ctx"] = ctx
        seen["runtime_var"] = CURRENT_RUNTIME.get()
        seen["root_var"] = current_record_root()
        ctx.on_cancel(hook)
        # `ctx.on_cancel` is the producer's `cancel_hooks.append`: its `__self__` is that list.
        seen["hooks"] = list(getattr(ctx.on_cancel, "__self__"))
        ctx.report_progress("ab", offset=0, eof=False)
        ctx.report_progress("cde", offset=2, eof=False)
        return "ok"

    suite = {"probe": Tool("probe", "probe() -> ok", False, probe)}
    root = tmp_path / "rec"
    await Runtime(root).run(
        tool_loop_topology(
            model_step=calculator.model_step([("probe", [])]),
            tools=suite,
            deterministic=False,
            max_steps=2,
        )
    )

    ctx = seen["ctx"]
    assert isinstance(ctx, ToolContext)
    call_id = ctx.call_id
    assert ctx.runtime is seen["runtime_var"] is not None
    assert ctx.record_root == str(seen["root_var"]) == str(root)
    assert seen["hooks"] == [hook]  # on_cancel appended to the producer's cancel_hooks list

    envs = list(read_record(root))
    progress = [e["payload"] for e in envs if e.get("kind") == "ToolProgress"]
    assert [(p["call_id"], p["tool"]) for p in progress] == [(call_id, "probe")] * 2
    assert len({p["step"] for p in progress}) == 1  # both chunks attributed to the one call's step
    assert [(p["chunk"], p["offset"], p["eof"]) for p in progress] == [
        ("ab", 0, False),
        ("cde", 2, False),
    ]


def test_run_without_ctx_is_unchanged() -> None:
    """`ctx` is optional: a caller that passes only the args (a test, a harness) still works."""
    from substrate.agents.tools.tool_arguments import decode_args
    from examples.tool_loop.calculator import CALCULATOR

    add = CALCULATOR["add"]
    assert add.run(decode_args(add, [2, 3])) == 5
    assert add.run(decode_args(add, [2, 3]), None) == 5

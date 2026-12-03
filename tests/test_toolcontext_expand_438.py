# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 438 — the producer builds a `ToolContext` per call and passes it as the body's second
argument, beside the contextvars it still sets. Nothing reads `ctx` in the suite yet; this probe
body does, to pin what B1-B3 will read: `call_id`, `runtime`, `record_root`, and that
`report_progress` / `on_cancel` reach the same chunk emit (the caller passes the offset and eof) and `cancel_hooks` list the contextvars
carry."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from substrate import api
from substrate.kernel.runtime import _CURRENT_RUNTIME, current_record_root
from substrate.topologies.tool_loop import tool_loop_topology
from substrate.topologies.tool_loop.tools import (
    _BASH_PROGRESS_CTX,
    _TOOL_CANCEL_HOOKS,
    Tool,
    ToolContext,
)


@pytest.mark.timeout(30)
async def test_producer_builds_tool_context_wired_to_the_contextvars(tmp_path: Path) -> None:
    seen: dict[str, Any] = {}

    def hook() -> None:  # registered, never run: the call is not cancelled
        pass

    def probe(args: Any, ctx: ToolContext | None = None) -> str:
        assert ctx is not None
        seen["ctx"] = ctx
        seen["progress_var"] = _BASH_PROGRESS_CTX.get()
        seen["runtime_var"] = _CURRENT_RUNTIME.get()
        seen["root_var"] = current_record_root()
        ctx.on_cancel(hook)
        seen["hooks_var"] = list(_TOOL_CANCEL_HOOKS.get() or [])
        ctx.report_progress("ab", offset=0, eof=False)
        ctx.report_progress("cde", offset=2, eof=False)
        return "ok"

    suite = {"probe": Tool("probe", "probe() -> ok", False, probe)}
    root = tmp_path / "rec"
    await api.Runtime(root).run(
        tool_loop_topology(tools=suite, deterministic=False, max_steps=2, script=[("probe", [])])
    )

    ctx = seen["ctx"]
    assert isinstance(ctx, ToolContext)
    call_id, tool, step = seen["progress_var"]
    assert (ctx.call_id, tool) == (call_id, "probe")
    assert ctx.runtime is seen["runtime_var"] is not None
    assert ctx.record_root == str(seen["root_var"]) == str(root)
    assert seen["hooks_var"] == [hook]  # on_cancel appended to the list the contextvar holds

    envs = list(api.read_record(root))
    progress = [e["payload"] for e in envs if e.get("kind") == "ToolProgress"]
    assert [(p["call_id"], p["tool"], p["step"]) for p in progress] == [
        (call_id, "probe", step)
    ] * 2
    assert [(p["chunk"], p["offset"], p["eof"]) for p in progress] == [
        ("ab", 0, False),
        ("cde", 2, False),
    ]


def test_run_without_ctx_is_unchanged() -> None:
    """`ctx` is optional: a caller that passes only the args (a test, a harness) still works."""
    from substrate.topologies.tool_loop.tools import CALCULATOR, decode_args

    add = CALCULATOR["add"]
    assert add.run(decode_args(add, [2, 3])) == 5
    assert add.run(decode_args(add, [2, 3]), None) == 5

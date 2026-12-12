# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Phase 8 item 8 — ToolProgress emission from a streaming bash tool.

The tool_loop's run_tool passes a ToolContext (call_id, report_progress) to
the body inside asyncio.to_thread; bash runs subprocess.Popen with a
line-buffered stdout and calls ctx.report_progress for each line, which
reaches emit_tool_progress.
emit_tool_progress reads the current Runtime from the kernel's
CURRENT_RUNTIME contextvar and enqueues the envelope via
loop.call_soon_threadsafe(runtime.inject_event, ...).

The test runs a bash command that emits three lines with a small delay
between each and verifies the record carries:
  - Three ToolProgress envelopes, each with producer=null and monotonic
    offset advancing by the line's byte length.
  - A trailing ToolProgress(eof=True, chunk="") that closes the stream.
  - The paired ToolResult carrying the full concatenated stdout.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from tests.support.tool_loop import scripted_loop
from substrate.agents.tool_loop.events import ToolProgress
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.tools import SUBSTRATE_LAUNCH_VARS


SUITE = file_and_shell_suite(
    Path("."),
    owner="test",
    tasks=TaskTable(substrate_home() / "bash"),
    environment_exclusions=SUBSTRATE_LAUNCH_VARS,
)


@pytest.mark.timeout(30)
async def test_bash_streams_tool_progress_per_line(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    # Three lines, small delay between each so the read loop reliably
    # sees them as separate reads. The delay is inside bash, not Python.
    cmd = "echo one; sleep 0.05; echo two; sleep 0.05; echo three"
    await Runtime(root).run(
        scripted_loop(
            tools=SUITE,
            deterministic=False,
            max_steps=4,
            script=[("bash", [cmd])],
        )
    )
    envs = list(read_record(root))
    progress = [e for e in envs if e.get("kind") == "ToolProgress"]

    # Every ToolProgress lands with producer=null (external injection).
    for e in progress:
        assert e.get("producer") is None

    # The three lines produce three chunk emits + one eof emit.
    chunks = [e for e in progress if not e["payload"]["eof"]]
    eofs = [e for e in progress if e["payload"]["eof"]]
    assert len(eofs) == 1, f"expected exactly one eof ToolProgress, got {len(eofs)}"
    assert len(chunks) >= 3, f"expected >=3 chunk emits (one per line), got {len(chunks)}"

    # Offsets are monotonic; each chunk's payload starts at the previous
    # offset + previous chunk length.
    offset = 0
    for e in chunks:
        assert e["payload"]["offset"] == offset, (
            f"expected offset {offset}, got {e['payload']['offset']}"
        )
        offset += len(e["payload"]["chunk"])

    # The chunks concatenate to the same stdout the ToolResult carries.
    tool_result = next(e for e in envs if e.get("kind") == "ToolResult")
    full_stdout = "".join(e["payload"]["chunk"] for e in chunks)
    assert tool_result["payload"]["output"]["stdout"] == full_stdout
    assert "one\n" in full_stdout and "two\n" in full_stdout and "three\n" in full_stdout


@pytest.mark.timeout(30)
async def test_bash_progress_stream_is_byte_identical_to_the_contextvar_era(tmp_path: Path) -> None:
    """Sprint 439: bash reports through `ctx.report_progress`. The exact envelope sequence
    (captured at the commit before the move) is pinned: the caller owns the offset, the final
    unterminated text rides the `eof=True` chunk."""
    root = tmp_path / "rec"
    cmd = "echo one; sleep 0.2; echo two; sleep 0.2; printf 'tail-no-newline'"
    await Runtime(root).run(
        scripted_loop(tools=SUITE, deterministic=False, max_steps=4, script=[("bash", [cmd])])
    )
    payloads = [e["payload"] for e in read_record(root) if e.get("kind") == "ToolProgress"]
    base = {"call_id": "c0", "tool": "bash", "step": 0}
    assert payloads == [
        {**base, "chunk": "one\n", "offset": 0, "eof": False},
        {**base, "chunk": "two\n", "offset": 4, "eof": False},
        {**base, "chunk": "tail-no-newline", "offset": 8, "eof": True},
    ]


@pytest.mark.timeout(30)
def test_broken_report_progress_silences_the_rest_of_the_run_and_keeps_the_result(
    tmp_path: Path,
) -> None:
    """One raise in `report_progress` ends progress for that run (no further call, not even the
    eof), and the tool still returns its full result. No ctx at all (a direct call) emits
    nothing."""
    from substrate.agents.tools.background_tasks import TaskTable
    from substrate.agents.tools.tool import ToolContext
    from substrate.agents.tools.shell_tool import Bash, bash

    tasks = TaskTable(substrate_home() / "bash")

    calls: list[tuple[str, int, bool]] = []

    def broken(chunk: str, *, offset: int, eof: bool) -> None:
        calls.append((chunk, offset, eof))
        raise RuntimeError("emitter down")

    ctx = ToolContext(
        runtime=None,
        record_root=None,
        call_id="c0",
        report_progress=broken,
        on_cancel=lambda hook: None,
    )
    args = Bash(cmd="echo a; echo b; echo c")
    out = bash(tmp_path, "owner-439", tasks, args, ctx)
    assert out["stdout"] == "a\nb\nc\n" and out["exit"] == 0
    assert len(calls) == 1 and calls[0][2] is False  # one raise, then silence (no eof either)

    assert (
        bash(tmp_path, "owner-439", tasks, args)["stdout"] == "a\nb\nc\n"
    )  # ctx None: no progress


def test_tool_progress_struct_shape() -> None:
    """The Struct carries the six documented fields; eof defaults to False."""
    p = ToolProgress(call_id="c0", tool="bash", step=0, chunk="hello\n", offset=0)
    assert p.call_id == "c0"
    assert p.tool == "bash"
    assert p.step == 0
    assert p.chunk == "hello\n"
    assert p.offset == 0
    assert p.eof is False

    p2 = ToolProgress(call_id="c0", tool="bash", step=0, chunk="", offset=6, eof=True)
    assert p2.eof is True

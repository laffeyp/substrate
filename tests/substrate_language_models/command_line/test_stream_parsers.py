# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the Claude, Codex and Cursor stream parsers and the time limit on a streaming call."""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import sys
import time
from pathlib import Path
from typing import Any

import pytest

from substrate_language_models.command_line.exceptions import HarnessStreamError
from substrate_language_models.command_line.responder import CommandLineResponder
from substrate_language_models.command_line.stream_parsers import (
    CLAUDE_STREAM_JSON,
    CODEX_JSON,
    CURSOR_STREAM_JSON,
    ClaudeStreamParser,
    StreamToolCall,
    StreamToolResult,
    StreamUsage,
    parser_for,
)
from substrate_language_models.model_call import ModelRequest
from substrate.testing_support.harness_stream_replay import FIXTURES, REPLAY, replaying


def _parse(fmt: str, name: str) -> tuple[list[Any], str | None]:
    parser = parser_for(fmt)
    items: list[Any] = []
    for line in (FIXTURES / name).read_text().splitlines():
        items += parser.feed(line)
    return items, parser.final_text


def _calls(items: list[Any]) -> list[tuple[str, dict[str, Any]]]:
    return [(i.tool, i.args) for i in items if isinstance(i, StreamToolCall)]


def _results(items: list[Any]) -> list[tuple[bool, str]]:
    return [(i.ok, i.output) for i in items if isinstance(i, StreamToolResult)]


def test_claude_stream() -> None:
    items, final = _parse(CLAUDE_STREAM_JSON, "claude.jsonl")
    assert _calls(items) == [
        (
            "Bash",
            {
                "command": "printf 'ok\\n' > a.txt && ls",
                "description": "Create a.txt and list files",
            },
        )
    ]
    assert _results(items) == [(True, "a.txt")]
    assert final is not None and final.endswith("done")
    (usage,) = [i for i in items if isinstance(i, StreamUsage)]
    assert usage.completion_tokens == 136 and usage.prompt_tokens == 4 + 6310 + 27573


def test_codex_stream() -> None:
    items, final = _parse(CODEX_JSON, "codex.jsonl")
    assert _calls(items) == [
        ("command_execution", {"command": "/bin/zsh -lc 'printf ok > a.txt'"}),
        ("command_execution", {"command": "/bin/zsh -lc ls"}),
    ]
    assert _results(items) == [(True, ""), (True, "a.txt\n")]
    assert final == "done"
    (usage,) = [i for i in items if isinstance(i, StreamUsage)]
    assert (usage.prompt_tokens, usage.completion_tokens) == (28583, 64)


def test_codex_file_change_with_no_start_writes_its_call_first() -> None:
    items, _final = _parse(CODEX_JSON, "codex-tools-off.jsonl")
    calls = [i for i in items if isinstance(i, StreamToolCall)]
    results = [i for i in items if isinstance(i, StreamToolResult)]
    assert [c.tool for c in calls] == ["file_change"]
    assert results[0].call_id == calls[0].call_id and results[0].ok
    assert results[0].output.startswith("add ") and results[0].output.endswith("/a.txt")
    assert items.index(calls[0]) < items.index(results[0])


def test_cursor_stream() -> None:
    items, final = _parse(CURSOR_STREAM_JSON, "cursor.jsonl")
    calls = _calls(items)
    assert [tool for tool, _args in calls] == ["edit", "shell"]
    assert calls[0][1]["path"].endswith("/a.txt") and calls[0][1]["streamContent"] == "ok\n"
    assert calls[1][1]["command"] == "ls"
    results = _results(items)
    assert results[1] == (True, "a.txt\n")
    assert results[0][0] and "+ok" in results[0][1]
    assert final is not None and final.endswith("done")


def _call(input_tokens: int, cache_write: int, cache_read: int) -> str:
    usage = {
        "input_tokens": input_tokens,
        "cache_creation_input_tokens": cache_write,
        "cache_read_input_tokens": cache_read,
        "output_tokens": 5,
    }
    return json.dumps(
        {
            "type": "assistant",
            "message": {"content": [{"type": "text", "text": "x"}], "usage": usage},
        }
    )


def test_the_parser_keeps_the_first_calls_whole_input() -> None:
    parser = ClaudeStreamParser()
    for line in (_call(2, 6082, 11595), _call(2, 81, 17677)):
        assert not [i for i in parser.feed(line) if isinstance(i, StreamUsage)]
    result = {
        "type": "result",
        "result": "done",
        "usage": {
            "input_tokens": 4,
            "cache_creation_input_tokens": 6163,
            "cache_read_input_tokens": 29272,
            "output_tokens": 10,
        },
    }
    (usage,) = [i for i in parser.feed(json.dumps(result)) if isinstance(i, StreamUsage)]
    assert usage.first_call_prompt_tokens == 17679
    assert usage.prompt_tokens == 35439


def test_claudes_stream_reports_its_window() -> None:
    parser = parser_for(CLAUDE_STREAM_JSON)
    items = []
    for line in (FIXTURES / "claude.jsonl").read_text().splitlines():
        items += parser.feed(line)
    usage = [i for i in items if isinstance(i, StreamUsage)]
    assert usage and usage[-1].context_window == 1_000_000


def test_a_failed_run_raises() -> None:
    parser = parser_for(CLAUDE_STREAM_JSON)
    with pytest.raises(HarnessStreamError, match="boom"):
        parser.feed('{"type": "result", "is_error": true, "result": "boom"}')
    with pytest.raises(HarnessStreamError):
        parser_for(CODEX_JSON).feed('{"type": "turn.failed", "error": {"message": "nope"}}')


def test_lines_that_are_not_json_objects_are_skipped() -> None:
    parser = parser_for(CODEX_JSON)
    assert parser.feed("Reading additional input from stdin...") == []
    assert parser.feed("") == []


def test_respond_to_returns_the_streams_reply() -> None:
    reply = asyncio.run(
        replaying("codex.jsonl", CODEX_JSON).respond(ModelRequest(prompt="anything"))
    )
    assert reply.text == "done"


_SLEEPS = "import time; time.sleep(30)"


def _sleeping(timeout: float) -> CommandLineResponder:
    return CommandLineResponder(
        [sys.executable, "-c", _SLEEPS],
        name="sleeper",
        timeout=timeout,
        stream_format=CODEX_JSON,
    )


def test_a_streaming_call_that_hangs_times_out() -> None:
    started = time.monotonic()
    with pytest.raises(RuntimeError, match="sleeper.*timed out after 0.5s"):
        asyncio.run(_sleeping(0.5).arespond("anything"))
    assert time.monotonic() - started < 10


def test_a_streaming_call_that_never_reads_its_prompt_times_out_and_ends_its_writer() -> None:
    async def run() -> set[asyncio.Task[Any]]:
        with pytest.raises(RuntimeError, match="timed out after 0.5s"):
            await _sleeping(0.5).arespond("x" * 20_000_000)
        return {t for t in asyncio.all_tasks() if t is not asyncio.current_task()}

    started = time.monotonic()
    assert asyncio.run(run()) == set()
    assert time.monotonic() - started < 10


_TALKS = """
import json
said = {"type": "item.completed", "item": {"type": "agent_message", "text": "more"}}
while True:
    print(json.dumps(said))
"""


async def test_a_program_that_writes_faster_than_it_is_read_times_out() -> None:
    cli = CommandLineResponder(
        [sys.executable, "-c", _TALKS], name="talker", timeout=0.5, stream_format=CODEX_JSON
    )

    async with asyncio.timeout(5):
        with pytest.raises(RuntimeError, match="talker.*timed out after 0.5s"):
            async for _ in cli.astream("anything"):
                await asyncio.sleep(0.001)


async def test_a_streaming_call_reports_an_unexpected_input_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fail_drain(pipe: asyncio.StreamWriter) -> None:
        raise OSError("cannot feed the program")

    monkeypatch.setattr(asyncio.StreamWriter, "drain", fail_drain)
    cli = CommandLineResponder(
        [sys.executable, "-c", REPLAY, str(FIXTURES / "codex.jsonl")],
        name="replay",
        timeout=5,
        stream_format=CODEX_JSON,
    )

    with pytest.raises(OSError, match="cannot feed the program"):
        await cli.arespond("anything")


def test_a_streaming_call_that_finishes_inside_its_timeout_still_replies() -> None:
    cli = CommandLineResponder(
        [sys.executable, "-c", REPLAY, str(FIXTURES / "codex.jsonl")],
        name="replay",
        timeout=30,
        stream_format=CODEX_JSON,
    )
    assert asyncio.run(cli.arespond("anything")) == "done"


_live = pytest.mark.skipif(
    os.environ.get("SUBSTRATE_LIVE_DRIVER_TESTS") != "1",
    reason="real harness runs; run on demand with SUBSTRATE_LIVE_DRIVER_TESTS=1",
)


@_live
@pytest.mark.parametrize(
    ("command", "fmt"),
    [
        (
            [
                "claude",
                "-p",
                "--strict-mcp-config",
                "--setting-sources",
                "",
                "--dangerously-skip-permissions",
            ],
            CLAUDE_STREAM_JSON,
        ),
        (
            [
                "codex",
                "exec",
                "--skip-git-repo-check",
                "--dangerously-bypass-approvals-and-sandbox",
            ],
            CODEX_JSON,
        ),
        (["cursor-agent", "-p", "--trust", "--force", "--sandbox", "disabled"], CURSOR_STREAM_JSON),
    ],
)
def test_a_real_harness_write_is_read_from_its_stream(
    tmp_path: Path, command: list[str], fmt: str
) -> None:
    if shutil.which(command[0]) is None:
        pytest.skip(f"{command[0]} not installed")
    flags = {
        CLAUDE_STREAM_JSON: ["--output-format", "stream-json", "--verbose"],
        CODEX_JSON: ["--json"],
        CURSOR_STREAM_JSON: ["--output-format", "stream-json"],
    }[fmt]
    cli = CommandLineResponder(command, cwd=tmp_path, stream_format=fmt, stream_flags=flags)

    async def run() -> list[Any]:
        return [i async for i in cli.astream("Create a file named a.txt containing ok.")]

    items = asyncio.run(run())
    assert (tmp_path / "a.txt").read_text().strip() == "ok"
    assert any(isinstance(i, StreamToolCall) for i in items), items

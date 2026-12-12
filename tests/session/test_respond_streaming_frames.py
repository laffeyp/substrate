# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import asyncio
import base64
import json
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from substrate.kernel.log.blobstore import BlobStore
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.run_result import current_record_root
from substrate.kernel.runtime import Runtime
from substrate.agents.model_capabilities import VisionCapable
from substrate.agents.ollama.responder import OllamaResponder
from substrate.agents.model_call import ModelRequest, ModelResponse
from substrate.agents.ollama.responder import ToolStreamEvent
from substrate.session import UserMessage, session_topology
from substrate.session.topology import _image_payloads
from substrate.agents.tools.tool import Tool
from examples.tool_loop.calculator import CALCULATOR
from tests.support.session_build import session_config

THINKING = ["Plain answer, ", "no tool needed."]
REPLY = ["  Hello ", "there.  "]
IMAGE_BYTES = bytes(range(64)) * 3
IMAGE_B64 = base64.b64encode(IMAGE_BYTES).decode("ascii")


def _chunks(reply_deltas: list[str]) -> list[dict[str, Any]]:
    return [
        *({"message": {"content": "", "thinking": t}, "done": False} for t in THINKING),
        *({"message": {"content": c}, "done": False} for c in reply_deltas),
        {
            "message": {"content": ""},
            "done": True,
            "done_reason": "stop",
            "prompt_eval_count": 31,
            "eval_count": 7,
            "prompt_eval_duration": 3_000_000,
            "eval_duration": 5_000_000,
        },
    ]


class _ScriptedOllama(OllamaResponder):
    def __init__(self, script: list[dict[str, Any]], *, sees_images: bool = False) -> None:
        super().__init__("scripted-respond", think=True)
        self.script = script
        self.sees_images = sees_images
        self.seen: list[tuple[list[dict[str, object]] | None, str, tuple[str, ...]]] = []
        self.blocking_calls = 0

    def vision_capable(self) -> bool:
        return self.sees_images

    async def respond(self, request: Any) -> Any:
        self.blocking_calls += 1
        return await super().respond(request)

    async def astream_chat(
        self,
        prompt: str,
        tools: list[dict[str, object]] | None = None,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> AsyncIterator[dict[str, object]]:
        self.seen.append((tools, system, images))
        for chunk in self.script:
            await asyncio.sleep(0.02)
            yield dict(chunk)


class _TextModeStreamer:
    system_channel = True

    def __init__(self, call: str) -> None:
        self.call = call
        self.calls = 0
        self.requested_tools: list[list[dict[str, object]]] = []

    async def respond(self, request: ModelRequest) -> ModelResponse:
        raise AssertionError("a streaming driver must not take the blocking respond path")

    async def astream_tools(
        self,
        prompt: str,
        tools: list[dict[str, object]],
        *,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> AsyncIterator[ToolStreamEvent]:
        self.requested_tools.append(tools)
        self.calls += 1
        text = self.call if self.calls == 1 else "The sum is 5."
        half = len(text) // 2
        for part in (text[:half], text[half:]):
            await asyncio.sleep(0.02)
            yield ToolStreamEvent(kind="content", text=part)
        usage = OllamaResponder._usage({"eval_count": 4, "prompt_eval_count": 9}, "text-mode")
        yield ToolStreamEvent(
            kind="done",
            message={"content": text, "thinking": "", "tool_calls": []},
            usage=usage,
        )


def _run(tmp_path: Path, driver: Any, tools: dict[str, Any]) -> list[dict[str, Any]]:
    topo = session_topology(
        config=session_config(
            driver=driver,
            driver_name="scripted-respond",
            tools=tools,
            session_id="s_respond_stream",
            workspace_path=str(tmp_path),
            first_turn_user_message=UserMessage(
                text="say hello", turn_index=0, assembled_prompt="", slash_source="chat"
            ),
        )
    )
    root = tmp_path / "record"
    asyncio.run(Runtime(root).run(topo, name="session"))
    return list(read_record(root, resolve_blobs=True))


def _of(envs: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [e for e in envs if e["kind"] == kind]


def _shape(frames: list[dict[str, Any]]) -> list[tuple[str, int, bool]]:
    return [(f["payload"]["chunk"], f["payload"]["offset"], f["payload"]["eof"]) for f in frames]


def test_a_plain_respond_turn_streams_frames_before_its_terminal_reply(tmp_path: Path) -> None:
    driver = _ScriptedOllama(_chunks(REPLY))
    envs = _run(tmp_path, driver, {})

    assert driver.blocking_calls == 0
    assert len(driver.seen) == 1

    thinking = _of(envs, "ModelThinking")
    assert _shape(thinking) == [
        ("Plain answer, ", 0, False),
        ("no tool needed.", 14, False),
        ("", 29, True),
    ]
    fragments = _of(envs, "ModelReplyFragment")
    assert _shape(fragments) == [("  Hello ", 0, False), ("there.  ", 8, False), ("", 16, True)]
    assert len({f["t"] for f in thinking + fragments}) > 1

    (reply,) = _of(envs, "ModelReply")
    assert all(f["seq"] < reply["seq"] for f in thinking + fragments)
    assert reply["payload"]["text"] == "Hello there."
    assert reply["payload"]["stop_reason"] == "end_turn"
    assert reply["payload"]["usage"]["model"] == "scripted-respond"
    assert reply["payload"]["usage"]["prompt_tokens"] == 31
    assert reply["payload"]["usage"]["completion_tokens"] == 7
    assert reply["payload"]["usage"]["wall_ms"] == 8
    assert reply["payload"]["usage"]["estimated"] is False
    for f in thinking + fragments:
        assert set(f["payload"]) == {"chunk", "offset", "eof", "turn_index", "step"}

    (returned,) = _of(envs, "Returned")
    assert returned["payload"]["reason"] == "replied"
    assert returned["seq"] > reply["seq"]


def test_a_text_tool_mode_turn_still_parses_its_tool_call_from_streamed_text(
    tmp_path: Path,
) -> None:
    call = json.dumps({"name": "add", "arguments": {"a": 2, "b": 3}})
    driver = _TextModeStreamer(call)
    envs = _run(tmp_path, driver, dict(CALCULATOR))

    assert driver.requested_tools[0] == []
    (first, *_) = _of(envs, "ModelReply")
    assert first["payload"]["stop_reason"] == "tool_use"
    (tool_call,) = _of(envs, "ToolCall")
    assert tool_call["payload"]["tool"] == "add"
    assert tool_call["seq"] > first["seq"]
    assert driver.calls == 2
    assert [r["payload"]["stop_reason"] for r in _of(envs, "ModelReply")] == [
        "tool_use",
        "end_turn",
    ]
    assert len(_of(envs, "Returned")) == 1


def _look(args: Any, ctx: Any) -> dict[str, Any]:
    root = current_record_root()
    assert root is not None, "the tool ran outside a run"
    ref = BlobStore(root).put(IMAGE_BYTES)
    return {"$blob": ref.sha256, "bytes": ref.bytes, "width": 8, "height": 8}


LOOK = {
    "look": Tool(
        "look",
        "look() -> an image",
        True,
        _look,
        schema={"type": "object", "properties": {}},
    )
}


class _VisionStreamer:
    system_channel = True

    def __init__(self, *, sees: bool) -> None:
        self.sees = sees
        self.calls = 0
        self.images_seen: list[tuple[str, ...]] = []

    def vision_capable(self) -> bool:
        return self.sees

    async def respond(self, request: ModelRequest) -> ModelResponse:
        raise AssertionError("a streaming driver must not take the blocking respond path")

    async def astream_tools(
        self,
        prompt: str,
        tools: list[dict[str, object]],
        *,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> AsyncIterator[ToolStreamEvent]:
        self.images_seen.append(images)
        self.calls += 1
        if self.calls == 1:
            text = json.dumps({"name": "look", "arguments": {}})
            events = [ToolStreamEvent(kind="content", text=text)]
            thinking = ""
        else:
            text = "A grey ramp."
            events = [
                ToolStreamEvent(kind="thinking", text="Reading "),
                ToolStreamEvent(kind="thinking", text="the pixels."),
                ToolStreamEvent(kind="content", text="A grey "),
                ToolStreamEvent(kind="content", text="ramp."),
            ]
            thinking = "Reading the pixels."
        for event in events:
            await asyncio.sleep(0.02)
            yield event
        usage = OllamaResponder._usage({"eval_count": 3, "prompt_eval_count": 5}, "vision-stub")
        yield ToolStreamEvent(
            kind="done",
            message={"content": text, "thinking": thinking, "tool_calls": []},
            usage=usage,
        )


def _step(envs: list[dict[str, Any]], kind: str, step: int) -> list[dict[str, Any]]:
    return [e for e in _of(envs, kind) if e["payload"]["step"] == step]


def test_a_vision_turn_streams_its_reply_and_the_driver_receives_the_image(
    tmp_path: Path,
) -> None:
    driver = _VisionStreamer(sees=True)
    assert isinstance(driver, VisionCapable)
    envs = _run(tmp_path, driver, dict(LOOK))

    assert driver.images_seen == [(), (IMAGE_B64,)]

    (result,) = _of(envs, "ToolResult")
    assert result["payload"]["ok"] is True
    assert result["payload"]["output"]["bytes"] == len(IMAGE_BYTES)

    thinking = _step(envs, "ModelThinking", 1)
    fragments = _step(envs, "ModelReplyFragment", 1)
    assert _shape(thinking) == [("Reading ", 0, False), ("the pixels.", 8, False), ("", 19, True)]
    assert _shape(fragments) == [("A grey ", 0, False), ("ramp.", 7, False), ("", 12, True)]
    assert [f["payload"]["eof"] for f in thinking].count(True) == 1
    assert [f["payload"]["eof"] for f in fragments].count(True) == 1
    assert len({f["t"] for f in thinking + fragments}) > 1

    first, terminal = _of(envs, "ModelReply")
    assert first["payload"]["stop_reason"] == "tool_use"
    assert terminal["payload"]["stop_reason"] == "end_turn"
    assert terminal["payload"]["text"] == "A grey ramp."
    assert all(result["seq"] < f["seq"] < terminal["seq"] for f in thinking + fragments)

    (returned,) = _of(envs, "Returned")
    assert returned["payload"]["reason"] == "replied"
    assert returned["seq"] > terminal["seq"]


def test_a_driver_that_cannot_see_is_sent_no_images_though_a_tool_returned_one(
    tmp_path: Path,
) -> None:
    driver = _VisionStreamer(sees=False)
    envs = _run(tmp_path, driver, dict(LOOK))

    assert driver.images_seen == [(), ()]
    (result,) = _of(envs, "ToolResult")
    assert result["payload"]["ok"] is True
    assert len(_of(envs, "Returned")) == 1


def test_image_payloads_returns_only_the_base64_of_ok_image_results(tmp_path: Path) -> None:
    store = BlobStore(tmp_path)
    kept = store.put(IMAGE_BYTES)
    dropped = store.put(b"a failed read's bytes")

    def image(ref: Any) -> dict[str, Any]:
        return {"$blob": ref.sha256, "bytes": ref.bytes, "width": 8, "height": 8}

    results = [
        {"ok": True, "output": image(kept)},
        {"ok": True, "output": "plain text result"},
        {"ok": False, "error": "boom", "output": image(dropped)},
        {"ok": True, "output": {"$blob": kept.sha256, "bytes": kept.bytes}},
    ]

    assert _image_payloads(results, tmp_path) == (IMAGE_B64,)
    assert _image_payloads(results[1:], tmp_path) == ()

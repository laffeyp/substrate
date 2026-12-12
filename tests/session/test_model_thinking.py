# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 554 — the model's thinking on the record (session vocabulary § AI, v0.24).

A thinking-capable model writes its reasoning to `message.thinking` beside `content` on the
single-shot `/api/chat` response; the model step used to drop it. This sprint reads it off the
single-shot response on both real paths — `OllamaResponder.respond` fills `ModelResponse.thinking`,
and the native tool path reads `message.thinking` straight off the `achat_tools_metered` result —
and the model producer writes one `ModelThinking` frame (split into ≤64 KiB chunks only when the
text is large) before the step's `ModelReply`.

The two load-bearing invariants are proved here without a live model:

  - the thinking lands on the record as `ModelThinking` frame(s) with a running byte `offset` and
    one `eof`, before the `ModelReply`;
  - the thinking never enters any prompt, because `ModelThinking` is not in `TURN_EVENT_KINDS`.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.kernel.constants import BLOB_THRESHOLD_BYTES
from substrate.session import UserMessage, session_topology, thinking_frames
from substrate.session.transcript import TURN_EVENT_KINDS
from tests.support.session_build import session_config

THINKING = "SECRET-REASONING-7f3a9c the model worked this out step by step before answering."


class _ThinkingResponder:
    """A non-tool-calling fake driver that returns a canned answer plus a fixed `thinking` text.

    No network. Not a `ToolCallingResponder` (no `achat_tools`/`achat_tools_metered`), so the
    session routes it through the single-shot `respond` branch, which is where `ModelResponse.
    thinking` is read. `system_channel` is True only so the session's typing treats it as a
    responder with a native system channel; `respond` ignores the system text like the frozen
    doubles do."""

    system_channel = True

    def __init__(self, thinking: str) -> None:
        self._thinking = thinking

    async def respond(self, request: ModelRequest) -> ModelResponse:
        usage = ModelUsage(
            model="fake",
            prompt_tokens=len(request.prompt.split()),
            completion_tokens=1,
            wall_ms=0,
            estimated=True,
        )
        return ModelResponse(text="ok", usage=usage, thinking=self._thinking)


def _topology(session_id: str, workspace: Path) -> object:
    return session_topology(
        config=session_config(
            driver=_ThinkingResponder(THINKING),
            driver_name="fake",
            tools={},
            session_id=session_id,
            workspace_path=str(workspace),
        )
    )


def test_model_thinking_is_not_a_turn_event_kind() -> None:
    """The history read that builds the next prompt never includes ModelThinking."""
    assert "ModelThinking" not in TURN_EVENT_KINDS


def test_thinking_frames_split_at_the_blob_threshold() -> None:
    big = "x" * (BLOB_THRESHOLD_BYTES + 10)
    frames = thinking_frames(big, turn_index=0, step=0)
    assert len(frames) == 2
    assert frames[0].chunk == "x" * BLOB_THRESHOLD_BYTES
    assert frames[0].offset == 0
    assert frames[0].eof is False
    assert frames[1].chunk == "x" * 10
    assert frames[1].offset == BLOB_THRESHOLD_BYTES
    assert frames[1].eof is True
    # empty thinking yields no frames, so a driver that produced none writes nothing.
    assert thinking_frames("", 0, 0) == []


@pytest.mark.asyncio
async def test_thinking_is_recorded_as_frames_before_the_reply(tmp_path: Path) -> None:
    topo = _topology("s_think_554", tmp_path / "ws")
    root = tmp_path / "record"
    result = await Runtime(root, persistent=True).resume(
        topo,
        resume_event=UserMessage(
            text="think", turn_index=0, assembled_prompt="think", slash_source="chat"
        ),
    )
    assert result.status == "paused"
    envs = list(read_record(root, resolve_blobs=True))

    frames = [e for e in envs if e["kind"] == "ModelThinking"]
    replies = [e for e in envs if e["kind"] == "ModelReply"]
    assert replies, "no ModelReply recorded"
    assert len(frames) == 1
    assert frames[0]["payload"] == {
        "turn_index": 0,
        "step": 0,
        "chunk": THINKING,
        "offset": 0,
        "eof": True,
    }
    # the frame lands between the prompt and the reply.
    assert frames[0]["seq"] < replies[0]["seq"]


@pytest.mark.asyncio
async def test_thinking_never_enters_any_prompt(tmp_path: Path) -> None:
    """Turn 0 produces thinking; turn 1's prompt reads the record's history and must not carry
    it."""
    root = tmp_path / "record"
    r0 = await Runtime(root, persistent=True).resume(
        _topology("s_think_554", tmp_path / "ws"),
        resume_event=UserMessage(
            text="think", turn_index=0, assembled_prompt="think", slash_source="chat"
        ),
    )
    assert r0.status == "paused"
    r1 = await Runtime(root, persistent=True).resume(
        _topology("s_think_554", tmp_path / "ws"),
        resume_event=UserMessage(
            text="again", turn_index=1, assembled_prompt="again", slash_source="chat"
        ),
    )
    assert r1.status == "paused"

    envs = list(read_record(root, resolve_blobs=True))
    prompts = [e["payload"]["text"] for e in envs if e["kind"] == "PromptComposed"]
    assert prompts, "no PromptComposed recorded"
    for text in prompts:
        assert THINKING not in text

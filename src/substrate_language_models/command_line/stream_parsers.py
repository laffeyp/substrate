# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Parsers for the JSON-lines event streams of Claude Code, Codex and cursor-agent."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Final

from .exceptions import HarnessStreamError


@dataclass(frozen=True)
class StreamToolCall:
    call_id: str
    tool: str
    args: dict[str, Any]


@dataclass(frozen=True)
class StreamToolResult:
    call_id: str
    ok: bool
    output: str


@dataclass(frozen=True)
class StreamUsage:
    prompt_tokens: int
    completion_tokens: int
    context_window: int | None = None
    first_call_prompt_tokens: int | None = None


@dataclass(frozen=True)
class StreamReply:
    text: str


@dataclass(frozen=True)
class StreamThinking:
    text: str


@dataclass(frozen=True)
class StreamText:
    text: str


StreamItem = (
    StreamToolCall | StreamToolResult | StreamUsage | StreamReply | StreamThinking | StreamText
)

CLAUDE_STREAM_JSON: Final[str] = "claude-stream-json"
CODEX_JSON: Final[str] = "codex-json"
CURSOR_STREAM_JSON: Final[str] = "cursor-stream-json"


def _text(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(str(part.get("text", "")) for part in content if isinstance(part, dict))
    return "" if content is None else json.dumps(content)


def _input_tokens(usage: dict[str, Any]) -> int:
    return sum(
        int(usage.get(k) or 0)
        for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
    )


def _reply_text(result: dict[str, Any]) -> str:
    if result.get("is_error"):
        raise HarnessStreamError(str(result.get("result") or result.get("subtype")))
    return str(result.get("result") or "")


class _Parser:
    def __init__(self) -> None:
        self.final_text: str | None = None

    def feed(self, line: str) -> list[StreamItem]:
        line = line.strip()
        if not line.startswith("{"):
            return []
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            return []
        return self._event(event) if isinstance(event, dict) else []

    def _event(self, event: dict[str, Any]) -> list[StreamItem]:
        raise NotImplementedError


class ClaudeStreamParser(_Parser):
    def __init__(self) -> None:
        super().__init__()
        self._first_call: int | None = None

    def _event(self, event: dict[str, Any]) -> list[StreamItem]:
        kind = event.get("type")
        if kind == "result":
            return [self._end(event)]
        if kind not in ("assistant", "user"):
            return []
        message = event.get("message") or {}
        if kind == "assistant":
            self._keep_first_call(message.get("usage"))
        parts = [part for part in message.get("content") or [] if isinstance(part, dict)]
        items = [_claude_item(kind, part) for part in parts]
        return [item for item in items if item is not None]

    def _keep_first_call(self, usage: object) -> None:
        if self._first_call is None and isinstance(usage, dict):
            self._first_call = _input_tokens(usage) or None

    def _end(self, result: dict[str, Any]) -> StreamUsage:
        self.final_text = _reply_text(result)
        usage = result.get("usage") or {}
        return StreamUsage(
            prompt_tokens=_input_tokens(usage),
            completion_tokens=int(usage.get("output_tokens") or 0),
            context_window=_claude_context_window(result.get("modelUsage") or {}),
            first_call_prompt_tokens=self._first_call,
        )


def _claude_item(kind: str, part: dict[str, Any]) -> StreamItem | None:
    part_type = part.get("type")
    if part_type == "tool_use":
        return StreamToolCall(
            call_id=str(part.get("id", "")),
            tool=str(part.get("name", "?")),
            args=dict(part.get("input") or {}),
        )
    if part_type == "tool_result":
        return StreamToolResult(
            call_id=str(part.get("tool_use_id", "")),
            ok=not part.get("is_error", False),
            output=_text(part.get("content")),
        )
    if kind != "assistant":
        return None
    if part_type == "thinking" and part.get("thinking"):
        return StreamThinking(str(part["thinking"]))
    if part_type == "text" and part.get("text"):
        return StreamText(str(part["text"]))
    return None


def _claude_context_window(usage_by_model: dict[str, Any]) -> int | None:
    windows = [
        int(usage.get("contextWindow") or 0)
        for usage in usage_by_model.values()
        if isinstance(usage, dict)
    ]
    return max(windows, default=0) or None


_CODEX_ITEM_COMPLETED: Final[str] = "completed"
_CODEX_ITEM_FAILED: Final[str] = "failed"

_CODEX_TOOL_ITEMS: Final[dict[str, tuple[str, ...]]] = {
    "command_execution": ("command",),
    "file_change": ("changes",),
    "mcp_tool_call": ("server", "tool", "arguments"),
    "web_search": ("query",),
}


class CodexJsonParser(_Parser):
    def __init__(self) -> None:
        super().__init__()
        self._started: set[str] = set()

    def _event(self, event: dict[str, Any]) -> list[StreamItem]:
        kind = event.get("type")
        if kind in ("turn.failed", "error"):
            detail = event.get("error") or event.get("message") or event
            raise HarnessStreamError(detail if isinstance(detail, str) else json.dumps(detail))
        if kind == "turn.completed":
            usage = event.get("usage") or {}
            return [
                StreamUsage(
                    int(usage.get("input_tokens") or 0), int(usage.get("output_tokens") or 0)
                )
            ]
        if kind == "item.started":
            return self._start(event.get("item") or {})
        if kind == "item.completed":
            return self._complete(event.get("item") or {})
        return []

    def _start(self, item: dict[str, Any]) -> list[StreamItem]:
        item_type, item_id = str(item.get("type", "")), str(item.get("id", ""))
        if item_type not in _CODEX_TOOL_ITEMS or item_id in self._started:
            return []
        self._started.add(item_id)
        tool = item_type
        if item_type == "mcp_tool_call":
            tool = f"{item.get('server', '?')}.{item.get('tool', '?')}"
        args = {name: item[name] for name in _CODEX_TOOL_ITEMS[item_type] if name in item}
        return [StreamToolCall(call_id=item_id, tool=tool, args=args)]

    def _complete(self, item: dict[str, Any]) -> list[StreamItem]:
        item_type, item_id = str(item.get("type", "")), str(item.get("id", ""))
        if item_type == "agent_message":
            self.final_text = str(item.get("text", "")).strip()
            return [StreamText(self.final_text)] if self.final_text else []
        if item_type not in _CODEX_TOOL_ITEMS:
            return []
        return [*self._start(item), self._result(item_id, item_type, item)]

    @staticmethod
    def _result(item_id: str, item_type: str, item: dict[str, Any]) -> StreamToolResult:
        status = item.get("status")
        if item_type == "command_execution":
            ok = item.get("exit_code") == 0
            output = str(item.get("aggregated_output", ""))
        elif item_type == "file_change":
            ok = status == _CODEX_ITEM_COMPLETED
            output = "\n".join(
                f"{c.get('kind', '?')} {c.get('path', '?')}"
                for c in item.get("changes") or []
                if isinstance(c, dict)
            )
        elif item_type == "mcp_tool_call":
            ok = status == _CODEX_ITEM_COMPLETED and not item.get("error")
            output = json.dumps(item.get("result") if ok else item.get("error"))
        else:
            ok = status != _CODEX_ITEM_FAILED
            output = json.dumps({k: v for k, v in item.items() if k not in ("id", "type")})
        return StreamToolResult(call_id=item_id, ok=ok, output=output)


class CursorStreamParser(_Parser):
    def _event(self, event: dict[str, Any]) -> list[StreamItem]:
        kind = event.get("type")
        if kind == "result":
            return [self._end(event)]
        if kind == "thinking":
            text = event.get("text")
            return [StreamThinking(str(text))] if event.get("subtype") == "delta" and text else []
        if kind == "assistant":
            parts = (event.get("message") or {}).get("content") or []
            return [
                StreamText(str(part["text"]))
                for part in parts
                if isinstance(part, dict) and part.get("type") == "text" and part.get("text")
            ]
        if kind == "tool_call":
            item = _cursor_tool_item(event)
            return [] if item is None else [item]
        return []

    def _end(self, result: dict[str, Any]) -> StreamUsage:
        self.final_text = _reply_text(result)
        usage = result.get("usage") or {}
        return StreamUsage(
            prompt_tokens=int(usage.get("inputTokens") or 0)
            + int(usage.get("cacheReadTokens") or 0),
            completion_tokens=int(usage.get("outputTokens") or 0),
        )


def _cursor_tool_item(event: dict[str, Any]) -> StreamToolCall | StreamToolResult | None:
    body = event.get("tool_call") or {}
    name = next((key for key in body if key.endswith("ToolCall")), None)
    if name is None:
        return None
    call = body[name] or {}
    call_id = str(event.get("call_id", ""))
    if event.get("subtype") == "completed":
        return _cursor_tool_result(call_id, call.get("result") or {})
    if event.get("subtype") != "started":
        return None
    args = dict(call.get("args") or {})
    tool = name.removesuffix("ToolCall")
    if name == "mcpToolCall":
        tool = str(args.get("name") or tool)
    return StreamToolCall(call_id=call_id, tool=tool, args=args)


def _cursor_tool_result(call_id: str, result: dict[str, Any]) -> StreamToolResult:
    success = result.get("success")
    if not isinstance(success, dict):
        return StreamToolResult(call_id, ok=False, output=json.dumps(result))
    output = success.get("stdout")
    if output is None:
        output = success.get("diffString") or json.dumps(success)
    return StreamToolResult(call_id, ok=success.get("exitCode", 0) in (0, None), output=str(output))


_PARSERS: Final[dict[str, type[_Parser]]] = {
    CLAUDE_STREAM_JSON: ClaudeStreamParser,
    CODEX_JSON: CodexJsonParser,
    CURSOR_STREAM_JSON: CursorStreamParser,
}
STREAM_FORMATS: Final[frozenset[str]] = frozenset(_PARSERS)


def parser_for(stream_format: str) -> _Parser:
    try:
        return _PARSERS[stream_format]()
    except KeyError:
        raise ValueError(
            f"unknown harness stream format {stream_format!r}; known: {sorted(STREAM_FORMATS)}"
        ) from None


__all__ = [
    "CLAUDE_STREAM_JSON",
    "CODEX_JSON",
    "CURSOR_STREAM_JSON",
    "STREAM_FORMATS",
    "HarnessStreamError",
    "StreamItem",
    "StreamReply",
    "StreamText",
    "StreamThinking",
    "StreamToolCall",
    "StreamToolResult",
    "StreamUsage",
    "parser_for",
]

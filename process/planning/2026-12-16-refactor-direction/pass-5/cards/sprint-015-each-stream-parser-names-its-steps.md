---
id: 015
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 015 — each stream parser names its steps

## scope

In `src/substrate_language_models/command_line/stream_parsers.py` the three parsers read one kind of event in one named step each, and the text of a reply and its failure are read in one place. No signature holds `Any` by itself.

## prerequisites

- 014 (moves the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_language_models/command_line/stream_parsers.py`
- `tests/substrate_language_models/command_line/test_stream_parsers.py`
- `tests/substrate_language_models/command_line/test_stream_parsers_reasoning.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- For each line of a stream each parser yields the items it yields today, in the same order.
- `__all__` and every name in it stay.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_language_models/command_line/stream_parsers.py`

### Edits

Line numbers are those of the file at `de6c351f`, where it is `src/substrate/models/command_line/stream_parsers.py`; card 014 does not change its text.

Lines 60–72. Old:

```python
def _text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(str(p.get("text", "")) for p in content if isinstance(p, dict))
    return "" if content is None else json.dumps(content)


def _input_tokens(usage: dict[str, Any]) -> int:
    return sum(
        int(usage.get(k) or 0)
        for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
    )
```

New:

```python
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
```

Lines 93–146, the whole class `ClaudeStreamParser`. New:

```python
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
```

Lines 165–199, the method `_event` of `CodexJsonParser`. New:

```python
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
```

Lines 223–269, the whole class `CursorStreamParser`. New:

```python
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
```

### Content assertions

- `sh -c 'test "$(grep -c "raise HarnessStreamError" src/substrate_language_models/command_line/stream_parsers.py)" -eq 2'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_language_models/command_line/stream_parsers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate_language_models/command_line/stream_parsers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_language_models/command_line/stream_parsers.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_language_models/command_line/stream_parsers.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/command_line/test_stream_parsers.py tests/substrate_language_models/command_line/test_stream_parsers_reasoning.py tests/test_structure.py` returns 0

## observation contract

None; the recorded streams of the three programs, which the tests parse, are the check.

## rules

- 12: the failure of a `result` event was written twice and is written once.
- 14: each step reads one kind of event and returns at the first case that settles it.
- 16: `_text` takes an `object`, because it accepts whatever the program sent.

## done criteria

No method reads more than one kind of event beside the choice between them.

## notes

`_result` of `CodexJsonParser` stays as it is. The Structs of the items stay `@dataclass` until the annotations come out after pass 6.

A completed item of Codex that was never started still writes its call first: `_complete` calls `_start`, which gives nothing for an item it has seen.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

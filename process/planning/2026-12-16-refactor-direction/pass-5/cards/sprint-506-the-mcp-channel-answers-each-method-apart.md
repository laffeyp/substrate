---
id: 506
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 506 — the MCP channel answers each method apart

*Committed in substrate-ui.*

## scope

In `model_drivers/mcp_channel.py` `handle_jsonrpc` finds which method is asked for, and the call of a tool has a method of its own. `deliver` takes whether the tool succeeded by name. The docstring tells no history.

## prerequisites

- 388, 458 (leave the call of `deliver` in `producers/lifecycle.py`)
- 408 (changes the imports of the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/model_drivers/mcp_channel.py`
- `topologies/session/producers/lifecycle.py`, `deliver_to_channel`, as card 388 leaves it
- `tests/orchestration/mcp_channel/test_mcp_channel.py`, `test_defect_closed_loop.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each method gets the answer it gets today, and each refusal its code and its text.
- A call is answered once: by the tool's result, by the end of the step, or after an hour.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/model_drivers/mcp_channel.py`
- `topologies/session/producers/lifecycle.py`, one call
- `tests/orchestration/mcp_channel/test_mcp_channel.py`, one call

### Edits

1. **`topologies/session/model_drivers/mcp_channel.py`**, its docstring, lines 3–16. Old:

```python
"""The MCP channel: a harness driver calls the session's tools as registered tools (K284, K286).

While a harness driver's model step runs, the step opens a channel for its session. The daemon's
MCP endpoint hands each JSON-RPC message to `handle_jsonrpc`. `tools/list` answers from the
session's tools. `tools/call` puts the call on the channel and waits. The model step takes it off
the channel and records it as Substrate's own `ToolCall` with `origin = mcp`; the session's tool
producer runs it like any other call and writes the `ToolResult`, then `deliver` hands that result
back to the waiting request. Each event has its own writer, and the tool producer's rules apply.
An MCP call's result starts no model step: the harness that asked is still running and reads it
over MCP (session vocabulary § Q.6).

MCP's JSON-RPC shapes (`initialize`, `notifications/initialized`, `tools/list`, `tools/call`) are
written here; no MCP library is needed for three methods.
"""
```

New:

```python
"""The MCP channel, over which a driver's program calls the tools of its session.

While a driver's model step runs, the step holds a channel open for its session, and the server's
MCP route hands each JSON-RPC message to `handle_jsonrpc`. A `tools/call` is put on the channel and
waits. The model step takes it off and records it as a `ToolCall` of origin `mcp`; the `tool`
Producer runs it like any other call and writes the `ToolResult`, and `deliver` hands that result to
the request that waits. The result starts no model step: the program that asked is still running,
and reads it over MCP.
"""
```

Lines 68–73. Old:

```python
def _ok(msg_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def _err(msg_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}
```

New:

```python
def _answered(message_id: object, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": message_id, "result": result}


def _refused(message_id: object, code: int, reason: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": message_id, "error": {"code": code, "message": reason}}


def _no_running_step(message_id: object, session_id: str) -> dict[str, Any]:
    return _refused(message_id, _NO_RUNNING_STEP, f"session {session_id} has no running model step")
```

Lines 102–161, from `def tool_list` to the end of `handle_jsonrpc`. New:

```python
    def tool_list(self, tools: dict[str, Tool]) -> list[dict[str, Any]]:
        functions = [described["function"] for described in ollama_tools(tools)]
        return [
            {
                "name": function["name"],
                "description": function["description"],
                "inputSchema": function["parameters"],
            }
            for function in functions
        ]

    def _open_channel(self, session_id: str) -> McpChannel | None:
        with self._lock:
            return self._channels.get(session_id)

    def deliver(self, session_id: str, call_id: str, output: str, *, ok: bool) -> None:
        channel = self._open_channel(session_id)
        if channel is None:
            return
        reply = channel.pending.pop(call_id, None)
        if reply is not None and not reply.done():
            reply.set_result((ok, output))

    def handle_jsonrpc(self, session_id: str, message: dict[str, Any]) -> dict[str, Any] | None:
        method = message.get("method")
        message_id = message.get("id")
        if isinstance(method, str) and method.startswith("notifications/"):
            return None
        if method == "tools/call":
            return self._answer_call(session_id, message_id, message.get("params") or {})
        result = self._result_of(method, session_id)
        if result is None:
            return _refused(message_id, _METHOD_NOT_FOUND, f"method not found: {method}")
        return _answered(message_id, result)

    def _result_of(self, method: object, session_id: str) -> dict[str, Any] | None:
        if method == "initialize":
            return {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SUBSTRATE_MCP_SERVER, "version": "1"},
            }
        if method == "ping":
            return {}
        if method == "tools/list":
            channel = self._open_channel(session_id)
            return {"tools": self.tool_list(channel.tools) if channel else []}
        return None

    def _answer_call(
        self, session_id: str, message_id: object, asked: dict[str, Any]
    ) -> dict[str, Any]:
        channel = self._open_channel(session_id)
        if channel is None:
            return _no_running_step(message_id, session_id)
        name = asked.get("name")
        arguments = asked.get("arguments") or {}
        if not isinstance(name, str) or not isinstance(arguments, dict):
            return _refused(
                message_id, _INVALID_PARAMS, "tools/call takes a name and an arguments object"
            )
        call = McpCall(tool=name, arguments=arguments)
        putting = channel.calls.put(call)
        try:
            asyncio.run_coroutine_threadsafe(putting, channel.loop)
        except RuntimeError:
            putting.close()
            return _no_running_step(message_id, session_id)
        try:
            ok, output = call.reply.result(timeout=_CALL_WAIT_SECONDS)
        except concurrent.futures.TimeoutError:
            return _refused(
                message_id, _NO_RUNNING_STEP, f"{name}: the model step did not run the call"
            )
        return _answered(
            message_id, {"content": [{"type": "text", "text": output}], "isError": not ok}
        )
```

2. **`topologies/session/producers/lifecycle.py`**, in `deliver_to_channel`, as card 388 writes it. Old:

```python
    config.channels.deliver(config.session_id, result.call_id, result.ok, answer_text(result))
```

New:

```python
    config.channels.deliver(config.session_id, result.call_id, answer_text(result), ok=result.ok)
```

3. **`tests/orchestration/mcp_channel/test_mcp_channel.py`**. Old:

```python
            channels.deliver(SID, "c1", True, "delivered")
```

New:

```python
            channels.deliver(SID, "c1", "delivered", ok=True)
```

### Content assertions

- `sh -c '! grep -nE "K[0-9]{3}|§|msg_id" topologies/session/model_drivers/mcp_channel.py'`
- `git diff --exit-code -- tests/orchestration/fixtures`

### Command exit codes

- `uv run --project . ruff check topologies/session tests/orchestration/mcp_channel` returns 0
- `uv run --project . ruff format --check topologies/session tests/orchestration/mcp_channel` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/model_drivers/mcp_channel.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/model_drivers/mcp_channel.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/mcp_channel tests/orchestration/session/test_harness_calls_recorded.py tests/test_harness_drivers_129.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_mcp_channel.py` plays a program that calls the session's tools, and pins the record of one run.

## rules

- 14: one method finds what is asked, one answers what needs no waiting, and one makes a call and waits for it. `ok` is given by name.
- 16: an id is handed back as it came, so its type is `object`.
- 20: the step that opened the channel answers every call left on it when it ends, as today.

## done criteria

`handle_jsonrpc` says what becomes of each method, and no more.

## notes

`McpCall` and `McpChannel` keep their annotation until the pass after the sixth (direction 27).

A call with no channel is refused before its arguments are looked at, as today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and the two calls of one method, one concept.

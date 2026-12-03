# Sprint 445 — the MCP channels move to an McpChannels on the session service (stage 8, wave C, card C3)

```yaml
---
id: 445
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave C — process-wide tables)
pass_kind: architecture
depends_on: [444]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The third process-wide table to its owner, and the first that is a true cross-session registry. `mcp_channel.py` holds a module-global `_CHANNELS: dict[str, McpChannel]` (`:66`), one channel per session, reached three ways: `open_channel(session_id, tools)` (`:71`, the session build registers/unregisters its channel), `deliver(session_id, ...)` (`:103`, the session delivers a tool result to its channel), and `handle_jsonrpc(session_id, message)` (`:123`, the DAEMON routes an inbound JSON-RPC message into a running session's channel). The daemon reaching across into a running session's channel by id is the only reason this is a shared registry.

OWNER: the `SessionRegistry` (the session service — `session_registry.py`, held by the daemon's `App.registry`). `_CHANNELS` is a table ABOUT sessions (keyed by session id), which the design assigns to the session service (§ Process-wide tables). Introduce `class McpChannels` owning the dict (encapsulating open/register/unregister/get/deliver/handle_jsonrpc), and make it a field on `SessionRegistry`.

- Add `class McpChannels` to `mcp_channel.py`: it owns `self._channels: dict[str, McpChannel]` and exposes the current four operations as methods — `open(session_id, tools)` (the context manager that registers and unregisters), `deliver(session_id, call_id, ok, output)`, `handle_jsonrpc(session_id, message)`, keeping each body's behaviour byte-identical. The module-level functions are deleted.
- `SessionRegistry` gains a `McpChannels` field (one per registry).
- Thread it to the two seams that exist:
  - **Session side.** `session_topology(config: SessionConfig)` builds the producers that call `open_channel`/`deliver`. Add a `channels: McpChannels` field to `SessionConfig`; the model step's `open_channel(...)` (`session/__init__.py:972`) and `_session_tool_factory`'s `deliver(...)` (`:899`) use `config.channels`. The daemon/registry builds `SessionConfig` with `registry.channels`.
  - **Daemon side.** substrate-ui `server.py:5034` `handle_jsonrpc(session_id, message)` calls `app.registry.channels.handle_jsonrpc(session_id, message)`.
- Delete the module-global `_CHANNELS`.

Behaviour-preserving: one `McpChannels` per registry (one registry per daemon), keyed by session id, so a session registers its channel and the daemon routes to it exactly as the module global gave. The record is untouched (the channel is the MCP transport, not emitted).

## prerequisites

- 444 (C2: the cross-repo owner-object pattern, the boundary-contract update, `SessionConfig` as the session-build seam).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/session/mcp_channel.py` IN FULL — `_CHANNELS`, `open_channel`, `deliver`, `handle_jsonrpc`, `tool_list`, `McpChannel`.
- `src/substrate/topologies/session/__init__.py` — `session_topology`/`SessionConfig` (`:1251`), the `open_channel` call (`:972`), `_session_tool_factory`/`deliver` (`:880-899`).
- `src/substrate/topologies/session_registry.py` — `SessionRegistry`, where it builds `SessionConfig`, the `stop_owner`/session-end path.
- `../substrate-ui/server.py` — `handle_jsonrpc` call (`:5034`), where `SessionConfig` is built for a session open (the `resolve_driver_context`/`session_topology` region), `App.registry`.
- `../substrate-ui/substrate_boundary.py` and `substrate/tests/substrate_ui_boundary_names.py` (the boundary contract — `handle_jsonrpc`/`McpChannels` crossing it) and the mcp/channel tests in both repos (grep `open_channel|handle_jsonrpc|mcp_channel`).

## signal contract

### Emits
No new tag. Records byte-identical.

### Invariants
- `_CHANNELS` module global is gone; `McpChannels` owns the dict and is a field on `SessionRegistry`; the three operations are its methods.
- The session build reads `config.channels`; the daemon routes through `app.registry.channels`; `SessionConfig` carries the `McpChannels`.
- A session's channel registers on open and unregisters on close; the daemon routes an inbound JSON-RPC to the right session's channel; `deliver` reaches the same channel — all byte-identical.

## artifact contract

### Files modified
- `src/substrate/topologies/session/mcp_channel.py`, `session/__init__.py`, `session_registry.py`
- `../substrate-ui/server.py`, `../substrate-ui/substrate_boundary.py` (if the crossing names change)
- `tests/substrate_ui_boundary_names.py` + the pinned count, if `McpChannels`/`handle_jsonrpc` crossing changes
- the mcp/channel tests in both repos; `WORKING_AGREEMENT.md` (`McpChannels` home)

### Content assertions
- `grep -rn '_CHANNELS' src/substrate` returns nothing.
- `mcp_channel.py` defines `class McpChannels`; `SessionRegistry` has an `McpChannels` field; `SessionConfig` has a `channels` field.

### Command exit codes
- substrate: `.venv/bin/python -m pytest -m "not realmodel" -q` 0.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean (both repos).

## observation contract

- A test opens a session's channel through one `McpChannels`, routes a `tools/call` JSON-RPC to it by session id (as the daemon does), and asserts it reaches that session's channel and `deliver` returns the result to the same channel — the same end-to-end path the module global gave. A second registry's channels are independent. The existing MCP channel tests (`tools/list`, `tools/call`, the wait-for-running-step path) pass against an `McpChannels` instance.
- The golden master and `test_mcp_channel_284` stay green.

## done criteria

The MCP channels live in an `McpChannels` the `SessionRegistry` owns; the session build reaches it through `SessionConfig`, the daemon through `app.registry.channels`; the module global is gone; registering, routing and delivering are byte-identical; both repos' suites green. C4 then moves `background.TABLE` (the bash-task table) to the session service.

## notes

Behaviour-preserving: the daemon-routes-into-a-running-session path is the thing to protect — an inbound `tools/call` must reach the channel the session opened, and `deliver` must reach the same one. If a channel is not found where it was, the `SessionConfig` thread or the `app.registry.channels` lookup is wrong. Keep `tool_list` and the JSON-RPC envelope shapes. This card is larger than C1/C2 because the owner is not already at the call sites — thread it through `SessionConfig` (session) and `app.registry` (daemon); do not reintroduce a module default. Grep both repos for every `open_channel`/`deliver`/`handle_jsonrpc` caller.

## self-review checklist

- [ ] `McpChannels` owns the dict and is a `SessionRegistry` field; `_CHANNELS` deleted; the three ops are methods.
- [ ] `SessionConfig.channels` threads to the session build; the daemon routes via `app.registry.channels`; the boundary contract updated if a crossing name changed.
- [ ] Register/route/deliver byte-identical (tested end-to-end); two registries' channels independent; golden master + `test_mcp_channel_284` green.
- [ ] `grep '_CHANNELS' src/substrate` empty; `WORKING_AGREEMENT.md` records the home; both repos' suites + mypy + lint green.
```

# Sprint 438 — ToolContext: the producer builds and passes it, bodies accept it (stage 8, wave B, card B0)

```yaml
---
id: 438
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave B — ToolContext)
pass_kind: architecture
depends_on: [437]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The EXPAND phase of the ToolContext Parallel Change. Today three ambient ContextVars carry per-call state into the tool bodies: `_BASH_PROGRESS_CTX` (who to attribute progress to), `_TOOL_CANCEL_HOOKS` (the cancel-hook list), and the kernel's `_CURRENT_RUNTIME` (the runtime and, through it, the record root). This card introduces a `ToolContext` the producer builds once per call and passes as the body's second argument — WITHOUT removing or reading away the ContextVars yet. Behaviour-preserving: nothing reads `ctx` in this card, the ContextVars stay set and read exactly as today, and the golden master is byte-identical.

- `class ToolContext(Struct, frozen=True)` (build-time only, never emitted — no `SESSION_KINDS`, no wire): `runtime: Any`, `record_root: str | None`, `call_id: str`, `report_progress: Callable[[str], None]`, `on_cancel: Callable[[Callable[[], None]], None]`. Callables are allowed because it is never serialized. Home: `tool_loop/tools.py` beside `Tool`.
- `Tool.run` becomes `Callable[[Any, ToolContext | None], Any]` — `ctx` is the OPTIONAL second parameter (default `None`), so a test or caller that calls `tool.run(decode_args(...))` is unchanged; the producer passes a real `ctx`.
- Every tool body gains `ctx: ToolContext | None = None` as its last parameter and IGNORES it (it still reads the ContextVars as today). The `partial(_body, root)` registrations are unchanged; `run(args, ctx)` reaches `_body(root, args, ctx)`.
- The producer (`tool_loop/__init__.py:405-444`) builds `ToolContext` once per call from what it already has: `call_id`; `report_progress` a closure that emits a progress chunk attributed to `(call_id, tool, step)` the same way `_BASH_PROGRESS_CTX` is read today; `on_cancel = lambda hook: cancel_hooks.append(hook)` over the existing `cancel_hooks` list; `runtime = _CURRENT_RUNTIME.get()`; `record_root = current_record_root()`. It KEEPS setting `_BASH_PROGRESS_CTX` and `_TOOL_CANCEL_HOOKS` (they are read until B-contract). It calls `entry.run(decode_args(entry, args), ctx)`.

## prerequisites

- 437 (wave A complete: every tool reads a typed args Struct; `Tool.run` is `Callable[[Any], Any]`).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/tool_loop/tools.py` IN FULL — `Tool`, every `_<tool>` body signature, `_BASH_PROGRESS_CTX`, `_TOOL_CANCEL_HOOKS`, `on_tool_cancel`, `current_record_root`/the record-root read in `_read_image`.
- `src/substrate/topologies/tool_loop/__init__.py` — the tool-call producer (`:405-444`), the ContextVar sets, `decode_args` call.
- `src/substrate/topologies/tool_loop/delegate.py`, `runs/hold.py`, `runs/build.py`, `runs/review.py`, `substrate_tools.py`, `session/skills.py` — every `run`/`_*_impl`/maker body gets the `ctx` parameter too.
- `tests/support/tool_bytes.py` (the harness that calls `tool.run`) and the session model step that drives the tool producer.

## signal contract

### Emits
No new tag. Records byte-identical. `ToolContext` is build-time, never on the wire.

### Invariants
- `ToolContext` is defined; `Tool.run` takes `(args, ctx=None)`; every body accepts `ctx` and ignores it; the producer builds and passes a real `ToolContext` and still sets the two ContextVars.
- No body reads `ctx` in this card; behaviour and the record are byte-identical.

## artifact contract

### Files modified
- `src/substrate/topologies/tool_loop/tools.py`, `__init__.py`, `delegate.py`, `runs/hold.py`, `runs/build.py`, `runs/review.py`, `substrate_tools.py`, `session/skills.py`

### Content assertions
- `tools.py` defines `class ToolContext(Struct, frozen=True)`; `Tool.run`'s annotation is `Callable[[Any, ToolContext | None], Any]`; every body's signature ends in `ctx: ToolContext | None = None`.
- The producer constructs a `ToolContext(...)` and calls `entry.run(decode_args(...), ctx)`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- `.venv/bin/python -m pytest tests/test_tool_args_*.py tests/test_tool_loop_topology.py tests/test_mcp_channel_284.py -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- The golden master and the per-tool byte tests (431-437) stay green — nothing reads `ctx`, the ContextVars still carry the per-call state, so every recorded `ToolCall`/`ToolResult` is byte-identical.
- A new test asserts the producer builds a `ToolContext` with the right `call_id`/`runtime`/`record_root` for a sample tool call (so B1-B3 have something to read), and that `report_progress`/`on_cancel` are callable and wired to the same chunk-emit and cancel-hook list as the ContextVars.

## done criteria

`ToolContext` exists and the producer builds and passes it to every tool body as an ignored optional second argument; the ContextVars are still set and read; behaviour and the record are byte-identical; the tool tests green. B1-B3 then move each reader onto `ctx`; B-contract removes the ContextVars.

## notes

Behaviour-preserving EXPAND: if the golden master moves or a tool test fails, a body signature or the producer call is wrong — STOP and report. Do NOT remove or stop setting the ContextVars; do NOT read `ctx` in any body (that is B1-B3). Keep `ctx` optional so existing `tool.run(...)` callers are unchanged. Grep that every `entry.run(` / `tool.run(` site still type-checks with the new signature.

## self-review checklist

- [ ] `ToolContext` defined (build-time, callables, off the wire); `Tool.run` takes `(args, ctx=None)`; every body ends in `ctx: ToolContext | None = None` and ignores it.
- [ ] The producer builds `ToolContext` (call_id, report_progress, on_cancel over `cancel_hooks`, runtime, record_root) and passes it; it still sets both ContextVars.
- [ ] Golden master byte-identical; the 431-437 byte tests + mcp + tool tests green; mypy + lint clean.
- [ ] No body reads `ctx`; no ContextVar removed.
```

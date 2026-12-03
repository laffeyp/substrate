# Sprint 440 — the cancel path registers through ctx.on_cancel (stage 8, wave B, card B2)

```yaml
---
id: 440
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave B — ToolContext)
pass_kind: architecture
depends_on: [439]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The second reader migration of wave B. Today a tool body registers a cancel hook with `on_tool_cancel(hook)` (`tools.py:681`), which appends to the `_TOOL_CANCEL_HOOKS` ContextVar's list (or no-ops when the list is `None`, outside a producer call). The producer runs that list on `CancelledError`. B0 put the same list behind `ctx.on_cancel` (`cancel_hooks.append`). Move the three registering bodies onto `ctx.on_cancel`. Behaviour-preserving: the same hooks land in the same list, so a cancelled call runs the identical stops.

- `tools.py:541` (the walking tool's `on_tool_cancel(stop.set)`) and `tools.py:775` (bash's `on_tool_cancel(_cancel)`): `if ctx is not None: ctx.on_cancel(hook)`. The `if ctx is not None` guard reproduces `on_tool_cancel`'s no-op when there is no call context (a direct non-producer call), matching the `None`-list no-op exactly.
- `delegate.py` reads the list three ways: `on_tool_cancel(_interrupter(...))` (`:337`), `cancel_hooks=_TOOL_CANCEL_HOOKS.get()` passed to `_session_child` (`:292`), and `hooks = _TOOL_CANCEL_HOOKS.get()` captured before the fanout executor threads (`:380`, "threads do not inherit context variables"). Replace all three with `ctx.on_cancel`, the registrar closure — it is a bound method over the producer's list, so it crosses the thread boundary with no ContextVar inheritance. `:337` becomes `ctx.on_cancel(_interrupter(...))`. `_session_child` takes a `register_cancel: Callable[[Callable[[], None]], None]` parameter in place of `cancel_hooks: list`, and calls `register_cancel(hook)` where it did `cancel_hooks.append(hook)`; its two call sites pass `ctx.on_cancel`. The fanout captures `register = ctx.on_cancel` (guarded for `ctx is None`) and each `_one` child registers through it. No child reads `_TOOL_CANCEL_HOOKS`.
- LEAVE `on_tool_cancel` and `_TOOL_CANCEL_HOOKS` in place — the producer still sets the ContextVar. B-contract removes them with the other two ContextVars. Do NOT touch the progress path (done, B1) or the `_CURRENT_RUNTIME`/record-root reads (B3).

## prerequisites

- 439 (bash reads `ctx.report_progress`; the `ctx is not None` guard idiom; `_build_tool_context`).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/tool_loop/tools.py` — `on_tool_cancel`/`_TOOL_CANCEL_HOOKS` (`:676-686`), the walking-tool `on_tool_cancel(stop.set)` (`:541`), bash's `on_tool_cancel(_cancel)` (`:775`), `ToolContext.on_cancel`.
- `src/substrate/topologies/tool_loop/delegate.py` IN FULL — `run` (it receives `ctx`), `_session_child` (its `cancel_hooks` param and where it appends), `_single`/`_to_standing` (`:337`), `_fanout`/`_one` (`:362-390`), `_interrupter`, the producer's `cancel_hooks` list.
- `src/substrate/topologies/tool_loop/__init__.py` — the producer's `cancel_hooks = []`, `ctx.on_cancel` wiring, the `CancelledError` loop that runs the hooks (`:457-466`).
- The delegate-cancel and interrupt tests: `tests/test_interrupt_e2e.py`, `tests/test_delegate_*` (the fanout/standing cancel paths).

## signal contract

### Emits
No new tag. Cancel behaviour and records byte-identical.

### Invariants
- The three bodies register through `ctx.on_cancel`; no body calls `on_tool_cancel` or reads `_TOOL_CANCEL_HOOKS`; `_session_child` takes a registrar, not the list; no fanout child reads the ContextVar.
- A cancelled call (bash, a walking tool, a single delegate, a fanout, a standing session) runs the identical stop hooks; the producer's `CancelledError` loop is unchanged.
- `on_tool_cancel`/`_TOOL_CANCEL_HOOKS` remain (removed at B-contract); the progress and runtime reads are untouched.

## artifact contract

### Files modified
- `src/substrate/topologies/tool_loop/tools.py`, `src/substrate/topologies/tool_loop/delegate.py`
- any test that drove cancel through `_TOOL_CANCEL_HOOKS` directly (grep and name it)

### Content assertions
- `grep -n 'on_tool_cancel\|_TOOL_CANCEL_HOOKS' src/substrate/topologies/tool_loop/tools.py src/substrate/topologies/tool_loop/delegate.py` shows only the definitions in `tools.py` — no caller in a body, no read in delegate.
- `_session_child` has a `register_cancel` parameter; `delegate.py` contains `ctx.on_cancel(`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_interrupt_e2e.py tests/test_delegate_fanout_cancel_shuts_children_168.py tests/test_golden_master_18_360.py -q` 0 (name the actual delegate-cancel test from the grep), golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test cancels an in-flight bash call and asserts its process group is killed (the `_cancel` hook ran), and cancels a delegate fanout and asserts every child session is stopped (each child's interrupter ran) — the same assertions as before this card, now driven through `ctx.on_cancel`. The no-context path (bash called with `ctx=None`) registers nothing and does not raise.
- `test_interrupt_e2e.py` and the delegate-cancel tests stay green; the golden master is byte-identical.

## done criteria

The walking tool, bash and delegate register their stop hooks through `ctx.on_cancel`; `_session_child` takes a registrar; no body calls `on_tool_cancel` or reads `_TOOL_CANCEL_HOOKS`; a cancelled call runs the identical stops; the helper and ContextVar remain for B-contract; the progress and runtime reads are untouched; the interrupt and delegate-cancel tests green. B3 then moves the `_CURRENT_RUNTIME`/record-root/`hold.py` reads onto `ctx`.

## notes

Behaviour-preserving: the registrar `ctx.on_cancel` is a bound method over the producer's cancel list — passing it to `_session_child` and the fanout children keeps every stop hook in the one list the producer runs on cancel. If a cancel test fails, a hook is not reaching that list — trace the registrar through the threads. Keep the `ctx is None` no-op. Do NOT remove `on_tool_cancel`/`_TOOL_CANCEL_HOOKS` (B-contract). Do NOT touch `report_progress` or the `_CURRENT_RUNTIME`/record-root reads.

## self-review checklist

- [ ] Walking tool, bash, delegate (`:337`, `_session_child`, fanout) register through `ctx.on_cancel`; `ctx is None` no-op kept.
- [ ] `_session_child` takes `register_cancel`, not the list; no fanout child reads `_TOOL_CANCEL_HOOKS`; grep shows no body-side caller.
- [ ] Cancel behaviour byte-identical: bash process-group kill and fanout child-stop both run; golden master byte-identical; interrupt + delegate-cancel tests green.
- [ ] `on_tool_cancel`/`_TOOL_CANCEL_HOOKS` kept; progress + runtime reads untouched; mypy + lint green.
```

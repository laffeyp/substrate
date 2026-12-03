# Sprint 441 — the runtime, record-root and caller reads move to ctx (stage 8, wave B, card B3)

```yaml
---
id: 441
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave B — ToolContext)
pass_kind: architecture
depends_on: [440]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The last reader migration of wave B. Two tool bodies still reach the ambient state directly instead of through the `ctx` the producer passes:

- `tools.py:442` (the image tool that stores a blob — `rec_root = current_record_root()`, imported `:389`). Read `ctx.record_root` instead: `rec_root = Path(ctx.record_root) if ctx is not None and ctx.record_root is not None else None`, then use `rec_root` exactly as before (the `None` branch unchanged).
- `hold.py:_caller_call_seq` (`:64-80`) reads all three ambients — `_CURRENT_RUNTIME.get()`, `_BASH_PROGRESS_CTX.get()` (the `(call_id, tool, step)` tuple, B1's flagged second reader), and `api.current_record_root()` — to return the caller's runtime and the seq of the running `ToolCall`. Take `ctx` and read `ctx.runtime`, `ctx.call_id`, `ctx.record_root`: `_caller_call_seq(ctx)` returns `None` when `ctx is None or ctx.runtime is None or ctx.record_root is None`; else `call_id = ctx.call_id`, `root = Path(ctx.record_root)`, `runtime = ctx.runtime`, and the record scan for the matching `call_id` is unchanged. Thread `ctx` from the run-tool body (`make_run_tool`'s `_run`, which holds `ctx`) through `RunTable.start(..., ctx)` to `_caller_call_seq(ctx)`. Check `build.py`/`review.py` for their own `_caller_call_seq`/`RunTable.start` callers and thread `ctx` the same way if present.

Behaviour-preserving: the image blob is stored at the same root; `_caller_call_seq` returns the same `(runtime, seq)`, so `TopologyRunStarted.call_seq` is byte-identical. After this card no tool body reads `_BASH_PROGRESS_CTX`, `_TOOL_CANCEL_HOOKS`, or `_CURRENT_RUNTIME` — the producer still sets the first two (dead) and reads `_CURRENT_RUNTIME` to build `ctx` (the kernel keeps it; its removal is the later Runtime stage, not this one).

## prerequisites

- 440 (cancel reads `ctx`; `ctx is None` guard idiom; the producer builds `ctx.runtime`/`ctx.record_root`/`ctx.call_id`).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/tool_loop/tools.py` — the image tool reading `current_record_root()` (`:389`, `:442`), `ToolContext` (`:170`, note `record_root: str | None`).
- `src/substrate/topologies/runs/hold.py` IN FULL — `_caller_call_seq` (`:64-80`), `RunTable.start` (`:90-124`) and its `TopologyRunStarted` injection, `make_run_tool`/`_run` (where the body holds `ctx`).
- `src/substrate/topologies/runs/build.py`, `src/substrate/topologies/runs/review.py` — any `_caller_call_seq`/`RunTable.start` call.
- `src/substrate/topologies/tool_loop/__init__.py` — `_build_tool_context` (`ctx.runtime`/`ctx.record_root`/`ctx.call_id`, `:186-200`) — the producer's reads STAY.
- The run and image tests: `tests/test_callers_hold_330.py`, the image-tool test, and whichever test pins `TopologyRunStarted.call_seq`.

## signal contract

### Emits
No new tag. `TopologyRunStarted` (with `call_seq`) and the image tool's records are byte-identical.

### Invariants
- The image tool reads `ctx.record_root`; `_caller_call_seq(ctx)` reads `ctx.runtime`/`ctx.call_id`/`ctx.record_root`; `ctx` is threaded from the run-tool body through `RunTable.start`.
- No tool body reads `_BASH_PROGRESS_CTX`, `_TOOL_CANCEL_HOOKS`, or `_CURRENT_RUNTIME`; the producer's reads and sets are untouched; the kernel's `_CURRENT_RUNTIME` is untouched.

## artifact contract

### Files modified
- `src/substrate/topologies/tool_loop/tools.py`, `src/substrate/topologies/runs/hold.py` (and `build.py`/`review.py` if they thread the caller seq)
- any test that drove these reads through a ContextVar directly (grep and name it)

### Content assertions
- `grep -rn '_CURRENT_RUNTIME\|_BASH_PROGRESS_CTX\|current_record_root' src/substrate/topologies/tool_loop/tools.py src/substrate/topologies/runs/hold.py` shows no READ in a tool body (only `ToolContext`'s field and, in `__init__.py`, the producer).
- `_caller_call_seq` takes a `ctx` parameter; the image tool references `ctx.record_root`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_callers_hold_330.py tests/test_golden_master_18_360.py -q` 0, golden master byte-identical (name and run the image-tool test too).
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test starts a run from inside a tool and asserts the `TopologyRunStarted.call_seq` injected into the caller's record equals the seq of the running `ToolCall` — the same value as before this card, now sourced from `ctx`. Outside a caller's tool (`ctx is None`), `_caller_call_seq` returns `None` and no `TopologyRunStarted` is injected, as before.
- The image tool stores its blob at the same record root (its recorded result is byte-identical). The golden master is byte-identical.

## done criteria

The image tool and `_caller_call_seq` read the runtime, record root and caller call-id from `ctx`, not the ContextVars; `TopologyRunStarted.call_seq` and the image record are byte-identical; the producer and kernel reads are untouched; the run and image tests green. Wave B's readers are all migrated; B-contract then removes `_BASH_PROGRESS_CTX`, `_TOOL_CANCEL_HOOKS`, `on_tool_cancel` and `_emit_bash_progress`.

## notes

Behaviour-preserving: `ctx.record_root` is a `str` (the producer stringified the Path); wrap it in `Path(...)` where the body wants a Path. If `TopologyRunStarted.call_seq` differs, the record scan is reading the wrong root or call_id — `ctx.record_root`/`ctx.call_id` must equal what the ContextVars held for that call. Do NOT touch the producer's `_CURRENT_RUNTIME` read or the kernel ContextVar (later stage). Do NOT remove any ContextVar (B-contract).

## self-review checklist

- [ ] Image tool reads `ctx.record_root`; `_caller_call_seq(ctx)` reads `ctx.runtime`/`ctx.call_id`/`ctx.record_root`; `ctx` threaded through `RunTable.start` (and build/review if present).
- [ ] No tool body reads `_BASH_PROGRESS_CTX`/`_TOOL_CANCEL_HOOKS`/`_CURRENT_RUNTIME`; producer + kernel untouched.
- [ ] `TopologyRunStarted.call_seq` and the image record byte-identical; golden master byte-identical; run + image tests green.
- [ ] `Path(ctx.record_root)` where a Path is needed; `ctx is None` returns `None`/`None`-root as before; mypy + lint green.
```

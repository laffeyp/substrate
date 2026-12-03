# Sprint 442 — remove the two tool ContextVars, the contract phase (stage 8, wave B, card B-contract)

```yaml
---
id: 442
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave B — ToolContext)
pass_kind: architecture
depends_on: [441]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The contract phase of the ToolContext Parallel Change. Every tool body now reads its per-call state from `ctx` (sprints 439-441): bash progress through `ctx.report_progress` (B1), the cancel path through `ctx.on_cancel` (B2), the runtime/record-root/caller seq through `ctx` (B3). The two tool ContextVars and their helpers are dead on the read side. Remove them.

- `tools.py`: delete `_BASH_PROGRESS_CTX` (`:145`), `_emit_bash_progress` (`:150`, dead since B1), `_TOOL_CANCEL_HOOKS` (`:676`) and `on_tool_cancel` (`:681`, dead since B2). Drop the now-unused `import contextvars as _contextvars` if nothing else uses it.
- `__init__.py` (the producer): delete the `from .tools import _BASH_PROGRESS_CTX, _TOOL_CANCEL_HOOKS` import (`:448`) and the two `.set`/`.reset` pairs (`_progress_token` `:450`/`:468`, `_hooks_token` `:455`/`:467`). KEEP `cancel_hooks: list[Any] = []`, the `CancelledError` loop that runs it (`:457-466`), `ctx.on_cancel = cancel_hooks.append` in `_build_tool_context`, and `emit_tool_progress` (the producer's own emit helper, which reads the kernel `_CURRENT_RUNTIME` to enqueue — untouched).
- Rework the three tests/oracles that still name the removed symbols so they neither import a deleted name nor change what they compare:
  - `test_toolcontext_expand_438.py:41` asserts `ctx.on_cancel` lands a hook in `_TOOL_CANCEL_HOOKS.get()`. Re-point it to assert against the producer's `cancel_hooks` list directly (or the ToolContext the test builds), keeping the same behavioural check.
  - `delegate_pre_seam_434.py` and `test_tool_args_rest_of_suite_433.py:188` are verbatim pre-seam body copies that call `on_tool_cancel`/read `_BASH_PROGRESS_CTX`/`_emit_bash_progress`. These copies exist to byte-compare the OLD body's RECORDED output against the new; the cancel/progress calls are side effects that produce none of the compared bytes. Give each copy a module-local no-op stub for the removed name(s) (or drop the side-effecting call), so the oracle still runs and still compares the same recorded bytes. Do NOT change what either test asserts.

The kernel `_CURRENT_RUNTIME` stays — its removal is the later Runtime stage, not this one. Behaviour-preserving: the removed symbols had no reader; progress and cancel still flow through `ctx`, so every record is byte-identical.

## prerequisites

- 441 (all three readers migrated to `ctx`; no tool body reads the two ContextVars).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/tool_loop/tools.py` — the four symbols to delete (`:145`, `:150`, `:676`, `:681`) and `import contextvars`.
- `src/substrate/topologies/tool_loop/__init__.py` — the producer's import (`:448`), the `.set`/`.reset` pairs, `cancel_hooks`, the `CancelledError` loop, `_build_tool_context`, `emit_tool_progress`.
- `tests/test_toolcontext_expand_438.py` (the `_TOOL_CANCEL_HOOKS` assertion), `tests/support/delegate_pre_seam_434.py`, `tests/test_tool_args_rest_of_suite_433.py` (the `_old_bash` copy).
- A fresh `grep -rn '_BASH_PROGRESS_CTX\|_TOOL_CANCEL_HOOKS\|on_tool_cancel\|_emit_bash_progress' src tests ../substrate-ui` — read EVERY hit; nothing outside the deletions and the three reworked copies may remain.

## signal contract

### Emits
No new tag. All records byte-identical.

### Invariants
- The four symbols are gone from `src`; the producer sets no tool ContextVar; `cancel_hooks` and the `CancelledError` loop and `emit_tool_progress` and the kernel `_CURRENT_RUNTIME` remain.
- `grep -rn '_BASH_PROGRESS_CTX\|_TOOL_CANCEL_HOOKS\|on_tool_cancel\|_emit_bash_progress' src` is empty; in `tests` only the three reworked copies' local stubs remain (no import of a deleted name).

## artifact contract

### Files modified
- `src/substrate/topologies/tool_loop/tools.py`, `src/substrate/topologies/tool_loop/__init__.py`
- `tests/test_toolcontext_expand_438.py`, `tests/support/delegate_pre_seam_434.py`, `tests/test_tool_args_rest_of_suite_433.py`

### Content assertions
- `grep -rn '_BASH_PROGRESS_CTX\|_TOOL_CANCEL_HOOKS\|on_tool_cancel\|_emit_bash_progress' src/substrate` returns nothing.
- The producer's `cancel_hooks = []` and its `CancelledError` loop remain (grep).

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_tool_progress.py tests/test_interrupt_e2e.py tests/test_delegate_session_child_333.py -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- Progress and cancel still work end to end: a streaming bash run records its `ToolProgress` envelopes, a cancelled bash kills its process group, a cancelled fanout stops its children — all through `ctx`, with the two ContextVars gone. The golden master is byte-identical.
- `test_interrupt_e2e.py`, `test_tool_progress.py` and the delegate-cancel tests stay green.

## done criteria

`_BASH_PROGRESS_CTX`, `_TOOL_CANCEL_HOOKS`, `on_tool_cancel` and `_emit_bash_progress` are gone; the producer sets no tool ContextVar; progress and cancel flow through `ctx`; every record is byte-identical; no `src` reference and no stale test import of the removed names remains. Wave B is complete: the tool's per-call state is a passed `ToolContext`, not three ambient ContextVars.

## notes

Behaviour-preserving removal: the four symbols are dead on the read side after B1-B3, so deleting them changes no record. If a test fails to import, it names a deleted symbol — give that oracle copy a local stub, do not re-add the symbol to `src`. Keep `cancel_hooks`, the `CancelledError` loop, `emit_tool_progress` and the kernel `_CURRENT_RUNTIME`. Grep both repos.

## self-review checklist

- [ ] Four symbols deleted from `tools.py`; producer's two `.set`/`.reset` pairs and the import gone; `cancel_hooks`/`CancelledError` loop/`emit_tool_progress`/kernel `_CURRENT_RUNTIME` kept.
- [ ] `grep` of the four names over `src/substrate` empty; the three oracle/test copies reworked with local stubs, asserting the same thing.
- [ ] Progress + cancel work through `ctx` (streaming bash, bash kill, fanout stop); golden master byte-identical; full suite + interrupt + progress + delegate tests green.
- [ ] mypy + lint green; both repos grepped.
```

# Sprint 439 — bash reads ctx.report_progress, not _BASH_PROGRESS_CTX (stage 8, wave B, card B1)

```yaml
---
id: 439
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave B — ToolContext)
pass_kind: architecture
depends_on: [438]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The first reader migration of wave B. Today `_bash` reads the `_BASH_PROGRESS_CTX` ContextVar (`tools.py:772`) to learn the `(call_id, tool, step)` to attribute its streamed `ToolProgress` chunks to, and calls `_emit_bash_progress(progress, chunk=, offset=, eof=)` (`:787`, `:809`). Move that read onto the `ToolContext` the producer already passes (sprint 438): `_bash` calls `ctx.report_progress(chunk=, offset=, eof=)` and never touches `_BASH_PROGRESS_CTX`. Behaviour-preserving: the recorded `ToolProgress` envelopes are byte-identical, because `report_progress` routes to the same `emit_tool_progress(call_id, tool, step, chunk, offset, eof)`.

- Widen `ToolContext.report_progress` from `Callable[[str], None]` to carry the offset and the eof flag bash needs: `report_progress(chunk: str, *, offset: int, eof: bool) -> None`. The producer's closure in `_build_tool_context` (`__init__.py:190`) becomes `emit_tool_progress(call_id=call_id, tool=tool, step=step, chunk=chunk, offset=offset, eof=eof)` — identical bytes to what `_emit_bash_progress` emits. Drop B0's internal running-offset count; the caller owns the offset.
- `_bash`: delete `progress = _BASH_PROGRESS_CTX.get()`; drive emission off `ctx`. Bash nulls `progress` to stop emitting after a broken emitter (`:789`), which a frozen `ctx` can't do — replace it with a local `emit_progress = ctx is not None`, flipped to `False` on the emitter exception. The `nonlocal`, the `if not chunk or progress is None` guard (`:781`), and the `if progress is not None and (shell_done or timed_out)` guard (`:807`) move onto `emit_progress`. The two emit sites call `ctx.report_progress(chunk=..., offset=emitted, eof=...)` (ctx is non-None whenever `emit_progress` is True). When `ctx is None` (a direct non-producer call), bash emits no progress, exactly as a `None` ContextVar did.
- LEAVE `_BASH_PROGRESS_CTX` (the ContextVar) and `_emit_bash_progress` (its now-unused helper) in place — the producer still sets the ContextVar. B-contract removes all three ContextVars and the dead helpers together. Do NOT touch the cancel path or the runtime/record-root reads (B2, B3).

## prerequisites

- 438 (ToolContext built and passed; `report_progress`/`on_cancel` wired; `_build_tool_context`).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/tool_loop/tools.py` — `ToolContext` (`:170`), `_emit_bash_progress` (`:150`), `_BASH_PROGRESS_CTX` (`:145`), the `_bash` progress loop (`:768-812`: `_pump`, the two emit sites, the `progress = None` disable).
- `src/substrate/topologies/tool_loop/__init__.py` — `emit_tool_progress` (`:149`), `_build_tool_context`/`report_progress` (`:181-205`), the producer still setting `_BASH_PROGRESS_CTX` (`:427`).
- `tests/test_tool_progress.py` and `tests/test_toolcontext_expand_438.py` (its `report_progress` assertion changes with the signature).

## signal contract

### Emits
`ToolProgress` — the same tag, byte-identical payloads (`call_id`, `tool`, `step`, `chunk`, `offset`, `eof`) as before.

### Invariants
- `_bash` reads no ContextVar for progress; it calls `ctx.report_progress(chunk, offset=, eof=)`; the recorded `ToolProgress` stream for a streaming bash run is byte-identical.
- `ToolContext.report_progress` is `Callable[[str, ...], None]` taking `offset` and `eof`; the producer's closure routes to `emit_tool_progress`.
- `_BASH_PROGRESS_CTX` and `_emit_bash_progress` remain (dead, removed at B-contract); the cancel and runtime reads are untouched.

## artifact contract

### Files modified
- `src/substrate/topologies/tool_loop/tools.py`, `src/substrate/topologies/tool_loop/__init__.py`
- `tests/test_toolcontext_expand_438.py` (the `report_progress` signature), and a bash-progress byte test if `test_tool_progress.py` does not already pin the envelopes

### Content assertions
- `_bash` contains no `_BASH_PROGRESS_CTX`; it contains `ctx.report_progress(`.
- `grep -n '_BASH_PROGRESS_CTX' src/substrate/topologies/tool_loop/tools.py` shows only the ContextVar definition (no reader in `_bash`).

### Command exit codes
- `.venv/bin/python -m pytest tests/test_tool_progress.py tests/test_toolcontext_expand_438.py tests/test_golden_master_18_360.py -q` 0, golden master byte-identical.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test runs a streaming bash command through the producer and asserts the recorded `ToolProgress` envelopes — `(call_id, tool, step, chunk, offset, eof)` for every chunk and the final `eof=True` — are byte-identical to the pre-card emission (capture from HEAD or assert the exact sequence). The broken-emitter path (an exception in `report_progress` stops further emits for that run) still holds: after one raise, no further `ToolProgress` for that run.
- `test_tool_progress.py` stays green; the golden master is byte-identical.

## done criteria

`_bash` attributes its streamed progress through `ctx.report_progress`, not `_BASH_PROGRESS_CTX`; the recorded `ToolProgress` is byte-identical; `report_progress` carries offset and eof; the ContextVar and `_emit_bash_progress` remain for B-contract; the cancel and runtime reads are untouched; the progress and golden-master tests green. B2 then moves the cancel path onto `ctx.on_cancel`.

## notes

Behaviour-preserving: if a `ToolProgress` byte differs, the offset or eof routing is wrong — the caller (bash) owns the offset (`emitted`), `report_progress` must not recompute it. Keep the broken-emitter disable (one raise ⟹ silent for the rest of the run). Do NOT remove `_BASH_PROGRESS_CTX`/`_emit_bash_progress` (B-contract). Do NOT touch `on_cancel`/`_TOOL_CANCEL_HOOKS` or the `_CURRENT_RUNTIME`/record-root reads.

## self-review checklist

- [ ] `_bash` drives progress off `ctx`/`emit_progress`; no `_BASH_PROGRESS_CTX` read in `_bash`; both emit sites call `ctx.report_progress`.
- [ ] `report_progress(chunk, *, offset, eof)`; producer closure routes to `emit_tool_progress`; B0 test updated.
- [ ] Streaming `ToolProgress` byte-identical incl. the final `eof=True` and the broken-emitter disable; golden master byte-identical.
- [ ] `_BASH_PROGRESS_CTX`/`_emit_bash_progress` kept; cancel + runtime reads untouched; mypy + lint green.
```

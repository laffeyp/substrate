# Sprint 434 — delegate reads a typed DelegateArgs (stage 8, wave A, card A5a)

```yaml
---
id: 434
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave A — the tool argument)
pass_kind: architecture
depends_on: [433]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

Carry the `Tool[Args]` migration to `delegate`, the first PASSTHROUGH tool (its schema carries `x-args-passthrough`, so the model's whole named-args dict is recorded as `ToolCall.args = [dict]`, and the body reads that dict). Behaviour-preserving; THE RECORD DOES NOT CHANGE — `ToolCall.args` stays `[dict]`, `_named_to_positional`'s passthrough branch and the `x-args-passthrough` schema are untouched.

- `DelegateArgs(Struct, frozen=True)` whose fields match the delegate schema's properties, all optional except as today: `task: str = ""`, `model: str = ""`, `child_session_name: str | None = None`, `context: dict[str, Any] | None = None`, `timeout_seconds: float | None = None`, `children: list[dict[str, Any]] | None = None`. Keep `context` and `children` as raw dicts/list-of-dicts so the body's existing nested handling (`spec.get(...)`, `context.get("parent_seq_range")`) is unchanged.
- `run`/`_delegate` reads `args.task`, `args.model`, `args.child_session_name`, `args.context`, `args.timeout_seconds`, `args.children` instead of `a[0]`/`args.get(...)`. The non-dict fallback `{"task": str(a[0])}` (delegate.py:235) becomes: `decode_args` field-order-zips a non-`[dict]` recorded list `[s]` into `DelegateArgs(task=s)` (the sprint-431 seam already does this), so a bare-string call still yields `task=s` — preserve that.
- The delegate Tool KEEPS its schema dict (with `x-args-passthrough: True`) — it is the model-facing schema and the record-format marker; add `args_type=DelegateArgs`. `decode_args`'s passthrough branch (`msgspec.convert(args[0], DelegateArgs)`) does the decode. Do NOT use `args_schema` for delegate (passthrough tools keep their dict schema).
- The body's `_TOOL_CANCEL_HOOKS.get()` read (delegate.py:278) STAYS — the ContextVar is wave B, not this card.

## prerequisites

- 433 (every built-in core tool migrated; `decode_args`'s passthrough branch; `tests/support/tool_bytes.py`).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/tool_loop/delegate.py` IN FULL — the `make_delegate`/`run` body (`:231`), the `x-args-passthrough` schema (`:415-492`), the nested `children`/`context` handling, the `_TOOL_CANCEL_HOOKS` read (`:278,366`).
- `src/substrate/topologies/tool_loop/tools.py` — `decode_args`'s passthrough branch, `Tool`, `_named_to_positional`'s `x-args-passthrough` branch.
- The delegate tests: `tests/test_delegate_*.py`, `test_delegate_via_standing_session.py`, `test_delegate_session_child_333.py`, and any schema pin (`test_delegate_schema_six_fields.py`).

## signal contract

### Emits
No new tag. Records byte-identical (`ToolCall.args` stays `[dict]`).

### Invariants
- `delegate` carries `args_type=DelegateArgs`; the body reads the Struct; the schema dict with `x-args-passthrough` is unchanged (the model-facing schema is byte-identical).
- The recorded `ToolCall.args` for a delegate call is byte-identical; a bare-string delegate call still yields `task=<string>`.
- Every other tool untouched; `_named_to_positional`/`_TOOL_SCHEMAS`/`decode_args` unchanged.

## artifact contract

### Files modified
- `src/substrate/topologies/tool_loop/delegate.py`
- `tests/test_tool_args_delegate_434.py` (new)

### Content assertions
- `delegate.py` defines `DelegateArgs` and the body reads `args.<field>`; no `a[0]`/`args.get(` for the tool args remains (the nested `context`/`children` dict `.get(` stay).
- `grep` shows the delegate Tool registered with `args_type=DelegateArgs` and still carrying its `x-args-passthrough` schema.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- `.venv/bin/python -m pytest tests/test_tool_args_delegate_434.py tests/test_delegate_session_child_333.py tests/test_delegate_via_standing_session.py -q` 0 (and any `test_delegate_schema*`).
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- `tests/test_tool_args_delegate_434.py` asserts: `decode_args(delegate, [dict])` yields a `DelegateArgs` whose fields equal the old `args.get(...)` values for a table of model dicts (full, task-only, with children, with context, a bare string); the recorded `ToolCall.args` through `parse_tool_call` is byte-identical `[dict]`; the schema the model is shown (`ollama_tools`/the Tool's schema) is byte-identical to today's; the `x-args-passthrough` marker is still present.
- The existing delegate child-session tests pass unchanged (they exercise the real run path through a deterministic child), proving the body reads the Struct correctly end to end.

## done criteria

`delegate` reads a typed `DelegateArgs` decoded from the unchanged recorded `[dict]`; the model-facing schema and the record are byte-identical; the `x-args-passthrough` marker and the ContextVar read stay; the delegate tests green; golden master byte-identical.

## notes

Behaviour-preserving: if a delegate test fails or the arg-equivalence table differs, a field name, default, or the nested handling is wrong — STOP and report. Do not change `_named_to_positional`/`decode_args`/the schema dict; do not remove `x-args-passthrough`; do not touch the `_TOOL_CANCEL_HOOKS` read (wave B). Grep callers: `make_delegate` is called by `session`/`server.py` with its factory signature unchanged, so no paired substrate-ui card — confirm no test calls the delegate body with a raw list.

## self-review checklist

- [ ] `DelegateArgs` matches the schema properties; the body reads it; the bare-string fallback preserved via the field-order decode.
- [ ] The schema dict + `x-args-passthrough` unchanged (model-facing schema byte-identical); `args_type=DelegateArgs` added.
- [ ] Recorded `ToolCall.args` byte-identical `[dict]`; the arg-equivalence table matches; the ContextVar read untouched.
- [ ] Golden master byte-identical; delegate tests green; mypy + lint clean; no stale raw-list delegate caller.
```

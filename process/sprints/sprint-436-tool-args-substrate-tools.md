# Sprint 436 — the substrate_tools makers read typed args (stage 8, wave A, card A5d)

```yaml
---
id: 436
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave A — the tool argument)
pass_kind: architecture
depends_on: [435]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

Carry the `Tool[Args]` migration to the `substrate_tools` makers — `run_topology`, `run_topology_poll`, `inspect_record`, `list_records`, `list_topologies`, `list_applications`, `list_sessions` — the last wave-A tool bodies. Behaviour-preserving; the record does not change.

Apply the PASSTHROUGH RULE (sprints 434, 435, on the BLACKBOARD): a passthrough tool (its schema carries `x-args-passthrough`) whose body validates with custom error text (`_require_key`, the type checks) gets a Struct with ALL `Any` fields, and the body KEEPS its validation and error text; the Struct is only a named decode target. A non-passthrough `list_*` tool with a simple positional arg gets a typed Struct matching `_TOOL_SCHEMAS`/its schema, like the positional tools. Each body reads `args.<field>` instead of `args[0]`/`dict(args[0])`; add `args_type=`; keep each passthrough schema dict unchanged. `inspect_record`'s `{"ok": False}`-vs-raise result shape is NOT this card's concern (the Results-and-errors work is out of stage 8) — leave the result bytes identical.

## prerequisites

- 435 (the passthrough pattern across run/build/review; `tests/support/tool_bytes.py`, `run_decoded`, and the pre-seam-copy comparison idiom).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/tool_loop/substrate_tools.py` IN FULL — each `make_*` maker, each `_*_impl` body, the `x-args-passthrough` schemas (`:96,107,276,658`), `_require_key`, the `DaemonClient` dependency.
- `src/substrate/topologies/tool_loop/tools.py` (`decode_args`, the `_schema_for` passthrough guard) and `tests/support/tool_bytes.py`, `tests/support/tools_pre_seam_435.py`.
- The substrate_tools tests; `../substrate-ui/substrate_boundary.py` / `server.py` for `make_inspect_record`/`make_run_topology*` (factory signatures must stay).

## signal contract

### Emits
No new tag. Records byte-identical.

### Invariants
- Each of the seven tools carries `args_type=`; passthrough tools use ALL-`Any` Structs with the body owning validation and the schema dict unchanged; a simple `list_*` tool uses a typed Struct whose `args_schema` matches.
- Each body reads `args.<field>`; recorded `ToolCall.args` byte-identical; `inspect_record`'s result bytes unchanged.
- Every other tool untouched; `decode_args`/`_named_to_positional`/`_TOOL_SCHEMAS` unchanged; the factory signatures (`make_run_topology(daemon_client)` etc.) unchanged.

## artifact contract

### Files modified
- `src/substrate/topologies/tool_loop/substrate_tools.py`
- `tests/test_tool_args_substrate_tools_436.py` (new); a pre-seam copy for the comparison
- any `tests/` file with a stale raw-list caller (grep and name them)

### Content assertions
- Each body reads `args.<field>`; no `args[0]`/`dict(args[0])` for the tool args remains (nested `payload.get(` stay).
- `grep` shows each maker registers with `args_type=`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- `.venv/bin/python -m pytest tests/test_tool_args_substrate_tools_436.py <the substrate_tools tests> -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- `tests/test_tool_args_substrate_tools_436.py` proves each tool byte-identical old-vs-new (a verbatim pre-seam body, with the `DaemonClient` stubbed), including WRONG-SHAPE cases per passthrough tool (a missing required key, a wrong-typed `inputs`, a non-dict arg) so a strict-type regression is caught; the typed `list_*` Struct's `args_schema` matches its schema.

## done criteria

The substrate_tools makers read typed args; passthrough tools use loose `Any` Structs with the body owning validation; recorded bytes and schemas identical; `inspect_record`'s result unchanged; the factory signatures and substrate-ui unchanged; golden master byte-identical; the tool tests green; no stale raw-list caller. After this card every tool in the suite carries an `args_type`.

## notes

Behaviour-preserving: a byte difference on a wrong-shape input means a field was typed too strictly — loosen it to `Any` and keep the body's validation (sprint 434). Do not change `decode_args`/`_named_to_positional`/`_TOOL_SCHEMAS`/the schema dicts; do not change `inspect_record`'s result shape; do not change a factory signature. Grep every caller (tests/support and substrate-ui included).

## self-review checklist

- [ ] Seven makers migrated; passthrough tools all-`Any` with body validation kept; a simple `list_*` typed with matching `args_schema`.
- [ ] Each byte-identical old-vs-new incl. wrong-shape; recorded `ToolCall.args` and `inspect_record` result unchanged.
- [ ] `decode_args`/`_named_to_positional`/`_TOOL_SCHEMAS`/schema dicts/factory signatures untouched; no stale raw-list caller in either repo.
- [ ] Golden master byte-identical; tool tests + mypy + lint green.
```

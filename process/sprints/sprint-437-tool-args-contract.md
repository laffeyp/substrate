# Sprint 437 — remove _TOOL_SCHEMAS, the contract phase (stage 8, wave A, card A-contract)

```yaml
---
id: 437
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave A — the tool argument)
pass_kind: architecture
depends_on: [436]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The contract phase of the tool-argument Parallel Change. Every tool now carries an `args_type` (sprints 431-436), the bodies read Structs (the per-body positional unpacking is already gone), and for each of the 15 `_TOOL_SCHEMAS` tools `args_schema(args_type)` was proven byte-equal to its `_TOOL_SCHEMAS` entry. `_schema_for` (`tools.py:1153`) already returns `args_schema` for a migrated non-passthrough tool (branch 1), and a passthrough tool returns its own `Tool.schema`; the `_TOOL_SCHEMAS` fallback (`:1166-1167`) is now dead code. Remove it.

- Delete the `_TOOL_SCHEMAS` literal (`tools.py:881`, the 15-tool schema dict).
- Delete the `if name in _TOOL_SCHEMAS: return _TOOL_SCHEMAS[name]` branch in `_schema_for`; it then returns `args_schema(args_type)` for a migrated non-passthrough tool, else the tool's own `schema` field (the passthrough and the authored-outside case).
- Update every reference to `_TOOL_SCHEMAS`: the per-tool byte tests (sprints 431-436) assert `args_schema(args_type) == _TOOL_SCHEMAS[name]`, a migration-time equivalence that is moot once the literal is gone (`args_schema` IS the schema). Replace those assertions with ones that pin the schema the model is shown is well-formed and still carries the expected properties/`x-args-passthrough`, or remove them where the byte comparison already covers it. Do NOT delete a whole test — keep its behaviour coverage.

`_named_to_positional` and the `x-args-passthrough` schemas STAY (the record is still a positional list; retiring them changes the record, a later epic). Behaviour-preserving: the model-facing schema and the recorded `ToolCall.args` are byte-identical, because `_schema_for` already returns `args_schema` for the 15 and `args_schema == _TOOL_SCHEMAS` per tool.

## prerequisites

- 436 (every tool carries `args_type`; the per-tool `args_schema == _TOOL_SCHEMAS` proofs).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/tool_loop/tools.py` IN FULL — `_TOOL_SCHEMAS` (`:881`), `_schema_for` (`:1153`), `_named_to_positional` (`:1223`+), `args_schema`, `ollama_tools`.
- Every file that references `_TOOL_SCHEMAS`: grep `-rn '_TOOL_SCHEMAS' src tests ../substrate-ui` and read each hit.

## signal contract

### Emits
No new tag. The model-facing schema and the recorded `ToolCall.args` are byte-identical.

### Invariants
- `_TOOL_SCHEMAS` is gone; `_schema_for` returns `args_schema` for a migrated non-passthrough tool and `Tool.schema` for a passthrough tool; no code or test references `_TOOL_SCHEMAS`.
- `ollama_tools`/`mcp_channel.tool_list` show each tool the byte-identical schema; `_named_to_positional` produces the byte-identical recorded list.

## artifact contract

### Files modified
- `src/substrate/topologies/tool_loop/tools.py`
- the test files that referenced `_TOOL_SCHEMAS` (name them from the grep)

### Content assertions
- `grep -rn '_TOOL_SCHEMAS' src tests` returns nothing.
- `_schema_for` has no `_TOOL_SCHEMAS` branch; `args_schema` is the schema source for migrated non-passthrough tools.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- `.venv/bin/python -m pytest tests/test_tool_args_*.py tests/test_tool_loop_topology.py -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test asserts, for every tool, that `_schema_for(name, suite)` and the `ollama_tools` output are the SAME bytes as before this card (capture them from HEAD or compare to the committed per-tool byte tests), so the model-facing schema did not change.
- The golden master and the per-tool byte tests (431-436) stay green — the recorded `ToolCall.args` is unchanged.

## done criteria

`_TOOL_SCHEMAS` and its `_schema_for` branch are gone; the schema the model is shown and the recorded args are byte-identical; no reference to `_TOOL_SCHEMAS` remains; golden master byte-identical; the tool tests green. Wave A (the tool argument) is complete.

## notes

Behaviour-preserving removal: if `ollama_tools` or a byte test changes, `args_schema` did not equal `_TOOL_SCHEMAS` for some tool after all — STOP and report the tool and the diff. Keep `_named_to_positional` and the `x-args-passthrough` schemas. Do not delete a test's behaviour coverage, only its now-moot `_TOOL_SCHEMAS` equivalence assertion.

## self-review checklist

- [ ] `_TOOL_SCHEMAS` literal and the `_schema_for` fallback branch removed; `_schema_for` returns `args_schema`/`Tool.schema`.
- [ ] `grep '_TOOL_SCHEMAS' src tests` empty; the byte tests keep their behaviour coverage.
- [ ] `ollama_tools` and the recorded args byte-identical; golden master + the per-tool byte tests green.
- [ ] `_named_to_positional` + `x-args-passthrough` kept; mypy + lint green.
```

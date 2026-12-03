# Sprint 431 — Tool[Args]: the decode seam, read_file as first consumer (stage 8, wave A, card A0a)

```yaml
---
id: 431
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave A — the tool argument)
pass_kind: architecture
depends_on: []
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The Wave-0 carry for stage 8: `Tool` gains a typed args `Struct`, and the tool body reads named fields from it instead of unpacking a positional list. `read_file` is the first and only consumer in this card. Behaviour-preserving, and the key constraint the round-2 plan review established: THE RECORD DOES NOT CHANGE. The recorded `ToolCall.args` stays the positional `list[Any]` (`tool_loop/__init__.py:90`); `parse_tool_call` and `_named_to_positional` are UNTOUCHED. The Struct is the body's input, decoded from that same recorded list by field order. The golden master stays byte-identical, the front end and committed records are untouched, no vocabulary change.

Concretely:

1. `Tool` (`tools.py:167`) gains `args_type: type[msgspec.Struct] | None = None` (keep `schema` and `describe` as they are). A tool with `args_type=None` is unmigrated and its body still takes the list — so every other tool is unchanged by this card.
2. A decode seam turns the recorded positional args list into the body input: if `args_type is None`, pass the list through unchanged; else build the Struct by zipping `args_type`'s fields with the list in order, SKIPPING a `None` element so the field's own default applies (this is how `positive_int(None)`-as-default and the `_named_to_positional` gap-fill survive), and passing the passthrough `[dict]` form straight to `msgspec.convert(dict, args_type)`. The `[{ARG_ERROR_KEY: ...}]` sentinel list is NOT decoded — it stays the arg-error the producer already records (`__init__.py:353`), so that error path is byte-identical.
3. `read_file`'s consumer form: `class ReadFile(Struct, frozen=True)` with `path: str`, `offset: int = 1`, `limit: int = _MAX_READ_LINES` (the current defaults, so `msgspec.json.schema(ReadFile)` dereferenced matches today's `_TOOL_SCHEMAS["read_file"]`). `read_file = Tool(..., args_type=ReadFile, run=_read_file)`. `_read_file(root, args: ReadFile)` reads `args.path`/`args.offset`/`args.limit` and KEEPS `positive_int(args.offset, "offset", 1)` and `positive_int(args.limit, "limit", _MAX_READ_LINES)` and `_resolve(root, args.path)` — so the `< 1` error text and every result byte stay identical. Do not move the coercion into a `dec_hook` in this card (it changes the recorded `ToolResult.error` wording — a later, decided change).
4. For `read_file`, the schema the model is shown comes from `msgspec.json.schema(ReadFile)` dereferenced (no `$ref`/`$defs`/`title`), asserted equal to `_TOOL_SCHEMAS["read_file"]`. `_TOOL_SCHEMAS` itself is NOT removed in this card (that is A-contract, after every tool migrates); the schema helper prefers `args_type`'s schema when present and falls back to `_TOOL_SCHEMAS` for the rest.

## prerequisites

- Stage 7 complete (stage 8 follows the session stage). No card depends on this yet; it is the carry the rest of wave A reads.

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md` — the working agreement. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/ROADMAP-2026-12-02-stage8-tools-r2.md` and `REQUIREMENTS-...-r2.md` and `BREAKDOWN-...-r2.md` (round 2 — the superseded round 1 carried the wrong wire-format claim; ignore it).
- `src/substrate/topologies/tool_loop/tools.py` IN FULL — `Tool` (`:167`), `_read_file` (`:212`), `positive_int` (`:363`), `_as_bool` (`:201`), `_named_to_positional` (`:1059`), `parse_tool_call` (`:1103`), `_schema_for`/`ollama_tools` (`:974`+), `_TOOL_SCHEMAS` (`:881`), `full_suite` (`:773`).
- `src/substrate/topologies/tool_loop/__init__.py` — where `ToolCall.args` is built and recorded (`:87-93,244,261,289,326`) and where `run` is called with the args.
- `tests/test_tool_loop_topology.py` (the `_as_bool` / edit-file falsey-spelling pin at `:312`), and the read_file tests.

## signal contract

### Emits
No new tag. The recorded `ToolCall`/`ToolResult` bytes are unchanged.

### Invariants
- `Tool` has `args_type`; `read_file` carries `ReadFile` and `_read_file` reads it; every other tool is unchanged (its `args_type` is `None` and its body still takes the list).
- The recorded `ToolCall.args` for `read_file` is byte-identical to today's for the same model call, including the `None`-gap and the unknown-key/arg-error cases.
- `msgspec.json.schema(ReadFile)` dereferenced equals `_TOOL_SCHEMAS["read_file"]`.

## artifact contract

### Files modified
- `src/substrate/topologies/tool_loop/tools.py`
- `tests/test_tool_args_seam_431.py` (new)

### Content assertions
- `tools.py` defines `class ReadFile(Struct, frozen=True)` and `read_file = Tool(..., args_type=ReadFile, run=_read_file)`; `_read_file` takes `args: ReadFile`.
- `grep` shows `read_file`'s body no longer indexes `a[0]`/`a[1]`/`a[2]`.

### Command exit codes (worker runs these; the Supervisor re-runs the full gate)
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- `.venv/bin/python -m pytest tests/test_tool_loop_topology.py tests/test_tool_args_seam_431.py -q` 0 (the `_as_bool` pin stays green — it is untouched here).
- `.venv/bin/python -m mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- The new `tests/test_tool_args_seam_431.py` feeds `read_file` the same named-dict inputs — `{path}`, `{path, offset}`, `{path, offset, limit}`, `offset` absent, `offset: 0` (the `< 1` error), an unknown key — through (a) the old path `parse_tool_call` + the list-taking body and (b) the new path `parse_tool_call` + the Struct-decoding body, and asserts the recorded `ToolCall.args` list and the `ToolResult` payload bytes are equal, and the error text for `offset: 0` is identical.
- `msgspec.json.schema(ReadFile)` dereferenced equals `_TOOL_SCHEMAS["read_file"]` (assert in the test).

## done criteria

`Tool` carries `args_type`; `read_file` reads a typed `ReadFile` Struct decoded from the unchanged recorded positional list; its recorded bytes and model-facing schema are identical to today's; every other tool and the record format are untouched; golden master byte-identical; the tool and `_as_bool` tests green.

## notes

Behaviour-preserving: if the golden master moves or the byte-comparison test shows any `ToolCall.args`/`ToolResult` difference, the decode is not equivalent — STOP and report the exact input, the old bytes and the new. Do NOT change `parse_tool_call`, `_named_to_positional`, or the `ToolResult.error` wording in this card. Do NOT move `positive_int`/`_as_bool` into a `dec_hook` here. One file plus its test; nothing deleted; `_TOOL_SCHEMAS` stays until A-contract.

## self-review checklist

- [ ] `Tool.args_type` added; `read_file`/`ReadFile`/`_read_file(args)` migrated; every other tool untouched.
- [ ] Recorded `ToolCall.args` and `ToolResult` byte-identical for read_file across the input cases; the `None`-gap and arg-error paths preserved.
- [ ] `msgspec.json.schema(ReadFile)` == `_TOOL_SCHEMAS["read_file"]` dereferenced.
- [ ] Golden master byte-identical; tool + `_as_bool` tests green; mypy + lint clean.
- [ ] One source file + one test; `parse_tool_call`/`_named_to_positional`/`_TOOL_SCHEMAS`/error text unchanged.
```

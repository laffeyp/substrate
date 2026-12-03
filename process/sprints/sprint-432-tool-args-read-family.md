# Sprint 432 — migrate the read family to typed args, with a reusable byte harness (stage 8, wave A, cards A0b+A1)

```yaml
---
id: 432
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave A — the tool argument)
pass_kind: architecture
depends_on: [431]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

Carry the `Tool[Args]` seam (sprint 431) to the read family, and extract the byte-comparison proof A0a wrote inline into a reusable helper every later migrate card uses. Same hard constraint: THE RECORD DOES NOT CHANGE — the recorded `ToolCall.args` stays the positional list, `parse_tool_call`/`_named_to_positional`/`_TOOL_SCHEMAS` are untouched, the coercion helpers and error text stay in the bodies.

1. Extract a reusable byte-comparison helper into `tests/support/tool_bytes.py`: given a migrated `Tool`, a verbatim copy of its pre-seam list body, and a table of model named-dict inputs, it runs each input through `parse_tool_call` and compares the recorded `ToolCall.args` list and the `ToolResult` payload bytes (and the exception type and text) between the old body and `tool.run(decode_args(tool, args))`, and asserts `args_schema(tool.args_type)` equals the tool's `_TOOL_SCHEMAS` entry dereferenced. This is `test_tool_args_seam_431.py`'s `_outcome`/comparison, generalized; refactor that test to use it (its assertions unchanged).
2. Migrate `read_image`, `fetch_url_image`, `list_dir`, `glob`, `grep`: each gets a frozen args `Struct` whose fields, in order, match the tool's current positional args and whose defaults reproduce the body's `positive_int(..., default)`/absent-arg behaviour, with `Annotated[int, Meta(ge=1)]` (or the matching constraint) ONLY where `_TOOL_SCHEMAS` carries `minimum`, so `args_schema` matches. The body reads named fields and KEEPS its coercion helpers (`positive_int`, `_as_bool`, `_resolve`, the image size/format handling), so the recorded `ToolResult` bytes and every error text are identical. `full_suite` registers each with `args_type=`.

Every tool outside the read family keeps `args_type=None` and its list body. `_TOOL_SCHEMAS` stays (removed at A-contract). Do not move coercions into a `dec_hook`.

## prerequisites

- 431 (the `Tool[Args]` seam, `decode_args`, `args_schema`, `ReadFile` as the pattern).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/tool_loop/tools.py` IN FULL — `ReadFile`/`read_file`/`decode_args`/`args_schema` (the sprint-431 pattern), `_read_image` (`:251`), `_fetch_url_image` (`:314`), `_list_dir` (`:381`), `_glob` (`:429`), `_grep`, `positive_int` (`:363`), `_as_bool` (`:201`), `_resolve`, `_TOOL_SCHEMAS` (`:881`), `full_suite` (`:773`).
- `tests/test_tool_args_seam_431.py` (the byte-comparison pattern to generalize) and the read-family tests.

## signal contract

### Emits
No new tag. The recorded `ToolCall`/`ToolResult` bytes are unchanged.

### Invariants
- `read_image`, `fetch_url_image`, `list_dir`, `glob`, `grep` each carry an args Struct and read it; their recorded bytes are byte-identical to today's for the same model call; `args_schema(Struct)` equals each tool's `_TOOL_SCHEMAS` entry dereferenced.
- Every other tool is untouched (`args_type` None, list body).
- `tests/support/tool_bytes.py` holds the reusable comparison, and `test_tool_args_seam_431.py` uses it unchanged.

## artifact contract

### Files modified
- `src/substrate/topologies/tool_loop/tools.py`
- `tests/support/tool_bytes.py` (new), `tests/test_tool_args_read_family_432.py` (new)
- `tests/test_tool_args_seam_431.py` (refactored to the helper)

### Content assertions
- `tools.py` defines a Struct for each of the five tools and `_<tool>(root, args: <Struct>)` bodies with no `a[...]` indexing.
- `grep` shows `full_suite` registers each with `args_type=`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- `.venv/bin/python -m pytest tests/test_tool_args_read_family_432.py tests/test_tool_args_seam_431.py tests/test_tool_loop_topology.py -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- `tests/test_tool_args_read_family_432.py` uses `tests/support/tool_bytes.py` to prove each of the five tools byte-identical old-vs-new across a per-tool input table — including absent optionals, the `< 1`/`0` coercion cases, an unknown key (the recorded arg-error), and any passthrough. The recorded `ToolCall.args` list and the `ToolResult` payload bytes match the pre-seam body, and `args_schema` matches `_TOOL_SCHEMAS`.

## done criteria

The read family reads typed Structs decoded from the unchanged recorded list; their recorded bytes and schemas are identical to today's; the reusable byte harness exists and both the read-family and the read_file tests use it; every other tool and the record format are untouched; golden master byte-identical; the tool tests green.

## notes

Behaviour-preserving: if the golden master moves or any byte-comparison shows a difference, the Struct's field order, a default, or a kept coercion is wrong — STOP and report the tool, the input, the old bytes and the new. Do not change `parse_tool_call`/`_named_to_positional`/`_TOOL_SCHEMAS`/error text; do not move coercions into a `dec_hook`; do not migrate tools outside the read family. One source file plus the two test files and the refactor of 431's test.

## self-review checklist

- [ ] Five read-family tools migrated to typed Structs; bodies keep their coercion helpers; no `a[...]` indexing left.
- [ ] Each tool byte-identical old-vs-new (recorded args + ToolResult + error text); `args_schema` == `_TOOL_SCHEMAS` per tool.
- [ ] The reusable `tests/support/tool_bytes.py` helper exists and 431's test uses it.
- [ ] Every other tool untouched (`args_type` None); `_TOOL_SCHEMAS`/`parse_tool_call`/`_named_to_positional`/error text unchanged.
- [ ] Golden master byte-identical; tool tests + mypy + lint green.
```

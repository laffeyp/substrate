# Sprint 433 — the rest of the core suite reads typed args (stage 8, wave A, cards A2+A3+A4)

```yaml
---
id: 433
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave A — the tool argument)
pass_kind: architecture
depends_on: [432]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

Carry the `Tool[Args]` migration (sprints 431, 432) to the rest of the core suite, in one chain of the same pattern: `edit_file`, `write_file`, `bash`, `bash_output`, `bash_stop`, `bash_tasks`, `web_fetch`, and the CI demo `add`/`mul`. Behaviour-preserving, same hard constraint: THE RECORD DOES NOT CHANGE — the recorded `ToolCall.args` stays the positional list, `parse_tool_call`/`_named_to_positional`/`_TOOL_SCHEMAS` are untouched, the coercion helpers and error text stay in the bodies.

For each tool: a frozen args `Struct` whose fields, in order, match the tool's current positional args, with defaults reproducing the body's absent-arg behaviour, and `Annotated` constraints ONLY where `_TOOL_SCHEMAS` carries them so `args_schema` matches. The body reads named fields and KEEPS its coercion helpers. Specifically:

- `edit_file`: `EditFile(path, old, new, replace_all: bool = False)`; the body KEEPS `_as_bool(args.replace_all)` so the falsey-spelling test (`test_tool_loop_topology.py:312`) stays green. Decode builds the Struct without validation, so a stringified `"false"` reaches the body and `_as_bool` coerces it, as today.
- `write_file`: `WriteFile(path, content)` (match the current positional order and the `prev_write` anti-spin, which reads `args[0]` at `__init__.py:386` — that call site reads the RECORDED list, not the Struct, so it is unchanged).
- bash family: `Bash(command)`, `BashOutput(task_id)`, `BashStop(task_id)`, `BashTasks()` (or the current fields). The `TaskTable`/background state is NOT touched (that is wave C); only the arg shape changes.
- `web_fetch`: `WebFetch(url)`.
- `add`/`mul`: `Add(a, b)`/`Mul(a, b)` (ints); these are built as module-level `Tool(...)` at `tools.py:768`, not in `full_suite` — migrate the construction there.

CALLERS (the sprint-432 lesson: `mypy --strict src/substrate` does NOT check `tests/`, so a stale test-support caller is invisible until it runs). Update every caller of a migrated body and grep to prove none remains: `tests/support/_sandbox.py` wraps `edit_file`, `write_file`, and bash (`_sandboxed_edit_file`, `_sandboxed_write_file`, `_sandbox_exec_bash_impl`) — migrate them to take the Struct and add `args_type=` to their registrations, as 432 did for list_dir/glob/grep; and any `tests/` file calling a migrated body or `.run([...])` directly.

Every tool NOT in this card keeps `args_type=None`. `_TOOL_SCHEMAS` stays (removed at A-contract). No `dec_hook`.

## prerequisites

- 432 (the read family + `tests/support/tool_bytes.py`, the reusable byte harness, and `decode_args`).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/tool_loop/tools.py` IN FULL — the sprint-431/432 pattern (`ReadFile`/`decode_args`/`args_schema`), `_edit_file`, `_write_file`, `_bash`/`_bash_output`/`_bash_stop`/`_bash_tasks`, `_web_fetch`, `_add`/`_mul`, `_as_bool`, `positive_int`, `_TOOL_SCHEMAS`, `full_suite`, the module-level `add`/`mul` `Tool(` at `:768`.
- `src/substrate/topologies/tool_loop/__init__.py` — the `prev_write` read at `:386` and the decode call site.
- `tests/support/_sandbox.py` (the `_sandboxed_edit_file`/`_sandboxed_write_file`/`_sandbox_exec_bash_impl` wrappers) and `tests/support/tool_bytes.py` (the harness).
- `tests/test_tool_loop_topology.py` (the `_as_bool` pin) and the edit/write/bash tests.

## signal contract

### Emits
No new tag. Records byte-identical.

### Invariants
- Each of the nine tools carries an args Struct and reads it; recorded bytes byte-identical; `args_schema(Struct)` equals each tool's `_TOOL_SCHEMAS` entry; the `_as_bool` falsey-spelling test green.
- Every other tool untouched; the sandbox wrappers for edit/write/bash migrated; no `tests/` caller passes a list to a migrated body.

## artifact contract

### Files modified
- `src/substrate/topologies/tool_loop/tools.py`
- `tests/support/_sandbox.py`
- `tests/test_tool_args_rest_of_suite_433.py` (new)
- any `tests/` file with a stale direct body call (name them)

### Content assertions
- `tools.py` defines a Struct per tool and `_<tool>(..., args: <Struct>)` bodies with no `a[...]` indexing; `full_suite` and the module-level `add`/`mul` register with `args_type=`.
- `grep -rnE '_(edit_file|write_file|bash|web_fetch|add|mul)\(.*,\s*\['` over `src` and `tests` (minus the verbatim old-body copies in the byte test) returns nothing.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- `.venv/bin/python -m pytest tests/test_tool_args_rest_of_suite_433.py tests/test_tool_loop_topology.py tests/test_walking_tools_bounded_107.py -q` 0.
- `mypy` clean; `mypy tests/support/_sandbox.py` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- `tests/test_tool_args_rest_of_suite_433.py` uses `tests/support/tool_bytes.py` to prove each of the nine tools byte-identical old-vs-new across a per-tool input table — including `edit_file`'s falsey `replace_all` spellings, absent optionals, and the error paths. `args_schema` == `_TOOL_SCHEMAS` per tool.

## done criteria

The rest of the core suite reads typed Structs; recorded bytes and schemas identical; the sandbox wrappers and every test caller migrated; `edit_file`'s `_as_bool` guard intact; golden master byte-identical; the tool tests green; no stale list caller of a migrated body anywhere.

## notes

Behaviour-preserving: if the golden master moves or any byte comparison differs, a Struct's field order, default, or kept coercion is wrong — STOP and report the tool, the input, the old bytes and the new. Do not change `parse_tool_call`/`_named_to_positional`/`_TOOL_SCHEMAS`/error text; do not move coercions into a `dec_hook`; do not touch the `TaskTable`/background state. Grep every caller (tests/support included) before closing.

## self-review checklist

- [ ] Nine tools migrated; bodies keep coercions; `edit_file` keeps `_as_bool`; no `a[...]` left; `add`/`mul` module-level construction uses `args_type=`.
- [ ] Each tool byte-identical old-vs-new; `args_schema` == `_TOOL_SCHEMAS` per tool.
- [ ] Sandbox wrappers for edit/write/bash migrated (`args_type=`); grep shows no stale list caller of a migrated body in `src` or `tests`.
- [ ] Golden master byte-identical; tool + `_as_bool` tests green; `mypy src` and `mypy tests/support/_sandbox.py` clean; lint green.
```

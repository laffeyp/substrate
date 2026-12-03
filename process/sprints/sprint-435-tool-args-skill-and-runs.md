# Sprint 435 — the skill and run/build/review tools read typed args (stage 8, wave A, cards A5b+A5c)

```yaml
---
id: 435
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave A — the tool argument)
pass_kind: architecture
depends_on: [434]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

Carry the `Tool[Args]` migration to the skill tool and the run/build/review tools. Behaviour-preserving; the record does not change.

THE PASSTHROUGH RULE (sprint 434's lesson, recorded on the BLACKBOARD): a tool whose schema carries `x-args-passthrough` and whose body does its own typed validation with custom error text gets an args `Struct` with LOOSE `Any` fields, and the body KEEPS its coercion and error text. Strict Struct types move validation into `msgspec.convert` and change recorded behaviour on wrong-shape inputs (a stringified number, a malformed list). The byte test MUST include wrong-shape cases.

- **skill** (`session/skills.py`, `make_skill_tool`): NON-passthrough, the body reads one string `args[0]`. `SkillArgs(name: str)` (match `_TOOL_SCHEMAS["skill"]`); the body reads `args.name` and keeps `str(...)`; this one uses `args_schema` like the positional tools. Register with `args_type=SkillArgs`.
- **run** (`runs/hold.py`, `make_run_tool`), **build** (`runs/build.py`), **review** (`runs/review.py`): PASSTHROUGH (their schemas carry `x-args-passthrough`), and each reads `dict(args[0]) if isinstance(args[0], Mapping) else {<primary>: str(args[0])}` (the dict-or-bare-string fallback). Give each a `Struct` with LOOSE `Any` fields matching its schema properties; the body reads `args.<field>` and KEEPS every coercion and error text it has today; the bare-string fallback is preserved by `decode_args` field-order-zipping `[s]` into the Struct's first field. Keep each schema dict with `x-args-passthrough` unchanged; add `args_type=`. Do NOT use `args_schema` for these three.
- Any ContextVar reads in these bodies (`run`/build/review reach `_CURRENT_RUNTIME`/`_BASH_PROGRESS_CTX` through `_caller_call_seq`) STAY — wave B.

## prerequisites

- 434 (the passthrough pattern: loose `Any` Struct + body validation; `decode_args`'s passthrough branch; the `_schema_for` passthrough guard; `tests/support/tool_bytes.py` and `run_decoded`).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/session/skills.py` (`make_skill_tool`, the body, the schema).
- `src/substrate/topologies/runs/hold.py` (`make_run_tool`, its `x-args-passthrough` schema, `_caller_call_seq`), `runs/build.py`, `runs/review.py` (the dict-or-string bodies, their schemas).
- `src/substrate/topologies/tool_loop/tools.py` (`decode_args`, the `_schema_for` passthrough guard, `_TOOL_SCHEMAS` — check whether skill/run/build/review are in it or carry their own `Tool.schema`), and `tests/support/tool_bytes.py`, `tests/support/delegate_pre_seam_434.py` (the pre-seam comparison pattern).
- The tests for these tools (`test_delegate_*` touches run; the run/build/review and skill tests).

## signal contract

### Emits
No new tag. Records byte-identical.

### Invariants
- skill carries `args_type=SkillArgs` and `args_schema(SkillArgs)` equals its schema; run/build/review carry `args_type=` with LOOSE `Any` Structs and their `x-args-passthrough` schema dicts unchanged.
- Each body reads `args.<field>` and keeps its coercion/error text; the dict-or-bare-string fallback is preserved; recorded `ToolCall.args` byte-identical.
- Every other tool untouched; `decode_args`/`_named_to_positional`/`_TOOL_SCHEMAS`/the ContextVar reads unchanged.

## artifact contract

### Files modified
- `src/substrate/topologies/session/skills.py`, `runs/hold.py`, `runs/build.py`, `runs/review.py`
- `tests/test_tool_args_skill_and_runs_435.py` (new); a pre-seam copy per passthrough tool if the body can run deterministically, else arg-equivalence
- any `tests/` file with a stale raw-list caller (grep and name them)

### Content assertions
- Each tool's body reads `args.<field>`; no `args[0]`/`dict(args[0])` for the tool args remains (nested `.get(` stay).
- `grep` shows each registered with `args_type=`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- `.venv/bin/python -m pytest tests/test_tool_args_skill_and_runs_435.py <the skill/run/build/review tests> -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- `tests/test_tool_args_skill_and_runs_435.py` proves each tool byte-identical old-vs-new (via a verbatim pre-seam body or arg-equivalence), including WRONG-SHAPE cases for each passthrough tool (a stringified number where the body coerces, a bare string, a malformed field) so a strict-type regression like sprint 434's is caught; `args_schema(SkillArgs)` == the skill schema.

## done criteria

skill and the run/build/review tools read typed args; passthrough tools use loose `Any` Structs with the body owning validation; recorded bytes and schemas identical; the dict-or-bare-string fallback preserved; golden master byte-identical; the tool tests green; no stale raw-list caller.

## notes

Behaviour-preserving: if a byte comparison differs on a wrong-shape input, a field was typed too strictly — loosen it to `Any` and keep the body's validation (sprint 434). Do not change `decode_args`/`_named_to_positional`/`_TOOL_SCHEMAS`/the schema dicts/the ContextVar reads. Grep every caller (tests/support included). The `make_run_tool`/`make_skill_tool` factory signatures are unchanged, so no paired substrate-ui card unless a test calls a body with a raw list.

## self-review checklist

- [ ] skill → `SkillArgs` (typed, schema matches); run/build/review → loose `Any` Structs (passthrough), bodies keep validation + the dict-or-string fallback.
- [ ] Each byte-identical old-vs-new incl. wrong-shape cases; recorded `ToolCall.args` unchanged.
- [ ] Every other tool and `decode_args`/`_named_to_positional`/`_TOOL_SCHEMAS`/ContextVar reads untouched; no stale raw-list caller.
- [ ] Golden master byte-identical; tool tests + mypy + lint green.
```

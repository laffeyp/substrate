# Sprint 454 — the tool loop's tests move to `tests/topologies/tool_loop/`

---
id: 454
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move the eight files of `tests/agents/tool_loop/` to `tests/topologies/tool_loop/`. The checkable property: pytest collects 40 tests from the folder before and after, and they pass.

## prerequisites

- cards 001–435

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Tests (rule 10)"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no test is removed, skipped or weakened
- no line of any file changes

## artifact contract

### Files created

- none

### Files modified

- eight files move to `tests/topologies/tool_loop/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/agents/tool_loop | grep -c "::")" = 40'
```

**2.** Move:

```sh
mkdir -p tests/topologies/tool_loop
git mv tests/agents/tool_loop/test_model_step_wrap_up.py tests/agents/tool_loop/test_parse_tool_call.py tests/agents/tool_loop/test_tool_context.py tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py tests/agents/tool_loop/test_tool_output_caps.py tests/agents/tool_loop/test_tool_progress.py tests/agents/tool_loop/test_tool_runner_write_guard.py tests/topologies/tool_loop/
```

### Content assertions

Each returns 0.

- `sh -c 'test "$(git ls-files tests/topologies/tool_loop | wc -l | tr -d " ")" = 8'`
- `sh -c 'test -z "$(git ls-files tests/agents/tool_loop)"'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/topologies/tool_loop | grep -c "::")" = 40'`
- `RUN ruff check tests/topologies/tool_loop`
- `RUN ruff format --check tests/topologies/tool_loop`
- `RUN ruff check --config ruff-form.toml tests/topologies/tool_loop`
- `RUN pytest tests/topologies/tool_loop`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The eight files sit in `tests/topologies/tool_loop/`, 40 tests are collected, and all pass.

## notes

`test_tool_loop_declared.py` finds `tests/golden/` by three `.parent` steps, and the new folder has the same depth, so that line stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.

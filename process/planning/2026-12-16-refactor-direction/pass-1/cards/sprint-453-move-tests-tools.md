# Sprint 453 — the tools' tests move to `tests/tools/`

---
id: 453
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move the 14 files of `tests/agents/tools/` to `tests/tools/`, and change the four paths the move breaks. The checkable property: pytest collects 275 tests from the folder before and after, and they pass.

## prerequisites

- cards 001–435

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Tests (rule 10)"
- `tests/agents/tools/test_bash_arguments.py`, `tests/agents/tools/test_edit_and_write_arguments.py`, `tests/agents/tools/test_fetch_and_calculator_arguments.py`, `tests/agents/tools/test_read_tool_arguments.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no test is removed, skipped or weakened
- no line changes except the four below

## artifact contract

### Files created

- none

### Files modified

- 14 files move to `tests/tools/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/agents/tools | grep -c "::")" = 275'
```

**2.** Move:

```sh
mkdir -p tests/tools
git mv tests/agents/tools/test_argument_decode.py tests/agents/tools/test_background_commands.py tests/agents/tools/test_background_task_table.py tests/agents/tools/test_bash_arguments.py tests/agents/tools/test_bash_cut_marker.py tests/agents/tools/test_bash_deadline.py tests/agents/tools/test_bash_environment.py tests/agents/tools/test_edit_and_write_arguments.py tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_file_tools.py tests/agents/tools/test_inspect_record.py tests/agents/tools/test_read_tool_arguments.py tests/agents/tools/test_tool_schemas.py tests/agents/tools/test_walking_tools_bounded.py tests/tools/
```

**3.** The folder sits one level higher, so `parents[2]` becomes `parents[1]`. In `tests/tools/test_bash_arguments.py`, `tests/tools/test_edit_and_write_arguments.py` and `tests/tools/test_fetch_and_calculator_arguments.py`, one line each (lines 73, 52 and 60 before cards 315 and 317), old:

```python
TABLE_FOLDER = Path(__file__).resolve().parents[2] / "fixtures" / "tool_args"
```

New:

```python
TABLE_FOLDER = Path(__file__).resolve().parents[1] / "fixtures" / "tool_args"
```

**4.** In `tests/tools/test_read_tool_arguments.py` (line 111 before card 313), old:

```python
    (Path(__file__).resolve().parents[2] / "fixtures" / "tool_args" / "read_family.json").read_text(
```

New:

```python
    (Path(__file__).resolve().parents[1] / "fixtures" / "tool_args" / "read_family.json").read_text(
```

### Content assertions

Each returns 0.

- `sh -c 'test "$(git ls-files tests/tools | wc -l | tr -d " ")" = 14'`
- `sh -c 'test -z "$(git ls-files tests/agents/tools)"'`
- `sh -c '! grep -rnF "parents[2]" --include="*.py" tests/tools'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/tools | grep -c "::")" = 275'`
- `RUN ruff check tests/tools`
- `RUN ruff format --check tests/tools`
- `RUN ruff check --config ruff-form.toml tests/tools`
- `RUN pytest tests/tools`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The 14 files sit in `tests/tools/`, 275 tests are collected, and all pass.

## notes

`test_tool_schemas.py` reads its pinned schemas through `tests/support/tool_schemas.py`, which does not move. The four tables are read when the modules are imported, so a wrong depth stops collection.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.

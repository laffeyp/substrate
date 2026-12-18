# Sprint 449 — the command-line tests move to `tests/cli/`

---
id: 449
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move the five files of `tests/command_line/` to `tests/cli/`, the name of the package they test. The checkable property: pytest collects 41 tests from the folder before and after, and they pass.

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

- five files move to `tests/cli/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/command_line | grep -c "::")" = 41'
```

**2.** Move:

```sh
mkdir -p tests/cli
git mv tests/command_line/test_command_line.py tests/command_line/test_damaged_record.py tests/command_line/test_failure_surfacing.py tests/command_line/test_main_module.py tests/command_line/test_python_home.py tests/cli/
```

### Content assertions

Each returns 0.

- `sh -c 'test "$(git ls-files tests/cli | wc -l | tr -d " ")" = 5'`
- `sh -c 'test -z "$(git ls-files tests/command_line)"'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/cli | grep -c "::")" = 41'`
- `RUN ruff check tests/cli`
- `RUN ruff format --check tests/cli`
- `RUN ruff check --config ruff-form.toml tests/cli`
- `RUN pytest tests/cli`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The five files sit in `tests/cli/`, 41 tests are collected, and all pass.

## notes

`test_failure_surfacing.py` finds `tests/fixtures/characterization/` from `parents[1]`, and the new folder has the same depth, so that line stays. `test_command_line.py` loads its own topologies through `{__file__}:_topo`, which follows the file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.

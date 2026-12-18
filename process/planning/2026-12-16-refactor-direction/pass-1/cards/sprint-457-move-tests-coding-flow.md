# Sprint 457 — the coding-flow tests move to `tests/topologies/coding_flow/`

---
id: 457
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move the five `test_coding_*.py` files of `tests/agents/patterns/` to `tests/topologies/coding_flow/`. The checkable property: pytest collects 22 tests from the five files before and after, they pass, and `tests/agents/` holds no tracked file.

## prerequisites

- 450, 451, 452, 453, 454, 455, 456 (they move every other file of `tests/agents/`)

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

- five files move to `tests/topologies/coding_flow/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/agents | grep -c "::")" = 22'
```

**2.** Move:

```sh
mkdir -p tests/topologies/coding_flow
git mv tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_declared.py tests/agents/patterns/test_coding_flow_drafter_failure.py tests/agents/patterns/test_coding_gate_kills_its_group.py tests/agents/patterns/test_coding_gate_python_home.py tests/topologies/coding_flow/
```

### Content assertions

Each returns 0.

- `sh -c 'test "$(git ls-files tests/topologies/coding_flow | wc -l | tr -d " ")" = 5'`
- `sh -c 'test -z "$(git ls-files tests/agents)"'`
- `sh -c '! git grep -nE "tests[./](kernel|library|agents|command_line)" -- "*.py" "*.sh" "*.toml" "*.yml" ":!src/substrate/_support"'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/topologies/coding_flow | grep -c "::")" = 22'`
- `RUN ruff check tests/topologies/coding_flow`
- `RUN ruff format --check tests/topologies/coding_flow`
- `RUN ruff check --config ruff-form.toml tests/topologies/coding_flow`
- `RUN pytest tests/topologies/coding_flow -m "not realmodel"`
- `RUN python -c "import scripts.gen_fixture_records"`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The five files sit in `tests/topologies/coding_flow/`, 22 tests are collected, those that need no live model pass, and no tracked code names an old test folder.

## notes

One test of `test_coding_flow.py` is marked `realmodel`; it takes about seven minutes against local models and runs in the full suite at the close. The last command loads the one script that imports from `tests/`: `gen_fixture_records.py` takes three names from `tests.record.support`, which keeps its path. Importing it writes nothing; it writes only under `__main__`. The search leaves out `src/substrate/_support/`, whose `kinds.py` names `tests/kernel/` in its docstring until card 460 removes the folder.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.

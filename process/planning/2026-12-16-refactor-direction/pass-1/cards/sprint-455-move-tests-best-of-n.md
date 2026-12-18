# Sprint 455 — the best-of-N tests move to `tests/topologies/best_of_n/`

---
id: 455
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move the three `test_best_of_n*.py` files of `tests/agents/patterns/` to `tests/topologies/best_of_n/`. The checkable property: pytest collects 6 tests from the three files before and after, and they pass.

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

- three files move to `tests/topologies/best_of_n/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py tests/agents/patterns/test_best_of_n_join.py | grep -c "::")" = 6'
```

**2.** Move:

```sh
mkdir -p tests/topologies/best_of_n
git mv tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py tests/agents/patterns/test_best_of_n_join.py tests/topologies/best_of_n/
```

### Content assertions

- `sh -c 'test "$(git ls-files tests/topologies/best_of_n | wc -l | tr -d " ")" = 3'` returns 0

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/topologies/best_of_n | grep -c "::")" = 6'`
- `RUN ruff check tests/topologies/best_of_n`
- `RUN ruff format --check tests/topologies/best_of_n`
- `RUN ruff check --config ruff-form.toml tests/topologies/best_of_n`
- `RUN pytest tests/topologies/best_of_n`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The three files sit in `tests/topologies/best_of_n/`, 6 tests are collected, and all pass.

## notes

No file imports any of the three, and none finds a path by its own depth.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.

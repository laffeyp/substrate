# Sprint 442 — the Producer's tests move to `tests/producer/`

---
id: 442
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `test_on_failure.py` and `test_producer_runs_from_declaration.py` from `tests/kernel/`, and `test_composition.py` from `tests/library/`, to `tests/producer/`. The checkable property: pytest collects 24 tests from the three files before and after, and they pass.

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

- three files move to `tests/producer/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/kernel/test_on_failure.py tests/kernel/test_producer_runs_from_declaration.py tests/library/test_composition.py | grep -c "::")" = 24'
```

**2.** Move:

```sh
mkdir -p tests/producer
git mv tests/kernel/test_on_failure.py tests/kernel/test_producer_runs_from_declaration.py tests/library/test_composition.py tests/producer/
```

### Content assertions

- `sh -c 'test "$(git ls-files tests/producer | wc -l | tr -d " ")" = 3'` returns 0

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/producer | grep -c "::")" = 24'`
- `RUN ruff check tests/producer`
- `RUN ruff format --check tests/producer`
- `RUN ruff check --config ruff-form.toml tests/producer`
- `RUN pytest tests/producer`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The three files sit in `tests/producer/`, 24 tests are collected, and all pass.

## notes

No file imports any of the three, and none of them finds a path by its own depth.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.

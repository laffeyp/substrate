# Sprint 447 — the projections' tests move to `tests/record/projections/`

---
id: 447
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `tests/record/test_graph.py` and `tests/record/test_narrate.py` to `tests/record/projections/`. The checkable property: pytest collects 40 tests from the two files before and after, and they pass.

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
- no line of either file changes

## artifact contract

### Files created

- none

### Files modified

- two files move to `tests/record/projections/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/record/test_graph.py tests/record/test_narrate.py | grep -c "::")" = 40'
```

**2.** Move:

```sh
mkdir -p tests/record/projections
git mv tests/record/test_graph.py tests/record/test_narrate.py tests/record/projections/
```

### Content assertions

- `sh -c 'test "$(git ls-files tests/record/projections | wc -l | tr -d " ")" = 2'` returns 0

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/record/projections | grep -c "::")" = 40'`
- `RUN ruff check tests/record/projections`
- `RUN ruff format --check tests/record/projections`
- `RUN ruff check --config ruff-form.toml tests/record/projections`
- `RUN pytest tests/record/projections`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The two files sit in `tests/record/projections/`, 40 tests are collected, and all pass.

## notes

Both import `committed_record` from `tests.record.record_topologies`, which stays where it is and finds `tests/fixtures/records/` from its own place. Neither file reads a path by its own depth, so the deeper folder breaks nothing.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

# Sprint 444 — the Route's tests move to `tests/route/`

---
id: 444
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `tests/kernel/test_routes.py` to `tests/route/test_routes.py`. The checkable property: pytest collects 2 tests from the file before and after, and they pass.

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
- no line of the file changes

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_routes.py` moves to `tests/route/test_routes.py`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/kernel/test_routes.py | grep -c "::")" = 2'
```

**2.** Move:

```sh
mkdir -p tests/route
git mv tests/kernel/test_routes.py tests/route/
```

### Content assertions

- `test -f tests/route/test_routes.py` returns 0
- `test ! -e tests/kernel/test_routes.py` returns 0

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/route | grep -c "::")" = 2'`
- `RUN ruff check tests/route`
- `RUN ruff format --check tests/route`
- `RUN ruff check --config ruff-form.toml tests/route`
- `RUN pytest tests/route`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file sits in `tests/route/`, 2 tests are collected, and both pass.

## notes

No file imports it, and it finds no path by its own depth. The form keeps its name.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

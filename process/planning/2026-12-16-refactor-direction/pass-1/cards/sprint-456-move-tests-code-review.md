# Sprint 456 — the code-review tests move to `tests/topologies/code_review/`

---
id: 456
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move the four `test_code_review*.py` files of `tests/agents/patterns/` to `tests/topologies/code_review/`. The checkable property: pytest collects 9 tests from the four files before and after, and they pass.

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

- four files move to `tests/topologies/code_review/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_code_review_join.py | grep -c "::")" = 9'
```

**2.** Move:

```sh
mkdir -p tests/topologies/code_review
git mv tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_code_review_join.py tests/topologies/code_review/
```

### Content assertions

- `sh -c 'test "$(git ls-files tests/topologies/code_review | wc -l | tr -d " ")" = 4'` returns 0

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/topologies/code_review | grep -c "::")" = 9'`
- `RUN ruff check tests/topologies/code_review`
- `RUN ruff format --check tests/topologies/code_review`
- `RUN ruff check --config ruff-form.toml tests/topologies/code_review`
- `RUN pytest tests/topologies/code_review`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The four files sit in `tests/topologies/code_review/`, 9 tests are collected, and all pass.

## notes

`test_code_review_declared.py` finds `tests/golden/` by three `.parent` steps, and the new folder has the same depth, so that line stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.

# Sprint 443 — the Event's tests move to `tests/event/`

---
id: 443
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `test_event_types.py` and `test_vocabulary_parity.py` from `tests/kernel/` to `tests/event/`. The checkable property: pytest collects 8 tests from the two files before and after, and they pass.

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

- two files move to `tests/event/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/kernel/test_event_types.py tests/kernel/test_vocabulary_parity.py | grep -c "::")" = 8'
```

**2.** Move:

```sh
mkdir -p tests/event
git mv tests/kernel/test_event_types.py tests/kernel/test_vocabulary_parity.py tests/event/
```

### Content assertions

- `sh -c 'test "$(git ls-files tests/event | wc -l | tr -d " ")" = 2'` returns 0

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/event | grep -c "::")" = 8'`
- `RUN ruff check tests/event`
- `RUN ruff format --check tests/event`
- `RUN ruff check --config ruff-form.toml tests/event`
- `RUN pytest tests/event`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The two files sit in `tests/event/`, 8 tests are collected, and all pass.

## notes

`test_vocabulary_parity.py` finds `process/signals/current.json` from `parents[2]`. The new folder has the same depth, so that line stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

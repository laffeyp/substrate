# Sprint 445 — the Topology's tests move to `tests/topology/`

---
id: 445
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `test_declaration_state_shared.py`, `test_to_registration.py`, `test_typed_topology.py` and `typed_topology_negatives.py` from `tests/kernel/`, and `test_joins.py` from `tests/library/`, to `tests/topology/`, beside `test_builder_equivalence.py`. The checkable property: pytest collects 24 tests from the moved files before and after, and they pass.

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
- `test_typed_topology.py` and `typed_topology_negatives.py` move together: the test finds the other file beside itself

## artifact contract

### Files created

- none

### Files modified

- five files move to `tests/topology/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/kernel/test_declaration_state_shared.py tests/kernel/test_to_registration.py tests/kernel/test_typed_topology.py tests/library/test_joins.py | grep -c "::")" = 24'
```

**2.** Move:

```sh
git mv tests/kernel/test_declaration_state_shared.py tests/kernel/test_to_registration.py tests/kernel/test_typed_topology.py tests/kernel/typed_topology_negatives.py tests/library/test_joins.py tests/topology/
```

### Content assertions

- `sh -c 'test "$(git ls-files tests/topology | wc -l | tr -d " ")" = 6'` returns 0

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/topology/test_declaration_state_shared.py tests/topology/test_to_registration.py tests/topology/test_typed_topology.py tests/topology/test_joins.py | grep -c "::")" = 24'`
- `RUN ruff check tests/topology`
- `RUN ruff format --check tests/topology`
- `RUN ruff check --config ruff-form.toml tests/topology`
- `RUN pytest tests/topology`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The five files sit in `tests/topology/`, the moved files give 24 tests, and the folder passes.

## notes

`test_typed_topology.py` finds `src/` from `parents[2]`, and the new folder has the same depth, so that line stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.

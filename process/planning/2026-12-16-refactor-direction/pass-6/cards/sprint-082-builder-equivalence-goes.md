---
id: 082
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 082 — builder equivalence goes

## scope

`tests/topology/test_builder_equivalence.py` is deleted; it exists only to test `TopologyBuilder`, which pass 6 removes.

## prerequisites

- Pass 6 src cards that delete `src/substrate/topology/builder.py` and remove `TopologyBuilder` from `substrate.topology` (deck `DECK-src.md`).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 6
- `tests/topology/test_builder_equivalence.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No other test file imports `test_builder_equivalence`.

## artifact contract

### Files created

- none

### Files modified

- none

### Files removed

- `tests/topology/test_builder_equivalence.py`

### Content assertions

- `sh -c 'test ! -f tests/topology/test_builder_equivalence.py'`
- `sh -c '! git grep -n test_builder_equivalence tests/'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology -q` returns 0

## observation contract

None.

## rules

- C12: file removed because it names only the deleted `TopologyBuilder` path.

## done criteria

The repository has no test module for `TopologyBuilder`.

## notes

Direction 21; plan pass 6 removes `TopologyBuilder`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Artifact contract is gradable.
- [x] One concept; one file removed.
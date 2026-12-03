# Sprint 477 — test sweep T10: test_cli.py + test_cli_failure_surfacing.py → declarations (stage 11, wave B)

```yaml
---
id: 477
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468]
plan: stage-11 test-sweep breakdown, tranche T10
---
```

## scope

Convert the inline builder topologies in `tests/test_cli.py` (13 builder calls) and `tests/test_cli_failure_surfacing.py` (2) to `Topology` values. Mapping proven in 468 (`8dfab020`). Neither file may name `TopologyBuilder`/`b.*`. Behaviour-preserving (tests pass with unchanged assertions), not byte-identity — UNLESS a test compares to a committed fixture/record (the CLI writes records; WATCH for it).

Mapping (468's): `b.producer_kind(...)` → `Producer(body, (E,))` (kind from body name; pin `name=` via `StrEnum` only where asserted); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…)` over the typed `Ctx`; `b.view` → `View(...)`; `b.termination` → `Topology(termination=…)`; a lifecycle-kind subscriber needs `Topology(external=(ThatKind,))`. Assemble `Topology(...)`. If the CLI test loads a topology via `--topology-module path:attr`, the attr becomes the `Topology` value (not a builder function); keep the invocation shape.

## prerequisites
- 468 (core mapping).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Initial`/`Trigger`/`View`/`Ctx`); `tests/test_cli.py`, `tests/test_cli_failure_surfacing.py` IN FULL; `tests/test_runtime.py` as the model; `tests/test_resume.py` (the qualname-pin pattern, `f60392da`) if a fixture comparison appears.

## signal contract
### Emits
No new tag; same signals/CLI outputs asserted.
### Invariants
- Neither file names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_cli.py`, `tests/test_cli_failure_surfacing.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' tests/test_cli.py tests/test_cli_failure_surfacing.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_cli.py tests/test_cli_failure_surfacing.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (the CLI run/inspect/failure-surfacing behaviour); per-file `pytest` shows the same tests passing; assert-line diff vs HEAD is line shifts only.

## done criteria
Both files build `Topology` values, name no `TopologyBuilder`, pass unchanged; suite + golden master + mypy + lint green.

## notes
Behaviour-preserving. The CLI writes records, so if a test compares to a committed fixture or asserts a recorded `fingerprint.qualname`, pin the body `__qualname__` (card 472) and FLAG. If a `--topology-module` test loads an attr, point it at a `Topology` value. Touch only these two files. NOTE: parallel workers edit other test files in the same tree — grade each card on its own files.

## self-review checklist
- [ ] Both files build `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only); any fixture pinned byte-identical.
- [ ] Suite + golden master + mypy + lint green.
```

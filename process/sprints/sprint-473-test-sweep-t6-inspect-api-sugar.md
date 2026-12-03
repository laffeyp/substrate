# Sprint 473 — test sweep T6: test_inspect.py + test_api_sugar.py → declarations (stage 11, wave B)

```yaml
---
id: 473
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468]
plan: stage-11 test-sweep breakdown, tranche T6
---
```

## scope

Convert the inline builder topologies in `tests/test_inspect.py` and `tests/test_api_sugar.py` to `Topology` values. Both use only producer/trigger/initial (no routes/views/embedded) — the plain case of card 468's mapping (committed `8dfab020`). Neither file may name `TopologyBuilder` after. These back NO committed record — behaviour-preserving (tests pass with unchanged assertions), not byte-identity.

Apply 468's mapping: `b.producer_kind(kind, schemas=[E], factory=lambda: body)` → `Producer(body, (E,))` (kind derives from the body name; pin `name=` via a `StrEnum` only where a test asserts a kind/id); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…)` over the typed `Ctx`; `b.termination(policy)` → `Topology(termination=policy)`; assemble `Topology(...)`; `Runtime(...).run(topology)` unchanged.

`test_api_sugar.py` tests the public `substrate.api` surface — if a test exercises a builder-only convenience that the declaration replaces with a different form, map it to the declaration's equivalent and keep the assertion. `test_inspect.py` reads records through the projections (`narrate`/`inspect`/`graph`) — those read the record, not the builder, so only the topology construction changes.

## prerequisites
- 468 (plain mapping proven).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Initial`/`Trigger`/`Ctx`); `tests/test_inspect.py`, `tests/test_api_sugar.py` IN FULL; `tests/test_runtime.py` (converted in 468) as the model.

## signal contract
### Emits
No new tag; same signals/inspection outputs asserted.
### Invariants
- Neither file names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_inspect.py`, `tests/test_api_sugar.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.initial(\|b\.view(\|b\.route(' tests/test_inspect.py tests/test_api_sugar.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_inspect.py tests/test_api_sugar.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (the inspection/narration/graph outputs; the api-surface behaviour); per-file `pytest` shows the same tests passing; the assert-line diff vs HEAD is line shifts only.

## done criteria
`test_inspect.py` and `test_api_sugar.py` build `Topology` values, name no `TopologyBuilder`, pass unchanged; suite, mypy, lint green.

## notes
Behaviour-preserving, not byte-identical — the plain case, mapping exactly 468's. `test_inspect` asserts on projection output (derived trigger/producer names may appear there — keep the assertion true by pinning a name via `StrEnum` if the test asserts a specific id/kind). If `test_api_sugar` exercises a builder-only convenience with no declaration equivalent, STOP and report. Touch only these two files.

## self-review checklist
- [ ] Both files build `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only); any projection-visible id pinned where asserted.
- [ ] Suite + mypy + lint green.
```

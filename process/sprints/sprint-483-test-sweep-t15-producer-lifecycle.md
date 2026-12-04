# Sprint 483 — test sweep T15: four producer-lifecycle test files → declarations (stage 11, wave B)

```yaml
---
id: 483
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468]
plan: stage-11 test-sweep breakdown, tranche T15
---
```

## scope

Convert the inline builder topologies in four producer-lifecycle test files to `Topology` values, so none names `TopologyBuilder`/`b.*`: `tests/test_inject_event.py` (4 calls), `tests/test_cancel_others.py` (4), `tests/test_cancel_before_start_354.py` (4), `tests/test_attach.py` (4). All plain (no routes/views/embedded). One concept across four same-shape files. Mapping proven in 468 (`8dfab020`). Behaviour-preserving (tests pass with unchanged assertions), not byte-identity.

Mapping (the breakdown's): `b.producer_kind(...)` → `Producer(body, (E,))` (kind from body name; pin `name=` via `StrEnum` only where asserted); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…)` over the typed `Ctx`; `b.termination` → `Topology(termination=…)`; a trigger subscribing to a lifecycle kind (e.g. `ProducerCancelled`) needs `Topology(external=(ThatKind,))`. Assemble `Topology(...)`; cancellation goes through `Runtime.cancel_producer`/`live_instances()` as before (not a declaration field); inject-event through `Runtime`'s inject path.

## prerequisites
- 468 (core mapping), 470 (the cancellation/`external=` pattern).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Initial`/`Trigger`/`Ctx`, `external`); the four test files IN FULL; `tests/test_cancel_producer.py` (converted in 470, uses `external=(ProducerCancelled,)`) and `tests/test_runtime.py` as models.

## signal contract
### Emits
No new tag; same signals asserted (inject-event; cancel-others policy; cancel-before-start; attach).
### Invariants
- None of the four files names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_inject_event.py`, `tests/test_cancel_others.py`, `tests/test_cancel_before_start_354.py`, `tests/test_attach.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' <the four files>` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest <the four files> -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (event injection; cancel-others cause/policy; cancel-before-start raise; attach); per-file `pytest` shows the same tests passing; assert-line diff vs HEAD is line shifts only.

## done criteria
The four files build `Topology` values, name no `TopologyBuilder`, pass unchanged; suite + mypy + lint green.

## notes
Behaviour-preserving. A trigger on a kernel lifecycle kind needs `external=` (as 470 did). If a test compares to a committed fixture, pin the body `__qualname__` (card 472) and FLAG. STOP and report if the declaration cannot express something (e.g. a cancellation path with no declaration form — map it through the runtime API and keep the assertion). Touch only these four files. Parallel workers edit other test files — grade each card on its own files.

## self-review checklist
- [ ] The four files build `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only).
- [ ] Suite + mypy + lint green.
```

# Sprint 470 — test sweep T3: test_liveness.py + test_cancel_producer.py → declarations (stage 11, wave B)

```yaml
---
id: 470
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468]
plan: stage-11 test-sweep breakdown, tranche T3
---
```

## scope

Convert the inline builder topologies in `tests/test_liveness.py` and `tests/test_cancel_producer.py` to `Topology` values. Both use only producer/trigger/initial (no `b.route`/`b.view`), so they are the plain case of the mapping that card 468 proved. Neither file may name `TopologyBuilder` after. The tests back NO committed record — behaviour-preserving (each test passes with its current assertions), not byte-identity.

Apply the mapping from the stage-11 test-sweep breakdown (proven in 468):
- `b.producer_kind(kind, schemas=[E], factory=lambda: body)` → `Producer(body, (E,))` (kind derives from the body name; pin `name=` via a small `StrEnum` only if a test asserts a kind/id the derived name would not match).
- `b.initial(kind, input=x)` → `Initial(producer_obj, input=x)`.
- `b.trigger(id, subscription=Subscription(kinds={"E"}), predicate=p, starts=kind, input_builder=f, policy=…, cooldown=…)` → `Trigger(on=E, when=p, start=producer_obj, input=f, policy=…, cooldown=…, name=id)`, `when`/`input` over the typed `Ctx`.
- `b.termination(policy)` → `Topology(termination=policy)`; assemble `Topology(producers=…, initial=…, triggers=…, termination=…)`; `Runtime(...).run(topology)` unchanged.

If a test asserts a trigger id or producer kind the derived name would not produce, pin it with a `StrEnum` (as 468 did for `bad-build`). If a test asserts on builder internals, Substitute Algorithm onto the `Topology`'s fields.

## prerequisites

- 468 (the plain producer/trigger/initial mapping proven).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`.
- `src/substrate/declaration.py` — `Topology`, `Producer`, `Initial`, `Trigger`, `Ctx`, kind derivation (the same types 468 used).
- `tests/test_liveness.py`, `tests/test_cancel_producer.py` IN FULL.
- `tests/test_routes.py` or `tests/test_runtime.py` as a worked model (converted in 468, committed `8dfab020`).

## signal contract

### Emits
No new tag. The tests assert the same runtime signals (liveness/backpressure, producer cancellation).

### Invariants
- Neither file names `TopologyBuilder` or defines `def _topo(b)`; each builds a `Topology`.
- Every test passes with its current assertions (behaviour-preserving).

## artifact contract

### Files modified
- `tests/test_liveness.py`, `tests/test_cancel_producer.py`

### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.initial(\|b\.view(\|b\.route(' tests/test_liveness.py tests/test_cancel_producer.py` returns nothing.
- Each file builds a `Topology(...)` and runs it with `Runtime(...).run(topology)`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_liveness.py tests/test_cancel_producer.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- Each test keeps its current assertions (the liveness/backpressure checks; the producer-cancellation checks — `ProducerCancelled`/`on_cancel` behaviour). A per-file `pytest` shows the same tests passing.
- The assert lines are unchanged in content (an assert-line diff against HEAD shows only line shifts), so no test is weakened.

## done criteria

`test_liveness.py` and `test_cancel_producer.py` define their topologies as `Topology` values, name no `TopologyBuilder`, and pass with their current assertions; the suite, mypy and lint green. Two more of the ~42 inline-builder test files are off the builder.

## notes

Behaviour-preserving, not byte-identical — the bar is the tests passing with their current assertions. These are the plain producer/trigger/initial case; the mapping is exactly 468's, without the Route/slot subtlety. Touch ONLY these two files. If a cancellation test reads a producer handle or an `on_cancel` hook the declaration exposes differently, map it to the declaration's form and keep the assertion; STOP and report only if the declaration cannot express it.

## self-review checklist

- [ ] Both files build `Topology` values; the grep for `TopologyBuilder`/`b.*` is clean.
- [ ] Every test passes with unchanged assertions (assert-line diff = line shifts only).
- [ ] Full suite + mypy + lint green.
```

# Sprint 468 — test sweep T1: convert test_routes.py + test_runtime.py to declarations (stage 11, wave B)

```yaml
---
id: 468
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [467]
plan: stage-11 test-sweep breakdown, tranche T1
---
```

## scope

First tranche of the test-topology sweep: convert the inline builder topologies in `tests/test_routes.py` and `tests/test_runtime.py` from `def _topo(b): b.producer_kind(...)` functions to `Topology(...)` values, so neither file names `TopologyBuilder`. These tests build topologies ad-hoc and read the resulting record in-test; they back NO committed golden-master record, so the conversion is behaviour-preserving — the bar is each test STILL PASSES, not byte-identity.

`test_routes.py` proves the hard case: a `Route` staging a slot (`slot="last_n"`) that a Trigger reads in the same cycle (`input_builder=lambda ctx: {"last_n": ctx.staged["last_n"]}`), plus the unsealable-input path. `test_runtime.py` covers core producer/trigger/initial/termination. Converting both establishes the builder→declaration mapping (incl. Route/slot and typed `Ctx`) for the later tranches.

The mapping (apply per the stage-11 test-sweep breakdown):
- `b.producer_kind("counter", schemas=[CountReached], schema_version=1, factory=lambda: counter)` → `Producer(counter, (CountReached,))` — the kind derives from the body name (`counter`), matching the old string; no `StrEnum` needed unless the old kind differs from the body name.
- `b.initial("counter", input=None)` → `Initial(counter_producer, input=None)` (hold the `Producer` in a local).
- `b.trigger(id, subscription=Subscription(kinds={"CountReached"}), predicate=p, starts="echo", input_builder=f, policy=PerEvent())` → `Trigger(on=CountReached, when=p, start=echo_producer, input=f, policy=PerEvent(), name=id)` where `when`/`input` take the typed `Ctx` (`ctx.staged["last_n"]` and `ctx.event.payload[...]` via the `Ctx` API in `declaration.py`).
- `b.route("stash-n", subscription=Subscription(kinds={"CountReached"}), slot="last_n", transform=t)` → `Route(on=CountReached, into=<slot>, transform=t, name="stash-n")` — the declaration's typed `Route`/`Slot`; the slot the Trigger reads via `ctx.staged` maps to the declaration's slot mechanism.
- `b.termination(quiescence())` → `Topology(termination=quiescence())`.
- Assemble `Topology(producers=…, initial=…, triggers=…, routes=…, termination=…)`; `Runtime(...).run(topology)` unchanged.

If a test asserts on builder internals (e.g. `assert callable(topo)`), Substitute Algorithm: assert on the `Topology`'s fields instead.

## prerequisites

- 467 (bundled annotations honest; the declaration is the only authoring surface in src).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`.
- `src/substrate/declaration.py` IN FULL — `Topology`, `Producer`, `Initial`, `Trigger`, `Route`, `View`, `Slot`/the slot mechanism, `Ctx` (how `ctx.staged`/`ctx.event` are exposed), `_wire_kind`, kind derivation.
- `tests/test_routes.py` and `tests/test_runtime.py` IN FULL (the files converted).
- A bundled `Topology` using a `Route`/slot as the model (grep the `topologies/` for a `Route(` use), to copy the staged-slot form.

## signal contract

### Emits
No new tag. The tests exercise the same runtime signals; their assertions (`InjectionApplied`, `InputBuildFailed`, `Echoed`, `ProducerStarted`) are unchanged.

### Invariants
- Neither `test_routes.py` nor `test_runtime.py` names `TopologyBuilder` or defines a `def _topo(b)` builder function; each builds a `Topology`.
- Every test in both files passes with the same assertions (behaviour-preserving).

## artifact contract

### Files modified
- `tests/test_routes.py`, `tests/test_runtime.py`

### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.route(\|b\.initial(\|b\.view(' tests/test_routes.py tests/test_runtime.py` returns nothing.
- Each file builds a `Topology(...)` and runs it with `Runtime(...).run(topology)`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_routes.py tests/test_runtime.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0 (unaffected; confirms no record touched).
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- `test_route_staged_message_visible_same_cycle` still asserts `echoed == [1, 2, 3]` and `substrate.InjectionApplied` with `target_input_slot="last_n"`; `test_unsealable_input_becomes_input_build_failed` still asserts `substrate.InputBuildFailed` with `trigger_id="bad-build"` and no `echo` `ProducerStarted`. The Route's staged slot reaches the Trigger in the same cycle through the declaration form.
- The two files' tests pass; the golden master is untouched.

## done criteria

`test_routes.py` and `test_runtime.py` define their topologies as `Topology` values, name no `TopologyBuilder`, and every test passes with the same assertions; the suite, golden master, mypy and lint green. The mapping (incl. Route/slot and typed `Ctx`) is proven for the later tranches. The remaining ~42 inline-builder test files and the 7 `pre*` oracles follow in the next tranches; the builder removal comes after.

## notes

Behaviour-preserving, NOT byte-identical — these topologies back no committed record, so the bar is the tests passing with their current assertions. The one subtlety is the typed `Ctx`/`Route`/`Slot` mapping: `ctx.staged["last_n"]` and the string-slot Route must become the declaration's typed slot form while the same-cycle staging still works (the `InjectionApplied`/`last_n` assertion is the proof). If the declaration cannot express the staged-slot read a test needs, STOP and report — that is a finding about the declaration's coverage, not something to force. Do not touch any other test file or the builder.

## self-review checklist

- [ ] `test_routes.py`/`test_runtime.py` build `Topology` values; the grep for `TopologyBuilder`/`b.producer_kind`/`b.trigger(`/`b.route(`/`b.initial(`/`b.view(` is clean.
- [ ] Every test in both files passes with the same assertions; the Route staged-slot same-cycle behaviour holds.
- [ ] Full suite + golden master + mypy + lint green.
```

# Sprint 464 — Runtime drives from Topology directly (stage 11, wave A, card A1)

```yaml
---
id: 464
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [463]
plan: stage-11 breakdown wave A; design r4:165 (Parallel Change), SEQUENCE :233-241
---
```

## scope

The flip of Parallel Change: `Runtime` reads a `Topology`'s fields directly instead of running it as a `Callable[[TopologyBuilder], None]`. Today `Runtime._drive` (`runtime.py:233`) does `builder = TopologyBuilder(); topology(builder); reg = builder.build()`, and the whole Runtime reads the resulting `Registration`. `Topology.__call__` (`declaration.py:427`) is the recipe for what that `Registration` holds.

- Add `Topology.to_registration() -> Registration`: build the `Registration` (its `ProducerKindReg`/`TriggerReg`/`RouteReg`/`InitialReg` maps and lists, `baseline`, `termination`) DIRECTLY from the declaration's frozen fields — replicating exactly what `__call__`'s `b.producer_kind`/`b.initial`/`b.view`/`b.trigger`/`b.route`/`b.baseline`/`b.termination` calls plus `build()` produce today, with the same lowering: the `_factory` closures for stateful and `Embedded` Producers (the one-per-run `state()` call and the identity factory, qualname preserved), `_lower`/`_lower_transform`, `_wire_kind`, `api.Subscription(kinds=...)`, and `build()`'s two name-checks (a Trigger starting an undeclared Producer; the initial-kind check). Do NOT construct a `TopologyBuilder` inside it — build the `Registration` structs directly, so the declaration is self-sufficient (wave B deletes the now-unused builder).
- `Runtime._drive`/`run`/`_run` signatures take `Topology` (not `Callable[[TopologyBuilder], None]`); `_drive` sets `reg = topology.to_registration()`. Every downstream read of `reg` (`_manifest(reg)`, `_bootstrap(reg)`, `reg.initials`/`reg.views`/`reg.producer_kinds`/`reg.triggers`/`reg.routes`/`reg.baseline`/`reg.termination`/`reg.has_wall_clock_cooldown`) is UNCHANGED — `to_registration()` returns the same `Registration` type.
- `TopologyBuilder`, `Registration`, `Topology.__call__` and the translation helpers STILL EXIST and are not removed — wave B removes the builder, `__call__` and the doubles, and decides `Registration`'s fate. This card only changes how `reg` is PRODUCED.

Behaviour-preserving, byte-identical: `to_registration()` yields a `Registration` equal, field for field, to `b := TopologyBuilder(); topology(b); b.build()` for every bundled topology, so the manifest and all driving are unchanged.

## prerequisites

- 463 (stage 10 complete; the `Record` manifest reads the manifest the Runtime writes, filled from `Registration` until this stage).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-builder-removal.md`.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — the builder-replaced-by-declaration section (`:100-189`) and the Parallel Change note (`:165`).
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` — stage 11 (`:233-241`).
- `src/substrate/declaration.py` IN FULL — `Topology` (`:377`), `__call__` (`:427`), the translation helpers `_lower`/`_lower_transform`/`_wire_kind`, `Producer`/`Embedded`/`Initial`/`View`/`Route`/`Trigger`.
- `src/substrate/kernel/topology.py` IN FULL — `TopologyBuilder`, its `producer_kind`/`initial`/`view`/`trigger`/`route`/`baseline`/`termination`/`build` methods (what each writes into `Registration`), and `Registration`/`ProducerKindReg`/`TriggerReg`/`RouteReg`/`InitialReg`.
- `src/substrate/kernel/runtime.py` — `run`/`_run`/`_drive` (`:179-291`), `_bootstrap`/`_resume_bootstrap`, `_manifest` (`:542`), every `reg.` read.
- The runtime/topology tests and the golden-master test.

## signal contract

### Emits
No new tag. Every record is byte-identical (same `Registration` → same manifest and driving).

### Invariants
- `Runtime` drives from `Topology.to_registration()`, not `builder = TopologyBuilder(); topology(builder); builder.build()`.
- `to_registration()` builds the `Registration` directly (no `TopologyBuilder` instance), with the same lowering and name-checks.
- Every `reg.`-reading site in Runtime is unchanged; the manifest bytes are identical.

## artifact contract

### Files modified
- `src/substrate/declaration.py` (`to_registration`), `src/substrate/kernel/runtime.py` (`_drive` and the `run`/`_run`/`_drive` signatures)
- the runtime/topology/declaration tests; `WORKING_AGREEMENT.md` if a home note changes

### Content assertions
- `Topology.to_registration()` exists and returns a `Registration`; it does not instantiate `TopologyBuilder`.
- `runtime.py`'s `_drive` sets `reg = topology.to_registration()`; no `TopologyBuilder()` call remains in `runtime.py`.
- `run`/`_run`/`_drive` are typed on `Topology`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, golden master BYTE-IDENTICAL (no record regenerated; the driving is unchanged).
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/substrate conformance --no-perf` — 0 failed (replay Level-2 clean, as at stage-10 close).
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test builds, for EVERY bundled topology, `reg_builder = (b := api.TopologyBuilder(), topo(b), b.build())[-1]` and `reg_direct = topo.to_registration()`, and asserts the two are field-for-field equal: same `producer_kinds` keys and each `ProducerKindReg`'s fields (schemas, schema_version, deterministic, author_version, budget, the factory's behaviour), same `triggers` (id, subscription kinds, starts, policy, cooldown), same `routes` (id, slot), same `initials` (kind, input), same `views`, `baseline`, `termination`. A stateful Producer's factory from `to_registration()` returns the SAME body across firings (the one-per-run `state()` guard), as the builder's did.
- The golden master is byte-identical; conformance replay is Level-2 clean.

## done criteria

`Runtime` drives from `Topology.to_registration()`, which builds the `Registration` directly from the declaration without a `TopologyBuilder`; every record is byte-identical; `TopologyBuilder`/`Registration`/`__call__` still exist for wave B to remove; the golden master, conformance and both suites green. Wave B then removes the builder, `__call__` and the doubles, and rules on `Registration`.

## notes

Byte-identity is the whole point of this card. `to_registration()` must reproduce EXACTLY what `__call__`+`build()` build — the subtle parts are the stateful/`Embedded` `_factory` closures (the `state()` factory is called ONCE per run and the identity factory hands back the same body every firing — `declaration.py:429-440`), the `_lower`/`_lower_transform` wrapping, and `_wire_kind` for subscription kinds. If any bundled topology's `reg_direct` differs from `reg_builder` in the equality test, STOP and align — do not regenerate the golden master to paper over a difference. Keep `Registration` and the builder present; this card is the driver flip only.

## self-review checklist

- [ ] `Topology.to_registration()` builds `Registration` directly (no `TopologyBuilder` instance); `_drive` uses it; `run`/`_run`/`_drive` typed on `Topology`; no `TopologyBuilder()` in `runtime.py`.
- [ ] The per-topology equality test (`to_registration()` == `__call__`+`build()`) passes for every bundled topology, incl. a stateful Producer's one-body-per-run factory.
- [ ] Golden master byte-identical (no record regenerated); conformance Level-2 clean; both repos' suites + mypy + lint green.
- [ ] `TopologyBuilder`/`Registration`/`__call__` still present for wave B.
```

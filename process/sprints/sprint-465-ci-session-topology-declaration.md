# Sprint 465 — ci_session_topology becomes a declaration (stage 11, wave B, card B1)

```yaml
---
id: 465
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [464]
plan: stage-11 breakdown wave B; design r4:165 ("session last")
---
```

## scope

`ci_session_topology` (`topologies/session/ci.py:70`) is the bundled `session` and `daily` entry, and the last builder-FUNCTION topology card 464 had to bridge with the `BuilderFunction` adapter. It returns `Callable[[api.TopologyBuilder], None]`: `topo(b)` calls `_ci_base()(b)` (the session `Topology`'s `__call__`, translating it onto `b`) and then adds, through builder calls, a `driver_stepper` Producer, its `initial`, and the `driver-stepper-on-returned` Trigger. Convert it to return a `Topology`.

- `ci_session_topology(...) -> Topology`. Build `base = session_topology(config=cfg)` (already a `Topology`), then return a `Topology` whose fields are the base's PLUS the three additions:
  - the `driver_stepper` Producer — a `Producer` with `body=` the `_stepper` async generator (`_ci_stepper_factory`'s inner), `emits=(UserMessage,)`, `deterministic=True`, its kind pinned to `PRODUCER_KIND_DRIVER_STEPPER` (a `name=`). `_stepper` reads `turn_index` from its input and is stateless per firing, so it is a plain `Producer` (a `body`, not a `state` factory).
  - `initial=base.initial + (Initial(driver_stepper, input={"turn_index": 0}),)`.
  - `triggers=base.triggers + (` the returned-Trigger `,)`: a declaration `Trigger(on=` the types behind `TURN_END_KINDS`, `start=driver_stepper, when=` the `+1 < len(turns)` predicate over `Ctx`, `input=` the `turn_index+1` builder over `Ctx`, `policy=PerEvent())`. The subscription kinds it lowers to MUST equal `TURN_END_KINDS`.
  - `producers=base.producers + (driver_stepper,)`, `views=base.views`, `routes=base.routes`, `termination=base.termination`, `baseline=base.baseline`, `external=base.external` — carried over unchanged.
- The `turns[-1] == "/exit"` guard and the `_ci_base` `SessionConfig` (including `termination=threshold_count(SESSION_ENDED, 1)`) are unchanged.

Behaviour-preserving, byte-identical: `ci_session_topology()` now a `Topology`, so Runtime drives it through `to_registration()` (card 464), not the `BuilderFunction` adapter. The bundled `session` and `daily` `ci_mode` records in the golden master stay BYTE-IDENTICAL — same producer kinds, same `driver_stepper` firings, same `SessionEnded` finalisation.

## prerequisites

- 464 (`Topology.to_registration()`; Runtime drives declarations directly; the `as_fragment`/extend forms on `Topology`).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-builder-removal.md`.
- `src/substrate/topologies/session/ci.py` IN FULL.
- `src/substrate/declaration.py` — `Topology` (`:377`), `Producer`, `Initial`, `Trigger`, `View`, `Route`, `as_fragment` (`:422`), `to_registration` (`:437`), `_wire_kind`, how a `Trigger`'s `on`/`when`/`input` lower.
- `src/substrate/topologies/session/vocabulary.py` — `PRODUCER_KIND_DRIVER_STEPPER`, `TRIGGER_ID_DRIVER_STEPPER_ON_RETURNED`, `TURN_END_KINDS`, `SESSION_ENDED`, and the Struct types behind `TURN_END_KINDS` (`Returned`, the old-record `Park`).
- `src/substrate/topologies/session/__init__.py` — `session_topology` (`:1265`), to see how it builds its own `Topology` (the `Producer`/`Trigger` forms to match).
- `src/substrate/topologies/bundled.py` (`:145`, `:177` — how `session`/`daily` register `ci_session_topology`), and the golden-master + session CI tests.

## signal contract

### Emits
No new tag. The `session`/`daily` `ci_mode` records are byte-identical.

### Invariants
- `ci_session_topology(...)` returns a `Topology`; Runtime drives it via `to_registration()`, not `BuilderFunction`.
- The `driver_stepper` Producer, its `initial`, and the returned-Trigger are declaration pieces; the Trigger's lowered subscription equals `TURN_END_KINDS`.
- The session/daily records are byte-identical; the `/exit`-guard and the `SessionConfig` are unchanged.

## artifact contract

### Files modified
- `src/substrate/topologies/session/ci.py`
- the golden-master / session-CI tests if a construction call changes; `WORKING_AGREEMENT.md` if a home note changes

### Content assertions
- `ci_session_topology` is annotated `-> Topology` and returns a `Topology`; no `def topo(b: api.TopologyBuilder)` remains in `ci.py`.
- The `driver_stepper` Producer carries `name=PRODUCER_KIND_DRIVER_STEPPER`, `deterministic=True`, `emits=(UserMessage,)`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, the `session`/`daily` records BYTE-IDENTICAL, NO record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/substrate conformance --no-perf` 0 failed.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test asserts `ci_session_topology()` is a `Topology` (not a callable needing a builder), and that `to_registration()` on it yields the same `Registration` the old `BuilderFunction`-adapter path yielded — same producer-kind keys (incl. `driver_stepper`), same `driver-stepper-on-returned` Trigger subscription kinds (`== TURN_END_KINDS`), same initials (session's + `driver_stepper@turn_index=0`), same termination.
- The golden master's `session` and `daily` records are byte-identical; conformance replay Level-2 clean.

## done criteria

`ci_session_topology` returns a `Topology`; the bundled `session`/`daily` run through `to_registration()`; their records are byte-identical; the golden master, conformance and both suites green. The remaining builder-function callers (`session_registry`, `swebench_solver/bundled`, `best_of_n`, `runs/hold`) convert in the following wave-B cards; the `BuilderFunction` adapter and the builder itself are removed once no caller passes a builder function.

## notes

Byte-identity is the constraint: the `session`/`daily` records are in the golden master. The delicate part is the returned-Trigger — the builder form uses `subscription=Subscription(kinds=TURN_END_KINDS)` and raw `ctx.event.payload.get(...)`; the declaration form uses a typed `on=`/`when`/`input` over `Ctx`, and its lowered subscription MUST equal `TURN_END_KINDS` and its predicate/input must behave identically. Match `session_topology`'s own `Trigger` declarations for the form. Do NOT regenerate the golden master to absorb a difference — if the `Registration` differs from the adapter path's, align the declaration. Leave the other builder-function callers and the adapter for later cards.

## self-review checklist

- [ ] `ci_session_topology -> Topology`; no `topo(b: TopologyBuilder)` in `ci.py`; the three additions are declaration pieces on the base `Topology`.
- [ ] `to_registration()` on it equals the old adapter path's `Registration` (producer kinds, the returned-Trigger subscription `== TURN_END_KINDS`, initials, termination).
- [ ] `session`/`daily` records byte-identical (no regeneration); golden master + conformance + both suites + mypy + lint green.
```

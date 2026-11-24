# Sprint 365 — the typed declaration pieces

```yaml
---
id: 365
status: closed
status_note: 2026-11-24. src/substrate/declaration.py added beside protocols.py/types.py: Body/ContextBody, Producer[In,Out], View[T], Predicate[E] (alias over Ctx[E]), Trigger[E,In], Route[E,S], Slot[S], Initial, Fragment, Topology, and the identifier NewTypes; Topology.__call__ translates onto today's TopologyBuilder; not exported from api.py (nothing above changed). The R-1 ensemble rewritten on it at reference/r1_ensemble_declared.py, beside the shipped r1_ensemble.py (shipped topology and its record untouched). Graded by re-run: test_typed_topology_365.py 8 passed (2/2 deterministic); mypy --strict clean on declaration.py + the declared ensemble; mypy --strict on _typed_topology_negatives_365.py fails (6 errors) catching the four wiring mistakes; the declared ensemble's 27 events equal the shipped ensemble's under all_divergences with the derived-name map (zero differences); run-twice fires the judge both times (the prototype's Once() state-leak is gone — the declaration holds no run state). Canonical-home row added to WORKING_AGREEMENT.md. Committed with the stage-3 batch.
phase: substrate-refactor-typed-pieces (sequence stage 3)
pass_kind: functional
depends_on: []
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Add the typed declaration pieces BESIDE the old code — nothing removed, nothing above them changed (the expand phase of Parallel Change). The pieces: `Body[In, Out]` and `ContextBody[In, Out]` (the Producer Protocol that an async generator matches), `View[T]`, `Predicate[E]`, `Trigger[E, In]`, `Route[E, S]`, `Topology`, `Fragment`, and the identifier types. `Topology` and `Fragment` carry every form today's builder has (the table in the design paper's "Other builder declarations": external kinds, `Park`, lifecycle subscription, a Trigger on several kinds, routes, instruments, baseline, Budget/schema_version, cooldowns, per-run state, `as_fragment`). `Topology` defines `__call__(self, b)` that translates the declaration into calls on today's `TopologyBuilder`, so `Runtime.run(topology)` accepts it unchanged. Names derive from the code (a Producer from its body function, a Trigger as `<what it starts>-on-<event>`, a View from its type and what it reads) or pin to a closed enum where the name is a contract.

The prototype exists: `process/planning/substrate-boundary-and-runbook-2026-11-09/evidence-topology-value/` holds the declaration types and the ensemble rewritten on them, passing `mypy --strict`, catching four wiring mistakes, and producing the same events as the original. This card moves that prototype into the package and extends it to the forms the ensemble did not exercise (Route, lifecycle subscription, composition). The Bus arrives at stage 4 and `Record` at stage 10 — not here.

Stage 5's first topology conversion is the production consumer this card serves (the working-agreement rule that a new primitive names its consumer); name it in the card when stage 5's order is set — the smallest topology converts first.

## prerequisites

- none (first card of stage 3; the typed pieces are added beside the old code)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Types for the nine pieces", "Topology construction", "The Producer Protocol", "Other builder declarations", "Names and references"; and the new `docs/specs/*/draft8|draft6|draft2|v17` from stage 2
- `process/planning/substrate-boundary-and-runbook-2026-11-09/evidence-topology-value/` — the whole prototype (tv.py the declaration types, r1_value/multi/pinned_name/negative/twice/compare the tests), read in full
- `src/substrate/protocols.py`, `src/substrate/types.py` — where Producer, View, Event, the id types live today; the new pieces sit beside them
- `src/substrate/kernel/topology.py` — today's `TopologyBuilder`, `TriggerReg`, `RouteReg`, `Registration`, so `Topology.__call__` translates onto them
- `src/substrate/reference/` — the shipped ensemble topology the test runs
- `process/WORKING_AGREEMENT.md` — the canonical-home registry (where each new type lives) and the production-consumer rule

## signal contract

### Emits
No new tags. These are declaration types; the events on the wire are unchanged because `Topology.__call__` drives today's builder.
### Invariants
- Added beside the old code; `TopologyBuilder`, `TriggerReg`, `RouteReg`, `Registration` and every current topology still work untouched.
- `Topology` holds no run state (that is stage 4's Bus); a declaration is frozen and runs many times.
- Every name in the ensemble declaration is derived or enum-pinned, none typed as a string by the author.

## artifact contract

### Files created or modified
- the new declaration module(s) under `src/substrate/` (home chosen against the canonical-home registry; the prototype's `tv.py` is the seed), exporting `Body`, `ContextBody`, `View`, `Predicate`, `Trigger`, `Route`, `Topology`, `Fragment` and the id types.
- the ensemble topology rewritten on the declaration, beside the old one (or replacing the reference ensemble only if its record stays equivalent).
- `tests/test_typed_topology_365.py`.
### Content assertions
- `Topology` and `Fragment` are frozen and carry the builder-form fields named above.
- The ensemble declaration names nothing with an author-typed string; `mypy --strict` passes on the declaration module and the rewritten ensemble.
### Command exit codes
- `uv run mypy --strict` on the new module and the rewritten ensemble returns 0.
- `uv run python -m pytest tests/test_typed_topology_365.py` returns 0.
- `scripts/ci_local.sh` returns 0 (Supervisor concludes).

## observation contract

`pass_kind: functional`. The real path: the ensemble runs on the real `Runtime` through the new declaration.
- `Runtime.run(ensemble_declaration)` finalises, and its events equal the original ensemble's under the Golden Master comparison (card 359's `all_divergences` with the derived-name map `adjudicator→adjudicate`, `member-m0→answer-m0`). Show the zero-difference result.
- The four wiring mistakes from the prototype's `negative.py` are each rejected by `mypy --strict`. Show them.
- One declaration runs twice and fires the judge both times (the prototype's `twice.py` once run state is out; if run state still blocks a second run, that is stage 4's Bus — record it as the known boundary, do not fake it).

## done criteria

The typed declaration pieces exist beside the old code; the ensemble runs through the new `Topology` on the real `Runtime` with events equal to today's; `mypy --strict` catches the four wiring mistakes; nothing above the new types changed.

## self-review checklist
- [ ] Added beside the old code; every current topology still runs.
- [ ] Ensemble through the declaration equals today's events (shown).
- [ ] Four wiring mistakes caught by mypy --strict (shown).
- [ ] No author-typed string names in the ensemble declaration.
- [ ] `scripts/ci_local.sh` passes.

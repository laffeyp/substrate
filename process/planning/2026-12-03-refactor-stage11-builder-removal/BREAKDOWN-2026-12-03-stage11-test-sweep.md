# Stage 11 wave B — the test-topology sweep: breakdown

*Date 2026-12-03. Sub-plan of the stage-11 breakdown for the gating bulk: the test files that define topologies with `TopologyBuilder`. A new dated breakdown; the parent stays.*

## The two kinds

A survey (`grep -rlE '\bb\.(producer_kind|trigger|route|initial|view)\(' tests/`) finds 51 files, of two kinds:

1. **The `pre*` oracle snapshots (7 files, `tests/support/pre{373,375,376,382,383}_*.py`).** Frozen old-builder forms kept as the Strangler-Fig "old side" to prove the stage 5-9 declaration conversions matched. Those conversions are committed and the golden master guards their records, so the oracles are spent dead code. design r4:165 (Strangler Fig: old and new side by side until the last topology moves) and r4:189 (Remove Dead Code) sanction removing the old side once the move is done. Their removal, with the comparison tests that consume them, is the LAST test-sweep card — after every live topology is a declaration — so nothing that still needs the oracle breaks. Each such removal is agent-resolved on those grounds and recorded (the kit's general no-whole-file-deletion guidance yields to the stage's own design, which is more specific).

2. **The real inline-builder test topologies (~44 files).** Kernel/runtime feature tests that build small topologies ad-hoc to exercise one behaviour — `test_robustness.py` (47 builder calls), `test_composition.py` (32), down through `test_inspect.py`/`test_cli.py`/`test_liveness.py`/`test_cancel_producer.py` (12-14) to many at 4-9. They back NO committed record, so conversion is BEHAVIOUR-PRESERVING (the test still passes), not byte-identical. Convert each `def _topo(b): b.producer_kind(...)` to a `Topology(...)` value.

## The mapping (builder call → declaration piece)

- `b.producer_kind(kind, schemas=[E], schema_version=v, factory=lambda: body)` → `Producer(body, (E,), …)`. The kind derives from the body function's name when `name=` is omitted (`counter` → `"counter"`), matching the old string; pin `name=` (a `StrEnum`, per card 465's `_CiVocab`) only when the test used a kind the body name would not derive. `start=body` and stateful `factory`/`embedded` forms follow `declaration.py`'s `Producer`/`_producer_kind_reg`.
- `b.initial(kind, input=x)` → `Initial(producer_obj, input=x)` — hold the `Producer` objects in locals and reference them.
- `b.trigger(id, subscription=Subscription(kinds={"E"}), predicate=p, starts=kind, input_builder=f, policy=…, cooldown=…)` → `Trigger(on=E, when=p_over_Ctx, start=producer_obj, input=f_over_Ctx, policy=…, cooldown=…, name=id)`. The typed `on=E` must lower to the same subscription kinds; `when`/`input` take a typed `Ctx` (so `ctx.staged[...]`/`ctx.event.payload[...]` map to the `Ctx` API — read `declaration.py`'s `Ctx`).
- `b.route(id, subscription=Subscription(kinds={"E"}), slot=name, transform=t)` → `Route(on=E, into=slot_obj, transform=t, name=id)` — the declaration's typed `Route`/`Slot`/`View`; the slot a Trigger reads via `ctx.staged` maps to the declaration's slot mechanism.
- `b.view(name, view)` → `View(…)`; `b.baseline(**kw)` → `Topology(baseline=kw)`; `b.termination(policy)` → `Topology(termination=policy)`.
- Assemble: `Topology(producers=(…), initial=(…), triggers=(…), routes=(…), views=(…), termination=…)`, then `Runtime(...).run(topology)` as before.

## Tranches

- **T1 (first, proves the mapping incl. the hard case):** `test_routes.py` + `test_runtime.py` — Route + staged-slot + core producer/trigger/initial. 2 files (hard rule 6).
- **T2…Tn:** the remaining ~42 files, clustered ≤2-3 small files or one big file per card, by feature. `test_robustness.py` (47) and `test_composition.py` (32) are solo cards.
- **T-last:** remove the 7 `pre*` oracles and their comparison tests (sanctioned dead-code removal, recorded), once every live topology is a declaration.

## Then the removal

After the sweep: no code calls `TopologyBuilder`. Remove the `TopologyBuilder` class, the `BuilderFunction` adapter + `as_registrable`, `Topology.__call__` and the translation helpers, the two `_RecordingBuilder` doubles, `params_by_arm`, and `best_of_n_correction` (its callers converted in the sweep); narrow the param types in `session_registry`, `runs/hold`, `Embedded.of` and `runtime.py`'s `TYPE_CHECKING` from `Callable[[TopologyBuilder], None]` to `Topology`. Then wave C (kind tables + session enums) and wave E (substrate-ui). Done-when: no `TopologyBuilder`/`Registration` import or call in either repo; no user-facing string names them.

## Risk

The conversions are behaviour-preserving, not byte-identical — the bar is each test passing. The one subtlety is the typed `Ctx`/`Route`/`Slot` mapping for tests that use staged slots or raw-payload predicates; T1 proves it. The full non-realmodel suite is the gate on every card.

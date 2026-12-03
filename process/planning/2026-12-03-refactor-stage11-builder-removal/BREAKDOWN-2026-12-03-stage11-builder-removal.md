# Stage 11 — builder removal: breakdown

*Date 2026-12-03. Plan for SEQUENCE stage 11 (`:233-241`), the contract phase of the builder→declaration Parallel Change (design r4:165). A new dated breakdown; the stage-10 breakdown stays on disk.*

## Where stage 11 starts

Every topology is a `Topology` declaration (`declaration.py:377`). `Topology.__call__(b)` (`:427`) translates the declaration's frozen fields onto `TopologyBuilder` method calls. `Runtime._drive` (`runtime.py:233`) runs `builder = TopologyBuilder(); topology(builder); reg = builder.build()`, and the whole Runtime reads the resulting `Registration` — `_manifest(reg)` (`:542`), `_bootstrap(reg)`, `reg.initials`/`reg.views`/`reg.producer_kinds`/`reg.triggers`/`reg.routes`/`reg.baseline`/`reg.termination`/`reg.has_wall_clock_cooldown`. Stage 10 left `Record`'s manifest filled from `Registration` "until stage 11".

Blast radius: 24 files in `src/substrate` and 60 in substrate-ui (excluding `node_modules` and `.gen.`) name `TopologyBuilder`/`Registration` — most of the latter are tests that define topologies with `api.TopologyBuilder`, plus the kind/record generators.

## The hard constraint

BYTE-IDENTICAL records. Whatever Runtime drives from must yield the same manifest bytes and the same driving as `topology(builder); builder.build()` does today. The golden master (18 `ci_mode` records) and `scripts/diff_regenerated_records.py` are the proof on every card. The `.gen.ts` files in substrate-ui stay identical (event kinds keep their names) — assert it.

## Done when (SEQUENCE :241)

No code in either repository imports or calls `TopologyBuilder` or `Registration`, and no string shown to the user names them.

## Waves

**Wave A — Runtime drives from `Topology` directly (byte-identical).** The switch of the driver, as Parallel Change's expand→flip. `Topology` grows the means to produce what Runtime needs WITHOUT `TopologyBuilder`: inline today's `__call__`+`build()` effect — the `_factory` closures for stateful/embedded Producers, `_lower`/`_lower_transform`, `_wire_kind`, `api.Subscription`, and `build()`'s two name-checks (now largely in `__post_init__`). `Runtime._drive`/`run` take `Topology` and drive from it. `TopologyBuilder`/`Registration`/`__call__` still EXIST (wave B removes them). Records byte-identical. Likely 2 cards: A1 the Topology-side production of the run structure; A2 the Runtime switch to it, with the golden master and diff as the gate. The fate of `Registration` as a name is wave B's to decide; wave A may keep an internal frozen product so the Runtime read sites change as little as possible.

**Wave B — remove the builder, the translation, the doubles.** Delete `TopologyBuilder`, `Topology.__call__` and the translation helpers that only it used, the two `_RecordingBuilder` test doubles (design r4:183), and `params_by_arm` (`assay/preregistration.py`, replaced by hashing an arm once it is a declaration). Substitute Algorithm in the tests that assert on builder internals (`b._reg.producer_kinds`, `assert callable(topo)`, `b.termination_str`) — assert on `Topology`'s fields instead. Convert the remaining substrate callers. DECISION for this wave (resolve on the grounds then): `Registration` must go per the done-when, so either Runtime reads `Topology`'s fields directly or the internal product is a differently-named frozen record; pick the one that keeps the manifest bytes identical with the least Runtime churn.

**Wave C — kind tables and session enums.** Remove the event-kind constant tables and the tests that keep those strings equal to class names (the kind derives from the class — design r4:258; a string appears only on the wire, written by the runtime). Confirm the session's Producer-kind and Trigger-id constants are closed enums; convert any that are not.

**Wave D — docs.** Rewrite the tutorial and `docs/adding-a-topology.md` for the declaration, in new dated versions (the prior versions stay on disk).

**Wave E — substrate-ui (the 60-file conversion).** `scripts/gen_kinds.py` reads kinds, Trigger subscriptions and Views from the `Topology` in place of `b.build()`. Convert `demo_topologies.py`, `gen_demo_records.py`, `harness/shakeout/fixtures/write_session_shapes.py`, and the tests that define topologies with `api.TopologyBuilder`. `web/app/state/studio.ts:131` names the declaration in place of `TopologyBuilder`. The generated `.gen.ts` files stay byte-identical — assert it. substrate-ui's suite (445) and the build table green.

## Order and risk

Wave A is the crux and the only byte-identity risk; it moves first and proves itself on the golden master before anything is removed. B, C, E are removals and conversions that cannot start until A has flipped the driver. D is independent prose. E is the largest by file count and lands last, after the substrate side holds.

# Sprint 452 — the embedded export map moves from a callable attribute to the Embedded declaration (stage 9, composition, card 4)

```yaml
---
id: 452
status: pending
phase: substrate-refactor-composition (sequence stage 9 — composition)
pass_kind: architecture
depends_on: [451]
plan: SEQUENCE stage 9; design § "Same-bus merge and embedding" (RESEARCH-...-r4.md:663-665)
---
```

## scope

Stage 9's export-map piece. Today the export map for an embedded substrate travels as `start.__substrate_export_map__`, an attribute attached to the `start` callable in `composition.py:214`, and `producer_kind` BUILDS the factory at registration (`topology.py:208-215`) only to `getattr` the attribute off the built callable (`raw = getattr(built, "__substrate_export_map__", None)`, `:215`) into `ProducerKindReg.export_map`. The design (§ "Same-bus merge and embedding", r4:663): "the export map is a field of an `Embedded` Producer declaration, keyed by Struct class (`exports={Tick: OuterTick}`), and the manifest reads it directly." Move Field: the map rides the declaration, read directly, so no factory is built to fish it.

- Make the export map a field of the embedded producer DECLARATION, so `producer_kind` reads it directly instead of building the factory to `getattr` `__substrate_export_map__`. Shape this as the design states — an `Embedded` producer declaration carrying `exports` — reading `composition.py`, `topology.py` and `runtime.py` for how the declaration, the factory and `ProducerKindReg.export_map` fit; keep the map's VALUE the wire form the manifest records (inner kind name → outer schema name), whatever the declaration's key type.
- `exports` is keyed by Struct CLASS on the declaration (`exports={Tick: OuterTick}`), not the string inner-kind name it is today. The two callers change from string to class keys: `conformance/conformance.py:335` (`exports={"CountReached": OuterTick}`) and `reference/r3_codesynth.py:218` (`exports={"ArtifactReady": OuterArtifact}`). The manifest still records the string inner-kind name as the key, derived from the class, so the recorded `export_map` is byte-identical.
- Delete `start.__substrate_export_map__` (`composition.py:214`) and the build-the-factory-to-`getattr` path in `producer_kind` (`topology.py:208-217`); a factory that raises is still refused, but not by building it to fish the map.
- Leave the `inner_root`-key typing (Replace Primitive with Object, r4:665) to a follow-on card — this card is the export map's home only.

Behaviour-preserving: the `RunStarted` manifest's exports section is byte-identical (same inner-kind-name → outer-schema-name map), and an embedded run exports the same kinds. The change is where the map is declared and that the manifest reads it without building the factory.

## prerequisites

- 451 (stage 9: the fan-in work and the retired-topology removal; the composition module in focus).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — § "Same-bus merge and embedding" (`:657-665`).
- `src/substrate/kernel/composition.py` IN FULL — `embedded_substrate` (`:87`), the rules build, `start.__substrate_export_map__` (`:214`), `ExportRule`.
- `src/substrate/kernel/topology.py` — `producer_kind` (`:180-220`), the factory build + `getattr` (`:208-217`), `ProducerKindReg`, and how a declaration reaches the registry.
- `src/substrate/kernel/runtime.py` — where the manifest's exports section is built from `pk.export_map` (`:565-605`).
- `src/substrate/conformance/conformance.py:335` and `src/substrate/reference/r3_codesynth.py:216-220` — the two callers.
- The embedded/composition tests (grep `embedded_substrate`, `export_map`, `__substrate_export_map__`) and any manifest/`RunStarted` test that pins the exports section.

## signal contract

### Emits
No new tag. The `RunStarted` manifest's exports section is byte-identical.

### Invariants
- The export map is a field of the embedded producer declaration, keyed by Struct class; `producer_kind` reads it directly and no longer builds the factory to `getattr` `__substrate_export_map__`.
- `start.__substrate_export_map__` is gone; the recorded `export_map` (inner kind name → outer schema name) is unchanged; an embedded run exports the same kinds.

## artifact contract

### Files modified
- `src/substrate/kernel/composition.py`, `src/substrate/kernel/topology.py` (and `runtime.py` only if the manifest read must change)
- `src/substrate/conformance/conformance.py`, `src/substrate/reference/r3_codesynth.py` (the two callers → class keys)
- the embedded/composition tests; `WORKING_AGREEMENT.md` if the home registry named the attribute

### Content assertions
- `grep -rn '__substrate_export_map__' src/substrate` returns nothing.
- `producer_kind` has no `getattr(..., "__substrate_export_map__", ...)`; the export map comes from the declaration.
- `exports=` at the two call sites uses Struct classes, not string keys.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <the embedded/composition/conformance tests> -q` 0, golden master byte-identical.
- `.venv/bin/substrate conformance --no-perf` passes (the embedded conformance check 335).
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test builds an embedded topology (the conformance `_BASIC` with `exports={CountReached: OuterTick}`, now class-keyed) and asserts the `RunStarted` manifest's exports section is the SAME `{inner_kind_name: outer_schema_name}` map as before, and that a run exports the mapped kind onto the outer bus. `producer_kind` registers the embedded kind WITHOUT building the factory to fish the map (a factory with a detectable build-time marker is not built for the map).
- The embedded conformance check and the golden master stay green.

## done criteria

The embedded export map is a field of the declaration, keyed by Struct class, read directly by `producer_kind`/the manifest; the callable attribute and the build-to-`getattr` are gone; the recorded exports section is byte-identical; the two callers use class keys; the suite and the embedded conformance check are green. The `inner_root` typing and the placeholder-termination removal (the `termination=quiescence()` overwrite shape, r4:651) are the stage's remaining pieces with `on_failure`.

## notes

Behaviour-preserving: the manifest records inner-kind-name → outer-schema-name; keep that exact map whatever the declaration key type, so the record does not move. Reading `composition.py`/`topology.py`/`runtime.py` tells you the real declaration path — shape the `Embedded` declaration to what is there, do NOT invent a parallel registry. A factory that raises when built is still refused, by a check that does not exist only to fish the map. Leave `inner_root` typing for its own card. Grep both repos for `__substrate_export_map__` and `embedded_substrate` callers before changing the signature.

## self-review checklist

- [ ] Export map is a declaration field, class-keyed; `producer_kind` reads it directly; no factory built to fish it; `__substrate_export_map__` gone (grep empty).
- [ ] The two callers use Struct-class keys; the recorded `export_map` (inner kind name → outer schema name) byte-identical.
- [ ] Embedded conformance check + golden master byte-identical; a test pins the manifest exports section unchanged.
- [ ] `inner_root` typing left for its own card; full suite + mypy + lint green; both repos grepped for the attribute.
```

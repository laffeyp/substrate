# Sprint 461 — one TopologyManifest Struct, with the initial-Producers field (stage 10, wave B)

```yaml
---
id: 461
status: pending
phase: substrate-refactor-record (sequence stage 10 — reading the record)
pass_kind: architecture
depends_on: [460]
plan: stage-10 breakdown wave B; design r4:833-839; the ratified vocab proposal below
---
```

## scope

The ONE record change of stage 10 (and of the whole stages 8–10 run so far). Today `Runtime._manifest` builds the topology descriptor as nested dicts, and `topology_graph` reads them back with `str(t.get("id","?"))` fallbacks and INFERS initial Producers from `__initial__` firings. The design (r4:837): one `TopologyManifest` Struct the writer encodes and `Record.topology()` decodes, with `TopologyGraph` that same Struct, and initial Producers become a field instead of an inference.

Because the manifest is emitted (seq-0 `RunStarted.payload.topology`), adding the field changes every record. The vocab proposal below is RATIFIED by the Supervisor (grounds stated); the worker writes it into the vocabulary AND emits it in the SAME card, so the parity gate stays green (a declared-but-unemitted field would fail it).

### Ratified vocabulary proposal (write it into the files as ratified)

- Kind: `PAYLOAD_FIELD_PROPOSED`, id `P-MANIFEST-INITIAL-PRODUCERS`.
- Candidate: an `initial_producers` field on the `substrate.RunStarted` manifest (the `topology` descriptor), a list of the initial Producer kinds (`Topology.initial`), beside `producer_kinds`/`triggers`/`routes`/`views`/`policies`.
- Source: design r4:837 ("Initial Producers, which the manifest omits today and `topology_graph` has to infer from `__initial__` firings, become a field, which is a stated addition to the record").
- Layer: the run record's self-description (the manifest).
- Rationale: the initials are already in the record (the `__initial__` `TriggerFired` frames); surfacing them in the manifest removes the inference and lets the writer and reader share one Struct.
- Ratification: agent-resolved, 2026-12-03. Grounds: project — design r4:837 and stage-10 done-when; SDD — the `PAYLOAD_FIELD_PROPOSED` taxonomy (grammar/PRINCIPLES.md); practice — a self-describing manifest and removing the inference.
- Version: DECLARATION vocabulary 0.6 → 0.7 (an additive successor: `0.7.json` copies `0.6.json` with the manifest schema note gaining `initial_producers`, `0.7-rationale.md`, `current.json` → 0.7). The EMITTED stamp `RunStarted.config.vocab_version` STAYS 0.4 (`constants.VOCAB_VERSION` unchanged): the field is derived and additive — a 0.4 reader still decodes, and the information is already in the `__initial__` firings — so every record differs ONLY by the `initial_producers` field, which is the done-condition. Do NOT bump `VOCAB_VERSION`.

### Implementation

- `Topology` supplies a `TopologyManifest` Struct (one schema). `Runtime._manifest` writes it, with the run's fields AND `initial_producers` (from `Topology.initial`). `Record.topology()` decodes it; `TopologyGraph` becomes that Struct (or is built from it). `topology_graph` reads `initial_producers` instead of inferring `is_initial` from `__initial__` firings — and it stops taking `record: Any` (take `Record | Path | Iterable[dict]` via `Record.of`, the last projection to move; remove its `load_envelopes`).
- Regenerate the golden master's 18 `ci_mode` records (their seq-0 `RunStarted` manifest gains `initial_producers`). Assert, in the regen check, that each regenerated record differs from the committed one ONLY by that field — nothing else moves.

Behaviour-preserving EXCEPT the one field: every record's manifest gains `initial_producers`; everything else — every other frame, the emitted `vocab_version` stamp, the `is_initial` values `topology_graph` returns — is unchanged.

## prerequisites

- 460 (wave A read model complete; `Record.topology()` is the last piece, `topology_graph` the last `record: Any`).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md` and `../sdd-kit-3/grammar/PRINCIPLES.md` (the proposal taxonomy + the eight kinds). Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage10-record/BREAKDOWN-2026-12-03-stage10-record.md`.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — § "Topology manifest" (`:833-839`).
- `process/signals/current.json` (v0.6, the `RunStarted` manifest schema note), `process/signals/0.6.json`, `process/signals/0.6-rationale.md` (the bump PATTERN to copy), `process/signals/proposals.json` (the ratified-proposal format), and the `0.6` `_note` (the declaration-vs-emitted-stamp distinction).
- `src/substrate/kernel/runtime.py` (`_manifest`, `:537-572`), `src/substrate/kernel/topology.py` (`Topology`, `initial`, `producer_kinds`), `src/substrate/projections/graph.py` (`topology_graph` `:124`, the `__initial__` inference `:140`, `TopologyGraph`/`ProducerNode`/`is_initial`), `src/substrate/record/read_model.py` (`Record.topology()` to add).
- `src/substrate/constants.py` (`VOCAB_VERSION`, stays 0.4), the pre-commit `vm-vocab-parity` gate, and `tests/test_golden_master_18_360.py` + the golden-record regeneration path/script.

## signal contract

### Emits
`substrate.RunStarted` — its manifest gains `initial_producers`. Every other emitted frame and the `vocab_version` stamp are unchanged.

### Invariants
- One `TopologyManifest` Struct is written by `Runtime` and decoded by `Record.topology()`; `TopologyGraph` is that Struct; `topology_graph` reads `initial_producers`, not the `__initial__` inference, and takes no `record: Any`.
- The vocab is v0.7 with the ratified `P-MANIFEST-INITIAL-PRODUCERS`; `VOCAB_VERSION` stays 0.4; the parity gate is green.
- Every committed record, regenerated, differs ONLY by the `initial_producers` field.

## artifact contract

### Files modified
- `process/signals/proposals.json` (the ratified proposal), `process/signals/0.7.json` (new), `process/signals/0.7-rationale.md` (new), `process/signals/current.json` (→ 0.7)
- `src/substrate/kernel/topology.py`, `src/substrate/kernel/runtime.py`, `src/substrate/projections/graph.py`, `src/substrate/record/read_model.py`
- the 18 `ci_mode` records under the topology dirs (regenerated); the graph/record tests; `WORKING_AGREEMENT.md` (`TopologyManifest` home)

### Content assertions
- `current.json` is v0.7 and its `RunStarted` manifest note names `initial_producers`; `proposals.json` has `P-MANIFEST-INITIAL-PRODUCERS` ratified; `constants.VOCAB_VERSION` is still 0.4.
- `topology_graph` takes `Record | Path | Iterable[dict]` (no `record: Any`); `graph.py` has no `__initial__`-firing inference of initials.
- `Record.topology()` returns the `TopologyManifest` Struct.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` — passes against the REGENERATED records; a diff check asserts each regenerated record differs from its prior committed form ONLY by `initial_producers`.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0; `.venv/bin/substrate conformance --no-perf` passes; the `vm-vocab-parity` gate green.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test asserts `Record.topology()` returns a `TopologyManifest` whose `initial_producers` equals `Topology.initial`'s kinds, and that `topology_graph`'s `is_initial` values match what the `__initial__`-firing inference gave before (same graph, new source). The golden-master regen diff is shown to be the single field on the seq-0 frame of each record.
- `conformance --no-perf` passes; a replay of a regenerated record is Level-2 clean.

## done criteria

One `TopologyManifest` Struct serves writer and reader; `topology_graph` reads `initial_producers` and takes no `record: Any` (wave A's `record: Any` removal is complete); the vocab is v0.7 with the ratified proposal and `VOCAB_VERSION` still 0.4; every committed record, regenerated, differs ONLY by `initial_producers`; the golden master, conformance, parity gate and both suites green. Stage 10's remaining work is wave C (`SessionRecord.turns()`, the blob caps) and wave D.

## notes

This is the record change — treat the golden-master regen with the care it needs: regenerate, then DIFF each regenerated record against its committed form and confirm the ONLY change is the `initial_producers` field on seq 0. If any other byte moves (a reordered manifest key, a changed `is_initial`, the `vocab_version` stamp), STOP — the Struct is serializing differently or the stamp bumped. The field is DERIVED from `Topology.initial`, which is the same source the `__initial__` firings came from, so `topology_graph`'s graph is unchanged. Write the proposal and the version files the way `0.6` did (additive successor, `0.N.json` + rationale + `current.json`); the vocab bump and the emission are ONE commit so parity holds.

## self-review checklist

- [ ] Vocab v0.7: `P-MANIFEST-INITIAL-PRODUCERS` ratified in `proposals.json`, `0.7.json` + `0.7-rationale.md` + `current.json`; `VOCAB_VERSION` still 0.4; parity gate green.
- [ ] One `TopologyManifest` Struct written by `Runtime`, decoded by `Record.topology()`; `TopologyGraph` is it; `topology_graph` reads `initial_producers`, takes no `record: Any`.
- [ ] 18 records regenerated; a diff check proves each differs from its committed form ONLY by `initial_producers` on seq 0; `is_initial` values unchanged.
- [ ] Golden master (regenerated) + conformance + both suites + mypy + lint green; `TopologyManifest` home recorded.
```

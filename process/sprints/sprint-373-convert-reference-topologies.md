# Sprint 373 — convert the reference topologies (stage 5, group 1)

```yaml
---
id: 373
status: closed
status_note: 2026-11-25. r1_ensemble (ensemble_topology), r2_pipeline (pipeline_topology), r3_codesynth (codesynth_inner/composed) now return frozen Topology declarations; reference/__init__ exports them; no Callable[[TopologyBuilder], None] form remains. Names derived (members answer-<name>, adjudicate, kind-buffer-candidate; r2 parse/transform/escalate/recover, invalid-by-row, failure-reason; r3 write/ast/typecheck/artifact) or enum-pinned where a contract (r3's composed codesynth kind). Events equal the pre-conversion builder's under committed derived-name maps (tests/golden/name_map_{r1,r2,r3}_373.json); three zero-difference all_divergences results in tests/test_reference_declared_373.py (R1 quorum + cancellation, R2 cascade across pause/resume, R3 composed outer+inner). Two decisions graded: (1) declaration.py extended with _wire_kind(t)=getattr(t,"wire_kind",t.__name__), used only in the Trigger/Route subscription-kind derivation, so a Trigger/Route can subscribe to a dotted lifecycle kind (substrate.ProducerEmittedInvalidEvent) that __name__ cannot hold — application Structs lack wire_kind, so 365's behaviour is unchanged (resolve-and-record; events identical, no vocabulary change); needed by every conversion that subscribes to a reserved kind. (2) the old builders frozen verbatim as tests/support/pre373_{r1,r2,r3}.py (the equivalence's old side), and test_typed_topology_365's old-builder import repointed there since r1_ensemble now ships the declaration. Graded by re-run (quiet box 1.31): 24 passed (reference + metering + equivalence + 365), mypy --strict clean 8 files, grep for the builder form empty. Per-card subset gate; the stage-5 single-version gate runs at the stage's close.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [365, 369]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

The first conversions of stage 5, in the order the sequence sets: the three reference topologies, which have the most tests and the least depending on them. Convert `r1_ensemble`, `r2_pipeline` and `r3_codesynth` from builder functions returning `Callable[[api.TopologyBuilder], None]` to frozen `Topology` declarations built from typed parts, with names derived from the code (a Producer from its body, a Trigger as `<what-it-starts>-on-<event>`, a View from its type) or pinned by a closed enum where a name is a contract. Card 365's `reference/r1_ensemble_declared.py` is the worked pattern and r1's target — make the declaration the shipped `r1_ensemble` (the `reference/__init__` export points to it). Rewrite r2 and r3 the same way.

These topologies have no committed `ci_mode` records, so nothing regenerates. The guard is the one card 365 used for r1: each declaration's events equal the old builder's on the real `Runtime`, compared by card 359's `all_divergences` with a committed old→new derived-name map (the only differences allowed are the derived names and `fingerprint.qualname`). Plus `tests/test_reference.py`, `test_metering` and `test_perf`, which exercise them.

Strangler Fig: the `TopologyBuilder` mechanism stays (a `Topology`'s `__call__` drives it), removed at stage 11; `Runtime.run` already accepts a `Topology` because its `__call__` matches the `Callable[[TopologyBuilder], None]` signature. This card replaces each reference topology's builder function with its declaration; it does not touch the builder mechanism.

## prerequisites

- 365 (the typed declaration pieces and the r1 pattern), 369 (a declaration holds no run state, so it is reusable)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Names and references", "The Producer Protocol"
- `src/substrate/reference/r1_ensemble_declared.py` — the worked declaration (card 365); the pattern to follow and r1's target
- `src/substrate/reference/r1_ensemble.py`, `r2_pipeline.py`, `r3_codesynth.py` — the builder functions to convert; `reference/__init__.py` — the exports
- `src/substrate/declaration.py` — Body/Producer/View/Predicate/Trigger/Route/Topology and the derivation rules
- `tests/test_reference.py`, `tests/test_metering.py` — the guards; `tests/test_typed_topology_365.py` — how 365 compared old vs new with a name map
- `process/WORKING_AGREEMENT.md` — gate stack, canonical-home registry, the name-pin rule

## signal contract

### Emits
No new tags. The events are the same; only derived names and `fingerprint.qualname` differ, by the name map.
### Invariants
- Each reference topology is a `Topology` declaration; no author-typed string names its parts.
- The declaration's events equal the old builder's under `all_divergences` with the committed derived-name map; the old builder function is replaced, not kept beside.
- `TopologyBuilder` is untouched (removed at stage 11).

## artifact contract

### Files created or modified
- `src/substrate/reference/r1_ensemble.py` (becomes/points to the declaration), `r2_pipeline.py`, `r3_codesynth.py`, `reference/__init__.py`.
- the committed derived-name maps (one per topology, under `tests/golden/` or beside the test), and `tests/test_reference_declared_373.py` (the old-vs-new equivalence).
### Content assertions
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' src/substrate/reference/r1_ensemble.py r2_pipeline.py r3_codesynth.py` returns nothing — no builder-function form remains.
- Each declaration passes `mypy --strict` with no author-typed string name.
### Command exit codes
- `uv run python -m pytest tests/test_reference.py tests/test_metering.py tests/test_reference_declared_373.py` returns 0.
- `uv run mypy --strict src/substrate/reference/` returns 0.
- The per-card subset above is the gate; the stage-5 single-version gate runs at the stage's close.

## observation contract

`pass_kind: functional`. The real path: each reference topology runs on the real `Runtime` as a declaration.
- For each of r1, r2, r3: run the old builder and the new declaration on `Runtime`; `all_divergences(old, new, name_map)` is `[]`. Show the three zero-difference results and the three name maps.
- `test_reference` and `test_metering` pass on the declarations.
- Rubber Duck Pass: walk one converted topology's events; narrate that the same events fire, only the derived names changed, pinned by the map.

## done criteria

r1_ensemble, r2_pipeline and r3_codesynth are `Topology` declarations exported from `reference/`; each produces the old builder's events under the comparator with its derived-name map; no builder-function form remains among them; the reference tests pass; mypy --strict clean.

## self-review checklist
- [ ] Three declarations; no `Callable[[TopologyBuilder], None]` form left; no author-typed string names.
- [ ] Each old-vs-new equivalence is `[]` under the name map (shown).
- [ ] `test_reference`, `test_metering` pass; mypy --strict clean.
- [ ] `TopologyBuilder` untouched.
```

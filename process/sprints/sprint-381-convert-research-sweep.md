# Sprint 381 — convert research_sweep (stage 5, group 5)

```yaml
---
id: 381
status: closed
status_note: 2026-11-25. research_sweep_topology returns a frozen Topology from primitives (does not compose best_of_n); the four factories return their bodies (seeder/reader/critic/synthesizer), so kinds derive; trigger ids read/critique/synthesize and the findings View pin to a _Vocab enum. Only fingerprint.qualname moved (four lambda→body renames, name_map_research_sweep_381.json); record regenerated scoped, equivalent (all_divergences []). Graded via the venv (not uv): node + equivalence + research_sweep tests 15 passed, mypy clean, no builder form, only research_sweep's record changed, declaration.py untouched. Committed with the group-5 remainder.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Convert `research_sweep_topology` (`src/substrate/topologies/applications/research_sweep.py`, builder form) to a frozen `Topology` built from typed parts, names derived from the code or enum-pinned where a contract. It authors from primitives (it does NOT call `best_of_n_correction`), so it is an independent conversion. The pattern is cards 373, 375–379. It has a committed `ci_mode` record: compare the converted run against the old committed record with a committed old→new derived-name map (`all_divergences == []`, only derived names and `fingerprint.qualname` differing), then regenerate the record scoped so no other record changes.

Do NOT modify `src/substrate/declaration.py`; if a form is missing, STOP and report it.

## prerequisites

- 373 (the conversion pattern)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Names and references"
- `src/substrate/topologies/applications/best_of_n_verified.py` (card 380) and `src/substrate/topologies/code_review/__init__.py` (card 379) — the converted patterns
- `src/substrate/topologies/applications/research_sweep.py` — the builder to convert
- `src/substrate/declaration.py` (read, do not modify); `src/substrate/topologies/bundled.py` — the scoped record regen (as card 363 did)
- `tests/test_golden_master_18_360.py` and research_sweep's own tests (grep); `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. Only derived names and `fingerprint.qualname` change, by the map.
### Invariants
- `research_sweep_topology` returns a `Topology`; no author-typed string names a part; no builder-function form remains.
- The record regenerates only after its name-mapped comparison is `[]`; no other record changes.
- `declaration.py` untouched.

## artifact contract

### Files created or modified
- `src/substrate/topologies/applications/research_sweep.py`; the regenerated `research_sweep/records/ci_mode.record`; `tests/golden/name_map_research_sweep_381.json`; `tests/test_research_sweep_declared_381.py`.
### Content assertions
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' src/substrate/topologies/applications/research_sweep.py` returns nothing.
- Among records, only `research_sweep` changes.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_research_sweep_declared_381.py` returns 0 (through the venv, not uv).
- `.venv/bin/mypy --strict src/substrate/topologies/applications/research_sweep.py` returns 0.

## observation contract

`pass_kind: functional`.
- The converted run vs the old committed record under `all_divergences` with its name map is `[]`. Show it and the map.
- The record regenerates; the golden master passes; only this record dir changed.
- Rubber Duck Pass: the same events fire; only derived names moved.

## done criteria

`research_sweep_topology` is a `Topology`; its record regenerates equivalent and passes the golden master; no builder-function form remains; the subset gate passes; `declaration.py` untouched.

## self-review checklist
- [ ] Declaration; no builder-function form; no author-typed string names.
- [ ] Equivalence `[]` (shown); only this record changed.
- [ ] Golden master passes; mypy --strict clean; `declaration.py` untouched.
```

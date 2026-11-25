# Sprint 376 — convert pair_coding (stage 5, group 3)

```yaml
---
id: 376
status: closed
status_note: 2026-11-25. pair_coding_topology returns a frozen Topology; producers driver/navigator derive from their bodies, triggers navigator-on-code-chunk/driver-on-suggestion, route suggestions-on-suggestion; View (code) and Slot (suggestions) pin to a _Vocab enum. The navigator input rebuilds the payload via msgspec.to_builtins for a byte-identical input_sha256. declaration.py untouched. 33-frame record regenerated equivalent under tests/golden/name_map_pair_coding_376.json (all_divergences []). Graded by re-run: node + equivalence + wizard 38 passed, mypy --strict clean, no builder form. Committed with stage-5 group 3.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Stage 5, group 3 (independent topologies, converted in parallel). Convert `pair_coding_topology` (`src/substrate/topologies/pair_coding/__init__.py`), which returns `Callable[[api.TopologyBuilder], None]`, to a frozen `Topology` declaration from typed parts, names derived from the code or enum-pinned where a contract. The pattern is cards 373 and 374. `pair_coding` has a committed `ci_mode` record: compare the converted run against the old committed record with a committed old→new derived-name map (card 359's `all_divergences` == `[]`, only derived names and `fingerprint.qualname` differing), then regenerate that record, scoped so no other record changes.

Do NOT modify `src/substrate/declaration.py`. If this topology needs a form the types do not express, STOP and report it — the Supervisor adds the form once, shared across the parallel conversions.

## prerequisites

- 373 (the conversion pattern and `declaration._wire_kind`)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Names and references"
- `src/substrate/reference/r1_ensemble.py`, `src/substrate/topologies/conversation.py` — the converted pattern; `tests/test_reference_declared_373.py` — the old-vs-new comparison method
- `src/substrate/topologies/pair_coding/__init__.py` — the builder to convert
- `src/substrate/declaration.py` — the forms (read, do not modify); `src/substrate/topologies/bundled.py` — the scoped record regen
- `tests/test_golden_master_18_360.py`, `tests/test_all_wizard_templates_232b.py` — guards; `process/WORKING_AGREEMENT.md` — gate stack, name-pin rule

## signal contract

### Emits
No new tags. Only derived names and `fingerprint.qualname` change, by the map.
### Invariants
- `pair_coding_topology` returns a `Topology`; no author-typed string names a part; no `Callable[[TopologyBuilder], None]` form remains.
- The record is regenerated only after its name-mapped comparison is `[]`; no other record changes.
- `declaration.py` is untouched.

## artifact contract

### Files created or modified
- `src/substrate/topologies/pair_coding/__init__.py`; the regenerated `pair_coding/records/ci_mode.record`; `tests/golden/name_map_pair_coding_376.json`; `tests/test_pair_coding_declared_376.py`.
### Content assertions
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' src/substrate/topologies/pair_coding/__init__.py` returns nothing.
- Among records, only `pair_coding/records/ci_mode.record` changes.
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py tests/test_pair_coding_declared_376.py tests/test_all_wizard_templates_232b.py` returns 0.
- `uv run mypy --strict src/substrate/topologies/pair_coding/` returns 0.

## observation contract

`pass_kind: functional`.
- The converted run vs the old committed record under `all_divergences` with its name map is `[]`. Show it and the map.
- The record regenerates; the golden master passes; only this record dir changed.
- Rubber Duck Pass: the same events fire; only derived names moved, pinned by the map.

## done criteria

`pair_coding_topology` is a `Topology` declaration; its record regenerates equivalent and passes the golden master; no builder-function form remains; the subset gate passes; `declaration.py` untouched.

## self-review checklist
- [ ] Declaration; no builder-function form; no author-typed string names.
- [ ] Old-vs-new equivalence `[]` (shown); only this record changed.
- [ ] Golden master passes; mypy --strict clean; `declaration.py` untouched.
```

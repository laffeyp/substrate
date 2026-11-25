# Sprint 375 — convert adversarial_pair (stage 5, group 3)

```yaml
---
id: 375
status: closed
status_note: 2026-11-25. adversarial_pair_topology returns a frozen Topology; producers write/find derive from their bodies, triggers find-on-artifact/write-on-challenge, route challenge-on-challenge, view kind-buffer-artifact; the staged slot pins to a _Vocab enum (challenge). declaration.py untouched (no new form needed). 39-frame record regenerated equivalent under tests/golden/name_map_adversarial_pair_375.json (all_divergences []). Graded by re-run: node + two equivalences 3 passed, mypy --strict clean, no builder form. Committed with stage-5 group 3.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Stage 5, group 3 (the independent topologies, converted in parallel). Convert `adversarial_pair_topology` (`src/substrate/topologies/adversarial_pair/__init__.py`), which returns `Callable[[api.TopologyBuilder], None]` today, to a frozen `Topology` declaration built from typed parts, names derived from the code or pinned by a closed enum where a name is a contract. The pattern is cards 373 and 374 (`reference/r1_ensemble.py`, `topologies/conversation.py`). `adversarial_pair` has a committed `ci_mode` record: compare the converted run against the old committed record with a committed old→new derived-name map (card 359's `all_divergences` == `[]`, only derived names and `fingerprint.qualname` differing), then regenerate that record, scoped so no other record changes.

Do NOT modify `src/substrate/declaration.py`. If this topology needs a declaration form the types do not express, STOP and report it — the Supervisor adds the form once, shared across the parallel conversions.

## prerequisites

- 373 (the conversion pattern and `declaration._wire_kind`)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Names and references"
- `src/substrate/reference/r1_ensemble.py`, `src/substrate/topologies/conversation.py` — the converted pattern; `tests/test_reference_declared_373.py` — the old-vs-new comparison method
- `src/substrate/topologies/adversarial_pair/__init__.py` — the builder to convert
- `src/substrate/declaration.py` — the declaration forms (read, do not modify); `src/substrate/topologies/bundled.py` — the scoped ci_mode record regen (as card 363 did)
- `tests/test_golden_master_18_360.py`, `tests/test_realmodel_demos.py` — guards; `process/WORKING_AGREEMENT.md` — gate stack, name-pin rule

## signal contract

### Emits
No new tags. Only derived names and `fingerprint.qualname` change, by the map.
### Invariants
- `adversarial_pair_topology` returns a `Topology`; no author-typed string names a part; no `Callable[[TopologyBuilder], None]` form remains.
- The record is regenerated only after its name-mapped comparison is `[]`; no other record changes.
- `declaration.py` is untouched.

## artifact contract

### Files created or modified
- `src/substrate/topologies/adversarial_pair/__init__.py`; the regenerated `adversarial_pair/records/ci_mode.record`; the committed `tests/golden/name_map_adversarial_pair_375.json`; `tests/test_adversarial_pair_declared_375.py` (the old-vs-new equivalence).
### Content assertions
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' src/substrate/topologies/adversarial_pair/__init__.py` returns nothing.
- Among records, only `adversarial_pair/records/ci_mode.record` changes (`git status`).
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py tests/test_adversarial_pair_declared_375.py` returns 0.
- `uv run mypy --strict src/substrate/topologies/adversarial_pair/` returns 0.

## observation contract

`pass_kind: functional`. The real path: adversarial_pair runs on the real `Runtime` as a declaration.
- The converted run vs the old committed record under `all_divergences` with its name map is `[]`. Show it and the map.
- The record regenerates; the golden master passes on it; only this record dir changed.
- Rubber Duck Pass: the same events fire; narrate that only the derived names moved, pinned by the map.

## done criteria

`adversarial_pair_topology` is a `Topology` declaration; its record is regenerated equivalent under the comparator and passes the golden master; no builder-function form remains; the subset gate passes; `declaration.py` untouched.

## self-review checklist
- [ ] Declaration; no builder-function form; no author-typed string names.
- [ ] Old-vs-new equivalence `[]` (shown); only this record changed.
- [ ] Golden master passes; mypy --strict clean; `declaration.py` untouched.
```

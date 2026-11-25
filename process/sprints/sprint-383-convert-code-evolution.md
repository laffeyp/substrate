# Sprint 383 — convert code_evolution (stage 5, group 5)

```yaml
---
id: 383
status: closed
status_note: 2026-11-25. code_evolution_topology returns a frozen Topology from primitives (owns its Spawn/Genome/Fitness vocabulary; does not compose best_of_n). Four Producers derive seed/mutate/evaluate/breed, two Views kind_buffer, three Triggers mutate-on-spawn/evaluate-on-genome/breed-on-fitness; _ast_cost/_decide/ci_responders kept verbatim. No ci_mode record — the guard is the no-record equivalence (pre383_code_evolution.py), name_map has 4 kinds/3 trigger ids/2 views/4 qualnames, all_divergences [] at n=1. Finding (recorded): at n>=2 the two evaluator subprocess gates race, so Fitness emission order is nondeterministic in BOTH the old builder and the new declaration — a runtime property of the real-subprocess gate (run-and-observe, not replay-deterministic), not a conversion artifact; n>=2 would need an order-robust comparator. Graded via the venv: equivalence + code_evolution tests + golden master 28 passed, mypy clean, no builder form, no record changed, declaration.py untouched. Committed with the group-5 remainder.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373, 380]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Convert `code_evolution_topology` (`src/substrate/topologies/code_evolution/__init__.py`, builder form, 387 lines) to a frozen `Topology` from typed parts, names derived or enum-pinned where a contract. The pattern is cards 373, 379, 380. code_evolution uses the best_of_n contract Structs; if it composes the correction loop, compose `best_of_n_fragment` (card 380); if it authors from primitives, convert directly.

code_evolution has NO committed `ci_mode` record. Nothing regenerates; the guard is the no-record old-vs-new method (cards 373 r2/r3): the declaration's events equal the old builder's under `all_divergences` with a committed derived-name map, the old builder frozen as a snapshot — plus code_evolution's own tests.

Do NOT modify `src/substrate/declaration.py`; if a form is missing, STOP and report it.

## prerequisites

- 373 (the conversion pattern); 380 (best_of_n_fragment, if composed)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Names and references"
- `src/substrate/topologies/applications/best_of_n_verified.py` (card 380) and `tests/test_reference_declared_373.py` (the no-record method)
- `src/substrate/topologies/code_evolution/__init__.py` — the builder to convert; `best_of_n/__init__.py` and `best_of_n/contracts.py` if composed
- `src/substrate/declaration.py` (read, do not modify)
- `tests/test_golden_master_18_360.py` and code_evolution's own tests (grep); `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. Only derived names and `fingerprint.qualname` change, by the map.
### Invariants
- `code_evolution_topology` returns a `Topology`; no author-typed string names a part; no builder-function form remains.
- No committed record changes; the 18 golden-master records stay byte-identical.
- `declaration.py` untouched.

## artifact contract

### Files created or modified
- `src/substrate/topologies/code_evolution/__init__.py`; `tests/golden/name_map_code_evolution_383.json`; `tests/support/pre383_code_evolution.py`; `tests/test_code_evolution_declared_383.py`.
### Content assertions
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' src/substrate/topologies/code_evolution/__init__.py` returns nothing.
- No file under `records/` changes (`git status`).
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_code_evolution_declared_383.py <code_evolution's own tests>` returns 0 (venv, not uv).
- `.venv/bin/mypy --strict src/substrate/topologies/code_evolution/` returns 0.

## observation contract

`pass_kind: functional`.
- The converted run vs the frozen old builder under `all_divergences` with its name map is `[]`. Show it and the map.
- The 18 golden-master records are byte-unchanged; no record dir changed.
- Rubber Duck Pass: the same events fire; only derived names moved.

## done criteria

`code_evolution_topology` is a `Topology`; its events equal the old builder's under the comparator; no builder-function form remains; no record changed; the subset gate passes; `declaration.py` untouched.

## self-review checklist
- [ ] Declaration; no builder-function form; no author-typed string names.
- [ ] Old-vs-new equivalence `[]` (shown); no record changed.
- [ ] Golden master byte-unchanged; mypy --strict clean; `declaration.py` untouched.
```

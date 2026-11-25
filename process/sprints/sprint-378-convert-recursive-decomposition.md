# Sprint 378 — convert recursive_decomposition (stage 5, group 3)

```yaml
---
id: 378
status: closed
status_note: 2026-11-25. recursive_decomposition_topology returns a frozen Topology; the three factories return the body directly; producers planner/solver/budget_guard and triggers spawn-solver/depth-budget pin to a _Vocab StrEnum (a test and the record name them). The recursion is preserved: one Trigger(on=SubtaskProposed, start=solver) whose solver re-emits SubtaskProposed matches at the next depth. Record regenerated equivalent under tests/golden/name_map_recursive_decomposition_378.json (all_divergences [], the recursive child spawns included — depths [1,1,2,2,2,2]). declaration.py untouched. Graded by re-run: node + equivalence + topology test 7 passed, mypy --strict clean, no builder form. Committed with stage-5 group 3.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Stage 5, group 3 (independent topologies, converted in parallel). Convert `recursive_decomposition_topology` (`src/substrate/topologies/recursive_decomposition/__init__.py`), which returns `Callable[[api.TopologyBuilder], None]`, to a frozen `Topology` declaration from typed parts, names derived or enum-pinned where a contract. The pattern is cards 373 and 374. This topology spawns child Producers recursively; preserve how a parent spawns a child (the Trigger's started Producer and input), so the recursion's events are byte-identical.

`recursive_decomposition` has a committed `ci_mode` record: compare the converted run against the old committed record with a committed old→new derived-name map (`all_divergences` == `[]`, only derived names and `fingerprint.qualname` differing), then regenerate, scoped so no other record changes.

Do NOT modify `src/substrate/declaration.py`. If this topology needs a form the types do not express — recursion or child-spawning may need one — STOP and report it; the Supervisor adds the form once.

## prerequisites

- 373 (the conversion pattern and `declaration._wire_kind`)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Names and references"
- `src/substrate/reference/r1_ensemble.py`, `src/substrate/topologies/conversation.py` — the pattern
- `src/substrate/topologies/recursive_decomposition/__init__.py` — the builder to convert
- `src/substrate/declaration.py` — the forms (read, do not modify); `src/substrate/topologies/bundled.py` — the scoped regen
- `tests/test_golden_master_18_360.py`, `tests/test_recursive_decomposition_topology.py` — guards; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. Only derived names and `fingerprint.qualname` change, by the map.
### Invariants
- `recursive_decomposition_topology` returns a `Topology`; no author-typed string names a part; no `Callable[[TopologyBuilder], None]` form remains.
- The recursion's parent→child spawning produces the same events; the record regenerates only after its name-mapped comparison is `[]`; no other record changes.
- `declaration.py` is untouched.

## artifact contract

### Files created or modified
- `src/substrate/topologies/recursive_decomposition/__init__.py`; the regenerated `recursive_decomposition/records/ci_mode.record`; `tests/golden/name_map_recursive_decomposition_378.json`; `tests/test_recursive_decomposition_declared_378.py`.
### Content assertions
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' src/substrate/topologies/recursive_decomposition/__init__.py` returns nothing.
- Among records, only `recursive_decomposition/records/ci_mode.record` changes.
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py tests/test_recursive_decomposition_declared_378.py tests/test_recursive_decomposition_topology.py` returns 0.
- `uv run mypy --strict src/substrate/topologies/recursive_decomposition/` returns 0.

## observation contract

`pass_kind: functional`.
- The converted run vs the old committed record under `all_divergences` with its name map is `[]`, including the recursive child spawns. Show it and the map.
- The record regenerates; the golden master passes; only this record dir changed.
- Rubber Duck Pass: the same events fire, recursion included; only derived names moved.

## done criteria

`recursive_decomposition_topology` is a `Topology` declaration; its record regenerates equivalent (recursion included) and passes the golden master; no builder-function form remains; the subset gate passes; `declaration.py` untouched.

## self-review checklist
- [ ] Declaration; no builder-function form; no author-typed string names.
- [ ] Recursive spawns preserved; equivalence `[]` (shown); only this record changed.
- [ ] Golden master passes; mypy --strict clean; `declaration.py` untouched.
```

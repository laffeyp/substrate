# Sprint 377 — convert game_of_life (stage 5, group 3)

```yaml
---
id: 377
status: closed
status_note: 2026-11-25. game_of_life_topology returns a frozen Topology; producers world/cell derive from their bodies, triggers cell-on-cell-tick/world-on-cell-next, two Views pin to a _Vocab enum (gens/nexts). game_of_life_glider is records-only running the same engine (bundled.py: game_of_life_topology(initial=glider(), generations=4)), so BOTH records went stale — both regenerated, each equivalent under its name map (all_divergences []; 264 and 1002 frames). declaration.py untouched. Graded by re-run: both nodes + equivalence 5 passed, mypy --strict clean, no builder form. Committed with stage-5 group 3.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Stage 5, group 3 (independent topologies, converted in parallel). Convert `game_of_life_topology` (`src/substrate/topologies/game_of_life/__init__.py`), which returns `Callable[[api.TopologyBuilder], None]`, to a frozen `Topology` declaration from typed parts, names derived or enum-pinned where a contract. The pattern is cards 373 and 374.

`game_of_life` has a committed `ci_mode` record. **`game_of_life_glider` is a records-only variant that runs the same engine** (as `natural_conversation_bare` did for conversation in card 374), so its committed record also goes stale when the engine converts — check it and regenerate BOTH if the glider record runs through this engine. For each record, compare the converted run against the old committed record with a committed old→new derived-name map (`all_divergences` == `[]`, only derived names and `fingerprint.qualname` differing), then regenerate, scoped so no other record changes.

Do NOT modify `src/substrate/declaration.py`. If this topology needs a form the types do not express, STOP and report it — the Supervisor adds the form once.

## prerequisites

- 373 (the conversion pattern and `declaration._wire_kind`)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Names and references"
- `src/substrate/reference/r1_ensemble.py`, `src/substrate/topologies/conversation.py` and `natural_conversation/__init__.py` (the bare-variant handling) — the pattern
- `src/substrate/topologies/game_of_life/__init__.py`; `src/substrate/topologies/game_of_life_glider/` (the records-only variant)
- `src/substrate/declaration.py` — the forms (read, do not modify); `src/substrate/topologies/bundled.py` — the scoped regen and how the glider variant is produced
- `tests/test_golden_master_18_360.py`, `tests/test_tool_count_args_097.py` — guards; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. Only derived names and `fingerprint.qualname` change, by the maps.
### Invariants
- `game_of_life_topology` returns a `Topology`; no author-typed string names a part; no `Callable[[TopologyBuilder], None]` form remains.
- Each affected record (game_of_life, and game_of_life_glider if it runs this engine) regenerates only after its name-mapped comparison is `[]`; no other record changes.
- `declaration.py` is untouched.

## artifact contract

### Files created or modified
- `src/substrate/topologies/game_of_life/__init__.py`; the regenerated `game_of_life/records/ci_mode.record` (and `game_of_life_glider/records/ci_mode.record` if affected); the committed name map(s) `tests/golden/name_map_game_of_life*_377.json`; `tests/test_game_of_life_declared_377.py`.
### Content assertions
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' src/substrate/topologies/game_of_life/__init__.py` returns nothing.
- Among records, only `game_of_life` (and `game_of_life_glider` if it shares the engine) change.
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py tests/test_game_of_life_declared_377.py` returns 0.
- `uv run mypy --strict src/substrate/topologies/game_of_life/` returns 0.

## observation contract

`pass_kind: functional`.
- For each affected record: the converted run vs the old committed record under `all_divergences` with its name map is `[]`. Show the result(s) and map(s).
- The record(s) regenerate; the golden master passes; only the affected record dir(s) changed.
- Rubber Duck Pass: the same events fire; only derived names moved.

## done criteria

`game_of_life_topology` is a `Topology` declaration; the game_of_life record (and the glider's, if it shares the engine) regenerate equivalent and pass the golden master; no builder-function form remains; the subset gate passes; `declaration.py` untouched.

## self-review checklist
- [ ] Declaration; no builder-function form; no author-typed string names.
- [ ] Glider variant checked; every affected record's equivalence `[]` (shown); only those records changed.
- [ ] Golden master passes; mypy --strict clean; `declaration.py` untouched.
```

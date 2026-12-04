# Sprint 492 — convert the last declaration-behaviour tests off the builder (stage 11, wave B, removal R5)

```yaml
---
id: 492
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [464, 468]
plan: stage-11 wave B removal
---
```

## scope

Four tests build a topology on a `TopologyBuilder` and assert DECLARATION behaviour (they are not builder-API tests). Convert each to a `Topology` + `to_registration()`/`Runtime.run`, keeping every assertion.

- `tests/test_declaration_state_shared_388.py`: `b = TopologyBuilder(); reg = b.build()` feeds `test_state_body_is_shared_across_firings_within_one_run` and `test_state_body_is_fresh_across_runs`. Build the topology as a `Topology` with a `state=` Producer; read `to_registration()` and run it; the shared/fresh-state assertions are unchanged.
- `tests/test_session_topology_refuses_all_completed.py`: `_open_scaffold()` returns a `TopologyBuilder`; the tests assert `all_completed` termination is refused (directly, inside `any_of`, nested, inside `all_of`). The refusal now lives in the `Topology` constructor/`to_registration()`; rebuild `_open_scaffold` to construct a `Topology` (or call `to_registration()`) and assert the same refusal (same error).
- `tests/test_solve_and_grade_topology.py`: `test_solve_and_grade_topology_builds` does `b = TopologyBuilder(); topo(b)`. Read `topo.to_registration()` instead; the kinds/shape assertions are unchanged. (The oracle tests in this file don't use the builder — leave them.)
- `tests/test_typed_topology_365.py`: only `test_route_slot_and_external_translate_and_run` builds via `b = TopologyBuilder(); reg = b.build()` (`:211`). Convert it to `topology.to_registration()`/run the `Topology` directly; the Route/Slot/external translate-and-run assertions are unchanged. Leave the other tests (frozen-fields, runs-twice, mypy-negatives, constructor-refuses) as they are — they already use the declaration; just drop the now-unused `from substrate.kernel.topology import TopologyBuilder` import.

Behaviour-preserving: these back NO committed record; the assertions (shared/fresh state, the all_completed refusals, the solve/grade kinds, the Route/Slot/external run) are unchanged — only the construction/inspection path moves to the declaration.

## prerequisites
- 464 (`to_registration()`), 468 (the mapping).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); the 4 test files IN FULL; `src/substrate/declaration.py` (`Topology`/`Producer` with `state=`/`Trigger`/`Route`/`Slot`/`external`/`to_registration`, and the `all_completed`-refusal in `__post_init__`/`to_registration`); `tests/test_runtime.py` + `tests/test_routes.py` as converted models.

## signal contract
### Emits
No new tag; no committed record changes.
### Invariants
- None of the 4 files names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with the same assertions.

## artifact contract
### Files modified
- `tests/test_declaration_state_shared_388.py`, `tests/test_session_topology_refuses_all_completed.py`, `tests/test_solve_and_grade_topology.py`, `tests/test_typed_topology_365.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.build(' <the 4 files>` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest <the 4 files> -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions; a per-file run passes; the asserted VALUES are unchanged.

## done criteria
The 4 files build `Topology` values (or read `to_registration()`), name no `TopologyBuilder`, pass unchanged; suite + mypy + lint green.

## notes
Behaviour-preserving CONVERSION (these assert declaration behaviour). The `all_completed` refusal: confirm it fires from `Topology(...)`/`to_registration()` with the same error the builder gave. If any assertion checks a builder-only input path the declaration cannot reach, STOP and report. Touch only these 4 files. Parallel workers edit other test files — grade each card on its own files.

## self-review checklist
- [ ] The 4 files build `Topology`/read `to_registration()`; grep clean; the TopologyBuilder import dropped from 365.
- [ ] Every test passes with the same assertions (shared/fresh state, all_completed refusals, solve/grade kinds, Route/Slot/external).
- [ ] Suite + mypy + lint green.
```

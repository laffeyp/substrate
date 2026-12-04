# Sprint 494 — retire the builder-API tests, keep their behaviour checks (stage 11, wave B, removal R5a)

```yaml
---
id: 494
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [464]
plan: stage-11 wave B removal; design r4:189 (Remove Dead Code)
---
```

## scope

Two test files assert the `TopologyBuilder`'s OWN API — behaviour that only the builder has and that the `Topology` declaration does not and cannot reproduce. Those assertions retire with the builder (design r4:189). Keep every assertion that is about the declaration or the runtime, not the builder's API.

- `tests/test_api_sugar.py`:
  - KEEP (no builder): `test_responder_is_on_api_and_is_structural`, `test_producer_factory_alias_is_public` — public-API-surface checks.
  - CONVERT: `test_start_sugar_runs_and_produces_the_events` and `test_start_sugar_records_the_real_producer_in_the_manifest` — the `start=` sugar maps to `Producer(body)`; build a `Topology` and keep the run/manifest assertions.
  - RETIRE (builder-only API): `test_producer_kind_rejects_both_start_and_factory`, `test_producer_kind_rejects_neither_start_nor_factory` (the builder's exactly-one-of validation; `Producer(body)` has a single body, so the state cannot exist), and the three `b.instrument()` tests (`test_instrument_wires_producer_trigger_and_route`, `test_instrument_observation_only_has_no_route`, `test_instrument_stage_route_is_scoped_to_its_own_producer`) — `instrument` is a builder helper; its declaration equivalent (a Fragment-returning helper) is exercised where it is used, not here.
  - The file may keep its name if any test survives; it must name no `TopologyBuilder` after.
- `tests/test_termination_set_once_453.py`:
  - KEEP (behaviour): `test_daemon_shaped_session_records_pause_await_input`, `test_config_termination_is_the_one_set`.
  - RETIRE (builder-only guard): `test_second_run_scoped_termination_raises` and `test_non_run_scope_still_raises` — they assert `b.termination(...)` called twice (or with `scope="producer"`) raises. The declaration has a single `Topology.termination` field that cannot be set twice, so the guard has no declaration analog; the bug it guarded cannot occur.
  - The file must name no `TopologyBuilder` after.

Behaviour-preserving for the kept/converted tests. The retired tests guarded builder-input states the declaration makes unrepresentable — a sanctioned Remove Dead Code, recorded.

## prerequisites
- 464 (`Topology`/`Producer` is the authoring surface).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `tests/test_api_sugar.py`, `tests/test_termination_set_once_453.py` IN FULL; `src/substrate/declaration.py` (`Producer` single `body`; `Topology.termination` single field; whether a declaration `instrument` helper exists); `tests/test_runtime.py` as a converted model.

## signal contract
### Emits
No new tag; no committed record changes.
### Invariants
- Neither file names `TopologyBuilder`; the kept/converted tests pass; the builder-API-only tests are removed.

## artifact contract
### Files modified
- `tests/test_api_sugar.py`, `tests/test_termination_set_once_453.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.build(\|b\.instrument(\|b\.termination(' tests/test_api_sugar.py tests/test_termination_set_once_453.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_api_sugar.py tests/test_termination_set_once_453.py -q` 0, the surviving tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- The kept API-surface + behaviour tests pass (Responder/ProducerFactory on `api`; the `start=` sugar runs and the manifest names the real producer; the daemon pause-await-input; the config termination). The retired builder-only tests are gone. A per-file run shows the survivors passing.

## done criteria
Neither file names `TopologyBuilder`; the builder-API-only tests retired; the kept API/behaviour tests pass; suite + mypy + lint green.

## notes
The test: does the assertion describe the BUILDER's API (how `producer_kind`/`instrument`/`termination` behave when called) or the DECLARATION/runtime? Builder-API → retire. Declaration/runtime → keep/convert. If `instrument`'s declaration equivalent has NO test anywhere after this, FLAG it (its coverage may need a home). Touch only these two files. Parallel workers edit other test files — grade each card on its own files.

## self-review checklist
- [ ] Both files name no `TopologyBuilder`; builder-API-only tests removed; API/behaviour tests kept/converted and passing.
- [ ] `start=` sugar tests converted to `Topology` with run/manifest assertions unchanged.
- [ ] Suite + mypy + lint green; any orphaned `instrument` coverage flagged.
```

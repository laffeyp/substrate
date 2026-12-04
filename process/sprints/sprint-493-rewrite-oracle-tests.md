# Sprint 493 — rewrite the builder-oracle tests to keep the declaration checks (stage 11, wave B, removal R5b)

```yaml
---
id: 493
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [464, 465]
plan: stage-11 wave B removal
---
```

## scope

Two tests built in this stage prove `Topology.to_registration()` matches the builder path, using a `TopologyBuilder` as the oracle. That equivalence was the one-time proof the driver flip (464) and the ci_session conversion (465) were correct; it is now spent (the flip is committed and golden-master-guarded). Drop the builder-oracle; KEEP the ongoing declaration checks.

- `tests/test_to_registration_464.py`: the `_via_builder(topo)` helper does `b = TopologyBuilder(); topo(b); return b.build()`. REMOVE it and the test that compares `to_registration()` to it (`test_bundled_topology_registration_equal`, and the builder side of `test_embedded_registration_equal_with_export_map`). KEEP, re-pointed to `to_registration()` standalone: `test_bundled_set_is_the_eighteen` (all 18 bundled are `Topology`), `test_stateful_factory_hands_back_one_body_per_run` (a `state=` Producer's factory returns the same body across firings, fresh per run — assert on the `Registration` from `to_registration()`), and an embedded check that `to_registration()` carries the export map (without the builder comparison).
- `tests/test_ci_session_declaration_465.py`: the `b.producer_kind/trigger/build` helper and `test_registration_equals_the_builder_function_path` are the oracle — REMOVE them. KEEP: `test_ci_session_topology_is_a_declaration`, `test_driver_stepper_pieces_are_declared`, `test_returned_trigger_behaves_as_the_raw_form_on_returned_and_park` (these assert the declaration's shape and the trigger behaviour, not the builder equivalence).
- Neither file names `TopologyBuilder` after.

Behaviour-preserving for the kept checks: they assert the declaration's registration/behaviour, unchanged; only the builder-comparison tests + helpers go. These back NO committed record.

## prerequisites
- 464 (`to_registration()`), 465 (ci_session is a `Topology`).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `tests/test_to_registration_464.py`, `tests/test_ci_session_declaration_465.py` IN FULL; `src/substrate/declaration.py` (`Topology.to_registration`, the `Registration` shape); `src/substrate/topologies/bundled.py` (the 18 bundled topologies, all `Topology`).

## signal contract
### Emits
No new tag; no committed record changes.
### Invariants
- Neither file names `TopologyBuilder`; the builder-oracle helpers and comparison tests are gone; the declaration checks (18-are-Topology, stateful factory, embedded export map, ci_session is-a-declaration + pieces + trigger behaviour) remain and pass.

## artifact contract
### Files modified
- `tests/test_to_registration_464.py`, `tests/test_ci_session_declaration_465.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.build(' tests/test_to_registration_464.py tests/test_ci_session_declaration_465.py` returns nothing.
- `test_bundled_set_is_the_eighteen` (or its renamed equivalent) still asserts 18 `Topology` instances.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_to_registration_464.py tests/test_ci_session_declaration_465.py -q` 0, the kept tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- The kept tests pass and assert the declaration's registration/behaviour (18-are-Topology; the stateful one-body-per-run; the embedded export map; ci_session is-a-declaration + driver-stepper pieces + returned-trigger behaviour). A per-file run shows them passing; the removed tests are the builder-equivalence ones only.

## done criteria
Neither file names `TopologyBuilder`; the builder-oracle comparison + helpers removed; every kept declaration check passes; suite + mypy + lint green.

## notes
Keep the ONGOING declaration checks (they guard real behaviour the golden master does not — e.g. all-18-are-Topology, the stateful one-body-per-run invariant, the returned-trigger behaviour). Remove only the builder==declaration EQUIVALENCE (the spent one-time proof) and its `TopologyBuilder` helper. If a kept check needs the builder to express, STOP and report. Touch only these two files. Parallel workers edit other test files — grade each card on its own files.

## self-review checklist
- [ ] Both files name no `TopologyBuilder`; the oracle helpers + comparison tests removed.
- [ ] The kept declaration checks (18-are-Topology, stateful factory, embedded export map, ci_session shape/pieces/trigger) pass unchanged.
- [ ] Suite + mypy + lint green.
```

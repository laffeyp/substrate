# Sprint 451 — remove the retired solver topology (stage 9, composition, card 3)

```yaml
---
id: 451
status: pending
phase: substrate-refactor-composition (sequence stage 9 — composition)
pass_kind: architecture
depends_on: [450]
plan: SEQUENCE stage 9 ("the retired solver topology ... goes"); design r4:703, r4:873
---
```

## scope

Delete the retired solver topology the design marks for removal. It is `swebench_solver_topology_with_test_selection` in `swebench_solver/assemble.py:461` — "deprecated as of 2026-08-11" (its own message, `:508`), the ~270-line block (design r4:873) that with `coding_flow` retyped `best_of_n_correction` before the Fragment existed (r4:703). The active topology, `swebench_repair_topology` (`:329`), is KEPT — it already composes `best_of_n_fragment` (card 380) and uses the `Ctx`-based `_round_applied_decl` (`:113`). The retired block uses the raw-`TriggerContext` helpers `_round_verdicts` (`:188`), `_round_applied` (`:192`), `_select_exec_factory` (`:196`), `_selector_factory` (`:240`), `_outcome_factory` (`:292`), `_outcome_input` (`:318`), and the fan-in at `:671` (the `len(_round_verdicts(ctx, round)) >= n` card 449/450 left for this removal).

- Delete `swebench_solver_topology_with_test_selection` and every helper used ONLY by it (the raw-`TriggerContext` ones above, and anything they alone reach). Confirm by grep that each deleted helper has no remaining caller in `assemble.py` or elsewhere; a helper the active topology also uses STAYS.
- Its callers get updated in the same change (design r4:873: "A change updates its callers in the same commit, so none of these has a purpose"): `scripts/solve_instance.py` (`:30`, `:103`) and `scripts/flask_solve.py` (`:117`) import and call it. Read each and the `_deprecated/README.md` note; migrate each to `swebench_repair_topology` if it is the intended successor, or remove the script if it is dead. The assay references (`swebench_suite.py:293,331`, `swebench_matrix.py:239,292`) are mostly comments about the retired opt-in — update the prose and remove any live opt-in branch that built the deleted topology.
- Grep for placeholder terminations (a termination that always- or never-matches as a stub, not a real policy) reachable from the retired block; remove any that die with it. Do NOT touch a real `any_of`/`threshold_count`/`quiescence` policy.

Behaviour-preserving for the ACTIVE paths: `swebench_repair_topology` and everything the kept helpers serve are unchanged, byte-identical. This card changes behaviour only by removing the deprecated topology and its callers' use of it — a deletion the design directs, not a silent regression.

## prerequisites

- 450 (the live fan-in topologies on `Join`; the `assemble.py` fan-in was left for this card).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` ("### 9. Composition").
- `src/substrate/topologies/swebench_solver/assemble.py` IN FULL — the active `swebench_repair_topology` (`:329`), the deprecated `swebench_solver_topology_with_test_selection` (`:461`), and every helper, so you separate kept from retired by who calls it.
- `src/substrate/topologies/swebench_solver/_deprecated/README.md` — what was already retired and why.
- `scripts/solve_instance.py`, `scripts/flask_solve.py` — the two live callers; decide migrate vs remove.
- `src/substrate/assay/swebench_suite.py` (`:293,331`), `src/substrate/assay/swebench_matrix.py` (`:239,292`) — the references/opt-in.
- The swebench tests and `tests/test_golden_master_18_360.py` (whether a swebench topology is recorded there).

## signal contract

### Emits
No new tag. The ACTIVE topology's records are byte-identical; the only change is the deleted topology and its callers' use of it.

### Invariants
- `swebench_solver_topology_with_test_selection` and its retired-only helpers (incl. the `:671` fan-in and `_round_verdicts`/`_round_applied`/the raw selector/outcome factories) are gone from `assemble.py`.
- `swebench_repair_topology` and the `Ctx`-based helpers it uses are unchanged; its record is byte-identical.
- Every caller of the deleted topology is updated or removed; no import of it remains; grep for the name returns only the `_deprecated/README.md` history.

## artifact contract

### Files modified
- `src/substrate/topologies/swebench_solver/assemble.py`
- `scripts/solve_instance.py`, `scripts/flask_solve.py` (migrated or removed)
- `src/substrate/assay/swebench_suite.py`, `swebench_matrix.py` (prose + any live opt-in branch)
- the swebench tests that drove the deleted topology; `WORKING_AGREEMENT.md` if its home registry named it

### Content assertions
- `grep -rn 'swebench_solver_topology_with_test_selection' src scripts` returns nothing (the `_deprecated/README.md` note may stay as history).
- `grep -n '_round_verdicts\|len(_round_verdicts' src/substrate/topologies/swebench_solver/assemble.py` returns nothing.
- `swebench_repair_topology` still exists and is unchanged.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <the swebench tests> -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean; the two scripts import-check clean (or are gone).

## observation contract

- The active `swebench_repair_topology` builds and runs as before — a test builds it and asserts its producer kinds / triggers are unchanged (or its recorded ci_mode run, if any, is byte-identical). Nothing that imported the deleted topology fails to import.
- No test that exercised ONLY the deleted topology remains asserting against deleted code; such a test is removed with its subject (log it), not left broken.

## done criteria

The retired `swebench_solver_topology_with_test_selection` and its retired-only helpers are deleted; its callers are migrated to the active topology or removed; the active `swebench_repair_topology` is byte-identical; no reference to the deleted name remains outside the `_deprecated` history; the suite is green. Stage 9 then has `on_failure` and the export map left.

## notes

Behaviour-preserving for the kept topology: separate retired from active by CALLER, not by guesswork — a helper the active `swebench_repair_topology` or its Fragment uses STAYS; delete only what the deprecated topology alone reached. If a script's test-selection has no successor in `swebench_repair_topology`, say so in the report rather than silently dropping behaviour — the design directs removing the topology, so a dead script is removed, but flag any live use. Do not convert the `:671` fan-in to `Join` — it is deleted here.

## self-review checklist

- [ ] `swebench_solver_topology_with_test_selection` + its retired-only helpers (the raw selector/outcome factories, `_round_verdicts`/`_round_applied`, the `:671` fan-in) deleted; each confirmed caller-free before deletion.
- [ ] `scripts/solve_instance.py`/`flask_solve.py` migrated to `swebench_repair_topology` or removed; assay references updated; no import of the deleted name remains.
- [ ] `swebench_repair_topology` byte-identical; golden master holds; tests of the deleted topology removed with it (logged).
- [ ] `grep 'swebench_solver_topology_with_test_selection' src scripts` empty; full suite + mypy + lint green.
```

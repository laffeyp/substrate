# Sprint 488 — remove the Strangler-Fig old-side: pre* oracles + equivalence tests (stage 11, wave B, removal R4)

```yaml
---
id: 488
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468-486]
plan: stage-11 wave B removal; design r4:165 (Strangler Fig) + r4:189 (Remove Dead Code)
---
```

## scope

Stages 5-9 converted each bundled topology from a `TopologyBuilder` function to a `Topology` declaration, and proved the conversion with an EQUIVALENCE test: it runs the frozen pre-conversion builder form (the "old side", kept verbatim in `tests/support/pre*.py` or inline) AND the shipped declaration, and asserts `all_divergences(...)` is zero against a committed `tests/golden/name_map_*.json`. Those conversions are committed and the golden master now guards every declaration's record byte-identically, so the old side is spent dead code. Design r4:165 (Strangler Fig: old and new side by side until the last topology moves) and r4:189 (Remove Dead Code) sanction removing it. This removal is agent-resolved on those grounds; the general no-whole-file-deletion guidance yields to the stage's own design, which is more specific.

Remove the Strangler old-side:
- The 7 oracle files `tests/support/pre373_r1_ensemble.py`, `pre373_r2_pipeline.py`, `pre373_r3_codesynth.py`, `pre375_adversarial_pair.py`, `pre376_pair_coding.py`, `pre382_coding_flow.py`, `pre383_code_evolution.py`.
- Every test whose SOLE purpose is the builder==declaration equivalence: it uses `all_divergences` against a frozen old form (a `tests/support/pre*` import OR an inline pre-conversion builder) and asserts zero divergence via a `name_map_*`. Candidates (confirm each): `test_reference_declared_373.py`, `test_conversation_declared_374.py`, `test_adversarial_pair_declared_375.py`, `test_pair_coding_declared_376.py`, `test_game_of_life_declared_377.py`, `test_recursive_decomposition_declared_378.py`, `test_coding_flow_declared_382.py`, `test_code_evolution_declared_383.py`, `test_research_sweep_declared_381.py`, `test_typed_topology_365.py`, and any other `*_declared_*` test matching the pattern.
- The `tests/golden/name_map_*.json` files read ONLY by removed tests (grep each name_map's readers; keep any read by a surviving test — e.g. `name_map_best_of_n_verified_380.json`, read by `test_best_of_n_verified_declared_380.py`, which SURVIVES).

Do NOT touch `test_best_of_n_verified_declared_380.py` (card 487 owns it) or any topology source. If a candidate test makes a NON-equivalence assertion (a unique behaviour check not covered by the golden master or another test), do NOT delete that assertion — KEEP it (extract into a small surviving test if needed) and FLAG it. STOP and report if a `pre*` oracle is imported by a test NOT in the removal set.

## prerequisites
- 468-486 (the inline-builder test sweep complete; the declarations are the shipped topologies, golden-master-guarded).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); each candidate test file and the 7 `pre*` oracle files IN FULL; `grep -rln 'tests.support.pre\|tests/support/pre' tests` (every pre* importer); `grep -rln 'name_map_' tests` (every name_map reader).

## signal contract
### Emits
No new tag. No committed record changes (these tests back none; the golden master is untouched).
### Invariants
- The 7 `pre*` oracles are gone; every equivalence-only test is gone; orphaned `name_map_*` files are gone; no surviving file imports a removed module or reads a removed name_map.
- No non-equivalence assertion is lost (kept/extracted + flagged if any).

## artifact contract
### Files modified/removed
- removed: the 7 `tests/support/pre*.py`, the equivalence-only `*_declared_*`/`test_typed_topology_365.py` tests, the orphaned `tests/golden/name_map_*.json`
### Content assertions
- `ls tests/support/pre*.py` finds nothing; `grep -rln 'tests.support.pre' tests` finds nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures (the removed tests are gone; the count drops by the removed tests, no failures).
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- The full suite runs green with the equivalence tests removed; no collection error from a dangling import; the golden master byte-identical.

## done criteria
The Strangler old-side (pre* oracles + equivalence-only tests + orphaned name_maps) is removed; no surviving file references a removed module/golden; the golden master and suite green. The `TopologyBuilder` references in those files are gone, a large step toward the done-when.

## notes
This is a sanctioned batch of whole-file deletions (design r4:165/189). The judgment per file: remove it ONLY if its sole purpose is proving the declaration matches the frozen old-builder form. If a file mixes equivalence with a unique behaviour assertion, keep the behaviour assertion (extract it) and FLAG. Do NOT touch the `TopologyBuilder` class, the adapter, any topology source, the builder-API tests (`test_api_sugar`, `test_trigger_names_264`, `test_fewer_producers_263`, etc.), the oracle tests (`test_to_registration_464`, `test_ci_session_declaration_465`), or `test_best_of_n_verified_declared_380.py` — those are later cards. Report the exact list of files you removed and the name_maps you kept vs deleted.

## self-review checklist
- [ ] 7 `pre*` oracles removed; every equivalence-only test removed; orphaned name_maps removed; no dangling import or name_map reader.
- [ ] No non-equivalence assertion lost (kept/extracted + flagged).
- [ ] Golden master byte-identical; suite green (count dropped by removed tests, 0 failures); mypy/lint clean.
```

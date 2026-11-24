# Sprint 360 — Golden Master over the 18 committed records

```yaml
---
id: 360
status: closed
status_note: 2026-11-24. tests/test_golden_master_18_360.py discovers the 18 ci_mode record dirs from disk, asserts count 18, runs each fresh and asserts all_divergences(fresh, committed, {}) == [] agreeing with first_divergence. It surfaced swebench_repair's non-reproducible record (concurrent n=2 Verdict admission order), fixed under card 363 (Architect-ruled determinism). Graded by re-run after 363 landed: 19 passed (18 topologies + the count check), 3/3 deterministic; swebench_repair alone 10/10. Committed with 363.
phase: substrate-refactor-safety-net (sequence stage 1)
pass_kind: functional
depends_on: [359]
plan: process/planning/2026-11-23-refactor-safety-net/ROADMAP-2026-11-23-safety-net.md
---
```

## scope

A parametrized test that runs each of the 18 topologies' `ci_mode` path on today's code and asserts the fresh run is `first_divergence`-equivalent to its committed `ci_mode.record`. `test_session_topology_bundled.py` does this for `session` alone; this card generalises it to all eighteen: `adversarial_pair, best_of_n_verified, code_review, daily, debate, fanout_review, game_of_life, game_of_life_glider, intel_asymmetry, natural_conversation, natural_conversation_bare, pair_coding, prisoners_dilemma, recursive_decomposition, research_sweep, session, swebench_repair, tool_loop`. The test names any topology whose fresh run diverges. It is the Golden Master: the committed records are the master, and a later stage that changes a topology's frames fails this test until it regenerates and re-commits that record.

## prerequisites

- 359 (the comparator; an empty map is the equivalence check this test uses)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit (first session, read in full)
- `process/planning/2026-11-23-refactor-safety-net/ROADMAP-2026-11-23-safety-net.md` and `REQUIREMENTS-2026-11-23-safety-net.md`
- `tests/test_session_topology_bundled.py` — the one-topology version to generalise
- `tests/test_record_comparator_359.py` and the comparator from 359
- the 18 topologies' `ci_mode` entry points (how each is run in `ci_mode`; grep a known one, e.g. `game_of_life`, for the run harness)
- `process/WORKING_AGREEMENT.md` — the gate stack

## signal contract

### Emits
No new tags.
### Invariants
- Each topology is compared against its own committed `ci_mode.record`, read from `src/substrate/topologies/<name>/records/ci_mode.record/`.
- The equivalence predicate is 359's comparator with an empty map (or `first_divergence`); the two must agree.

## artifact contract

### Files created or modified
- `tests/test_golden_master_18_360.py` (parametrized over the 18 topology names).
### Content assertions
- The test parametrizes over exactly the 18 topology names above and asserts equivalence for each.
- A topology list drawn from the committed record directories, not hard-typed in a way that silently drops one (assert the count is 18).
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py` returns 0.
- `scripts/ci_local.sh` returns 0.

## observation contract

`pass_kind: functional`. The suite is the contract.
- All 18 topologies run; each fresh `ci_mode` run is equivalent to its committed record; the test passes. Record the 18 names and that each matched.
- Alter one committed record (a copy or a revert-after), run the test, see it name that topology as divergent; restore and see it pass. Show the failure.

## done criteria

A parametrized test covers all 18 topologies, each equivalent to its committed `ci_mode.record` on a fresh run; the test names any divergent topology and asserts the count is 18.

## self-review checklist
- [ ] Exactly 18 topologies, asserted by count, drawn from the record directories.
- [ ] Equivalence via 359's comparator agrees with `first_divergence`.
- [ ] A planted record change names the right topology (shown).
- [ ] The gate stack passes.

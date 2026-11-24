# Sprint 363 — swebench_repair: deterministic verdict admission

```yaml
---
id: 363
status: closed
status_note: 2026-11-24. The cause was in repair_validate_factory (src/substrate/topologies/swebench_solver/repair.py): the n=2 validators clone+apply concurrently in asyncio.to_thread, then yield Verdict in completion order, so the two Verdict frames raced. Fix: a per-round slot-ordering gate — a validator for slot k waits on a shared asyncio.Event for slot k-1 (same round) before it yields, set in a finally so a failing lower slot cannot strand a higher one; the clone+apply I/O stays parallel. Mirrors the concurrent-emit-in-input-order pattern in assemble.py. Scoped to swebench's own validate factory — best_of_n_verified and the others pass different validate_factories. No vocabulary change. swebench_repair's ci_mode.record regenerated (only that record changed). Graded by re-run: swebench_repair golden master 10/10; full tests/test_golden_master_18_360.py 19 passed 3/3; ruff + mypy --strict on repair.py clean. Selected candidate unchanged pre/post — both verdicts fail (no SEARCH/REPLACE blocks), outcome=no_localization, selected_slot=-1, Exhausted; only the two Verdict frames' order flipped (slot 0 then slot 1).
phase: substrate-refactor-safety-net (sequence stage 1)
pass_kind: functional
depends_on: [359, 360]
plan: process/planning/2026-11-23-refactor-safety-net/ROADMAP-2026-11-23-safety-net.md
---
```

## scope

Card 360's Golden Master found `swebench_repair`'s committed `ci_mode.record` is not reproducible: its `n=2` candidates run concurrently and their `Verdict` frames are admitted to the bus in event-loop-scheduling order, so the slot assignment flips run to run (seq 26/28 `slot`, seq 29 `input_sha256`/`resolved_input`; ~40% of runs). The Architect ruled (BLACKBOARD 2026-11-24): make admission deterministic — admit the concurrent candidate `Verdict` frames in a canonical order by candidate index, not completion order, so the record is reproducible and the factory's "byte-stable record" claim becomes true. The selection outcome must not change; only the record's frame order becomes canonical.

Then regenerate `swebench_repair`'s `ci_mode.record` under the fix, so 360's Golden Master passes for all 18.

## prerequisites

- 359 (the comparator) and 360 (the Golden Master that surfaced this and verifies the fix)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit (first session, read in full)
- `process/planning/2026-11-23-refactor-safety-net/ROADMAP-2026-11-23-safety-net.md`; the BLACKBOARD entries of 2026-11-24 naming the cause and the ruling
- the swebench solver bundle and topology: `grep -rn 'swebench_repair_ci\|swebench_repair_topology' src/` — start at `swebench_solver/bundled.py:79` (the `n=2` call) and read the topology that fans out the candidates and emits their `Verdict` frames
- the best-of-N correction loop the candidates share, and the bus/producer admission path where concurrent frames enter the record (grep for how a candidate's `Verdict` is produced and admitted)
- `tests/test_golden_master_18_360.py` — the check the fix must turn green for `swebench_repair`
- `src/substrate/topologies/swebench_repair/records/ci_mode.record/` — the record to regenerate; how a ci_mode record is regenerated (grep for the regen path, e.g. a ci-record script or the bundled factory's write)
- `process/WORKING_AGREEMENT.md` — the gate stack; any vocabulary rule if a frame field changes

## signal contract

### Emits
No new tags. The fix changes the ORDER in which existing `Verdict` frames enter the record, not the set of tags. If making admission canonical turns out to need a vocabulary change (a field, an invariant), stop and propose it per the kit — do not invent one inline.
### Invariants
- The two candidates' `Verdict` frames are admitted in candidate-index order every run; slot 0 before slot 1.
- The candidate SELECTED by the correction loop is the same as before the fix — selection keys off verdict content, never admission order. The fix canonicalises the record, it does not change which candidate wins.

## artifact contract

### Files created or modified
- the swebench_repair topology / solver code that admits the concurrent candidate verdicts (the file the builder localises).
- `src/substrate/topologies/swebench_repair/records/ci_mode.record/` regenerated under the fix.
### Content assertions
- The admission site orders concurrent candidate verdicts by candidate index.
- The regenerated record parses and its selected-candidate outcome equals the pre-fix record's selected candidate.
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py -q` returns 0 — run it at least 10 times in a loop, all green (the record is now reproducible).
- `scripts/ci_local.sh` returns 0 (the Supervisor concludes this; the known non-deterministic test `test_realmodel_background_bash_103` is orthogonal).

## observation contract

`pass_kind: functional`; the change touches record-producing behaviour, so this is required.
- Run `tests/test_golden_master_18_360.py` 10+ times; `swebench_repair` matches its regenerated committed record every time (record the pass streak). Before the fix it diverged ~40%.
- Show the selected candidate is unchanged: name the candidate the correction loop selects in the pre-fix record and in the regenerated record; they are equal.
- Rubber Duck Pass: walk the `Verdict` frames in the regenerated record; both candidates' verdicts are present, now in slot order; no missing pair, no new tag.

## done criteria

swebench_repair admits concurrent candidate verdicts in canonical order; its regenerated `ci_mode.record` is reproducible; `tests/test_golden_master_18_360.py` is green for all 18 across repeated runs; the selected candidate is unchanged.

## self-review checklist
- [ ] Admission ordered by candidate index; slot 0 before slot 1 every run.
- [ ] Selection outcome unchanged (shown, pre-fix vs regenerated).
- [ ] The record regenerated and 360 green 10+ times running.
- [ ] No inline vocabulary change; if one was needed, it went through a typed proposal.
- [ ] The gate stack passes.

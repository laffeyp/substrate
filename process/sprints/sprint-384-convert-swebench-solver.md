# Sprint 384 — convert swebench_solver, retire best_of_n_correction (stage 5, group 5)

```yaml
---
id: 384
status: closed
status_note: 2026-11-25. swebench_repair_topology returns a frozen Topology composing best_of_n_fragment for the loop and declaring the pre/post phases (localizer, selector, outcome Producers; the seed/selector/outcome-ok/outcome-fail Triggers) from typed parts; kinds and trigger ids pinned to the record contract. Needed one Fragment extension (NOT declaration.py): draft_input_extra added to best_of_n_fragment — additive, default None, the twin of best_of_n_correction's existing kwarg — so swebench's drafter input carries edit_context (hashed onto input_sha256); with None, 380 and 382 stay byte-identical (their tests pass). Seven qualname renames (name_map_swebench_repair_384.json), equivalence []; record regenerated scoped; card 363's slot-ordering gate (repair.py) unchanged, so the record is reproducible — graded 3/3 here, the builder 5/5. Graded via the venv (not uv): 13 passed (equivalence + 380/382 regression + swebench) + node 3/3, mypy --strict clean 17 files, only swebench_repair's record changed, declaration.py untouched. TWO follow-ups flagged, not done here (out of this card's scope): best_of_n_correction is KEPT because three tests still call it (test_best_of_n.py, test_swebench_repair.py, test_best_of_n_verified_declared_380.py) — full retirement needs those migrated; and assemble.py holds a second, deprecated builder form swebench_solver_topology_with_test_selection (retired 2026-08-11, only the deprecated-path test exercises it) left unconverted. Group 5 complete.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [380]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

The last conversion of group 5. `swebench_repair_topology` (`src/substrate/topologies/swebench_solver/assemble.py:260`, builder form) is bespoke: its `topo(b)` runs swebench's pre/post phases — localize, select (exec/docker/regression), apply, reproduction — and calls `best_of_n_correction(b, ...)` (line 325) for the correction loop. Convert it to a frozen `Topology` that composes `best_of_n_fragment` (card 380) for the loop and declares the pre/post-phase Producers/Triggers/Routes from typed parts, names derived or enum-pinned where a contract.

`swebench_repair` is the bundled CI topology (`swebench_solver/bundled.py:swebench_repair_ci`, over an on-disk fixture repo) and has a committed `ci_mode` record. Compare the converted run against the old committed record with a committed old→new derived-name map (`all_divergences == []`, only derived names and `fingerprint.qualname` differing), then regenerate it, scoped. Card 363 made this record deterministic by admitting the concurrent `n=2` candidate Verdicts in slot order — PRESERVE that; the regenerated record must be reproducible (run the golden master for swebench_repair several times, all equal).

With swebench converted, `best_of_n_correction` has no remaining caller (best_of_n_verified and coding_flow moved to `best_of_n_fragment` in cards 380/382). Remove `best_of_n_correction` (and any now-dead `_round_verdicts`/helpers it alone used) — the contract phase of Parallel Change — but first grep for any other caller (source or test) and, if one remains, keep it and say so.

Do NOT modify `src/substrate/declaration.py`; if composition needs a form it lacks, STOP and report it.

## prerequisites

- 380 (`best_of_n_fragment`); 363's slot-ordering determinism for swebench_repair

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Other builder declarations", "Names and references"
- `src/substrate/topologies/applications/best_of_n_verified.py` (card 380 — composing `best_of_n_fragment`) and `code_review/__init__.py` (card 379)
- `src/substrate/topologies/swebench_solver/assemble.py`, `repair.py` (the drafter/validator factories, card 363's slot gate), `bundled.py`, and the phase modules (`localize_elements.py`, `select_exec.py`, `select_docker.py`, `select_regression.py`, `applier.py`, `records.py`)
- `src/substrate/topologies/best_of_n/__init__.py` — `best_of_n_fragment` and `best_of_n_correction` (to remove)
- `src/substrate/declaration.py` (read, do not modify); the scoped record regen (`gen_topology_records.py` `_fresh`)
- `tests/test_golden_master_18_360.py`, `tests/test_bundled_swebench_repair.py`, `tests/test_swebench_*`, `tests/test_best_of_n.py` — guards; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. Only derived names and `fingerprint.qualname` change, by the map.
### Invariants
- `swebench_repair_topology` returns a `Topology` composing `best_of_n_fragment`; no author-typed string names a part; no builder-function form remains.
- The slot-ordering determinism (card 363) holds: the regenerated record is reproducible across repeated runs.
- `best_of_n_correction` is removed only if it has no remaining caller; the record regenerates only after its name-mapped comparison is `[]`; only `swebench_repair` changes among records.
- `declaration.py` untouched.

## artifact contract

### Files created or modified
- `swebench_solver/assemble.py` (and `bundled.py` if its factory signature shifts); `best_of_n/__init__.py` (`best_of_n_correction` removed); the regenerated `swebench_repair/records/ci_mode.record`; `tests/golden/name_map_swebench_repair_384.json`; `tests/test_swebench_repair_declared_384.py`.
### Content assertions
- `grep -rn 'best_of_n_correction' src tests` returns nothing (fully retired) — or names the remaining caller the card keeps it for.
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' swebench_solver/assemble.py` returns nothing.
- Among records, only `swebench_repair` changes.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_swebench_repair_declared_384.py tests/test_bundled_swebench_repair.py` returns 0 (venv, not uv).
- The swebench_repair golden-master node passes 5+ times in a row (determinism).
- `.venv/bin/mypy --strict src/substrate/topologies/swebench_solver/ src/substrate/topologies/best_of_n/` returns 0.

## observation contract

`pass_kind: functional`.
- The converted run vs the old committed record under `all_divergences` with its name map is `[]`. Show it and the map.
- The swebench_repair golden-master node passes 5+ consecutive runs (slot-order determinism held). Show the streak.
- Only `swebench_repair` changed among records; `best_of_n_correction` is gone (or the remaining caller is named).
- Rubber Duck Pass: the pre/post phases and the loop fire the same events; only derived names moved; the slot order is canonical.

## done criteria

`swebench_repair_topology` is a `Topology` composing `best_of_n_fragment`; its record regenerates equivalent and reproducibly (363's determinism); `best_of_n_correction` is retired; no builder-function form remains; the subset gate passes; `declaration.py` untouched. Group 5 is complete.

## self-review checklist
- [ ] `Topology` composing `best_of_n_fragment`; no builder-function form; names derived/pinned.
- [ ] Equivalence `[]` (shown); swebench_repair node reproducible 5+ runs; only its record changed.
- [ ] `best_of_n_correction` removed (or the remaining caller named).
- [ ] Golden master + swebench tests pass; mypy --strict clean; `declaration.py` untouched.
```

# Sprint 385 — convert assay's arm topologies (stage 5, group 6)

```yaml
---
id: 385
status: closed
status_note: 2026-11-26. assay's arm topologies now return declaration.Topology. suite.py's Topology = Callable[[TopologyBuilder], None] alias replaced with a re-export of the real declaration.Topology (cells.py, swebench_suite.py, run.py inherit it unchanged). swebench_matrix.py: _backend_topology and _backend_topology_with_grade are declarations (producer solve pinned); the build/helper return annotations migrated off the builder form. swebench_solve_and_grade.py composes swebench_repair_topology(...).as_fragment() + a shared grade piece + repair's Initial + a GradeResult|quiescence terminal. New swebench_grade_producer.grade_piece(...) returns the grader Producer + grade Trigger as typed parts, declared once and shared. No committed arm record and no guard test compares a produced arm record, so no equivalence file was warranted; wire shape (producer kinds, trigger ids, registration order) verified byte-identical by translating each declaration onto a real TopologyBuilder — only fingerprint.qualname moves (on no committed record). Graded via the venv: assay + golden master 46 passed (52 in the combined group-6 run), mypy --strict clean, no builder form, no record changed, declaration.py untouched.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [380]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Convert the assay arm topologies from the builder form to frozen `Topology` declarations. `assay/suite.py:43` defines `Topology = Callable[[api.TopologyBuilder], None]` — a type alias the assay subsystem uses for an arm's built topology; replace it with the real `declaration.Topology`. The builder-form topologies are in `assay/swebench_matrix.py` (`_backend_topology`, the per-backend `build(case)` functions, several `topo(b)`) and `assay/swebench_solve_and_grade.py` (one `topo(b)`). Convert each to return a `declaration.Topology` built from typed parts, names derived or enum-pinned where a contract.

These are assay arms, not bundled ci topologies — they have NO committed `ci_mode` record. The guard is their own tests (`tests/test_assay_swebench_matrix.py`, `tests/test_solve_and_grade_arm_and_suite.py`, `tests/test_assay_cells.py`) and, where a test compares a produced record, the no-record old-vs-new equivalence (card 373 method) against the frozen old builder.

Do NOT modify `src/substrate/declaration.py`; if a form is missing, STOP and report it.

## prerequisites

- 380 (`best_of_n_fragment`, if an arm composes it); 373 (the no-record conversion method)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Names and references"
- `src/substrate/topologies/applications/best_of_n_verified.py` (card 380) and `tests/test_reference_declared_373.py` (the no-record method)
- `src/substrate/assay/suite.py` (the `Topology` alias), `assay/swebench_matrix.py`, `assay/swebench_solve_and_grade.py` — the builders to convert
- `src/substrate/assay/cells.py`, `assay/run.py` — how an arm's built topology is run (`run_arm_on_case`), so the return type migration is consistent
- `src/substrate/declaration.py` (read, do not modify)
- `tests/test_assay_swebench_matrix.py`, `tests/test_solve_and_grade_arm_and_suite.py`, `tests/test_assay_cells.py` — guards; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- The assay arm topologies return `declaration.Topology`; the `suite.py` `Topology` alias is the real type; no author-typed string names a part; no builder-function form remains among the converted arms.
- No committed record changes (assay arms have none); the 18 golden-master records stay byte-identical.
- `declaration.py` untouched.

## artifact contract

### Files created or modified
- `assay/suite.py` (the alias), `assay/swebench_matrix.py`, `assay/swebench_solve_and_grade.py`; any test snapshots/maps needed; `tests/test_assay_arms_declared_385.py` if an arm's record is compared old-vs-new.
### Content assertions
- `grep -rnE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' src/substrate/assay/swebench_matrix.py src/substrate/assay/swebench_solve_and_grade.py` returns nothing.
- No file under `records/` changes (`git status`).
### Command exit codes
- `.venv/bin/python -m pytest tests/test_assay_swebench_matrix.py tests/test_solve_and_grade_arm_and_suite.py tests/test_assay_cells.py tests/test_golden_master_18_360.py` returns 0 (venv, not uv).
- `.venv/bin/mypy --strict src/substrate/assay/` returns 0.

## observation contract

`pass_kind: functional`.
- The assay arm tests pass on the declarations; where a test compares a produced record, the old-vs-new equivalence under its name map is `[]`. Show it.
- The 18 golden-master records are byte-unchanged; no record dir changed.
- Rubber Duck Pass: the arms produce the same events; only derived names moved.

## done criteria

The assay arm topologies are `declaration.Topology` declarations; the `suite.py` alias is the real type; the assay tests pass; no builder-function form remains among them; no record changed; the subset gate passes; `declaration.py` untouched.

## self-review checklist
- [ ] Arms are declarations; the `Topology` alias migrated; no builder-function form; no author-typed string names.
- [ ] Assay tests pass; any record equivalence `[]`; no record changed.
- [ ] Golden master byte-unchanged; mypy --strict clean; `declaration.py` untouched.
```

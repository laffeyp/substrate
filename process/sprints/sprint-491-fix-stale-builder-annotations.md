# Sprint 491 — fix stale builder type-annotations and docstrings in tests (stage 11, wave B, removal R5)

```yaml
---
id: 491
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [464]
plan: stage-11 wave B removal
---
```

## scope

Several test files name `TopologyBuilder` only in a stale type annotation or a docstring — not a live `b.*` call. Clear them so the file no longer names the builder.

- Type annotations `-> Callable[[api.TopologyBuilder], None]` on session/delegate factories: `tests/test_session_topology_e2e.py` (`_production_session_factory`), `tests/test_session_topology_failure_modes.py`, `tests/test_delegate_reaches_an_ended_or_vanished_session.py`, `tests/test_realmodel_delegate_standing.py`. For each: READ what the factory actually returns. If it returns a `Topology` (e.g. `session_topology(...)`), change the annotation to `-> Topology` (or the nested shape, e.g. `-> Callable[[...], Topology]`). If it genuinely returns a builder function that builds via `b.*`, that is an inline old-form — convert it to return a `Topology` (the proven mapping) and annotate `Topology`; FLAG it as a conversion, not a mere annotation fix.
- Docstring mentions: `tests/test_delegate_schema_six_fields.py` (`child TopologyBuilder baseline override`), `tests/test_solve_and_grade_arm_and_suite.py` (`Building the arm's topology on a fresh TopologyBuilder…`). Reword to name the `Topology` declaration (e.g. "the arm's `Topology`") without naming the removed class.
- After, none of these files names `TopologyBuilder`.

Behaviour-preserving: an annotation or docstring change alters no runtime behaviour; a conversion (if any factory returns a builder function) preserves the test's assertions. These back NO committed record.

## prerequisites
- 464 (`Topology` is the driver's input; factories return `Topology`).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); each of the 6 test files IN FULL; `src/substrate/declaration.py` (`Topology`); `src/substrate/topologies/session/__init__.py` (`session_topology -> Topology`) for what the session factories return.

## signal contract
### Emits
No new tag; no behaviour change.
### Invariants
- None of the 6 files names `TopologyBuilder`; every test passes unchanged.

## artifact contract
### Files modified
- `tests/test_session_topology_e2e.py`, `tests/test_session_topology_failure_modes.py`, `tests/test_delegate_reaches_an_ended_or_vanished_session.py`, `tests/test_realmodel_delegate_standing.py`, `tests/test_delegate_schema_six_fields.py`, `tests/test_solve_and_grade_arm_and_suite.py`
### Content assertions
- `grep -n 'TopologyBuilder' <the 6 files>` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest <the 6 files> -q` 0 (or `-m realmodel`/`--collect-only` for a realmodel-gated file whose model is absent — flag it).
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions; a per-file run passes; the only diff is the annotation/docstring (or a flagged conversion with unchanged assertions).

## done criteria
None of the 6 files names `TopologyBuilder`; every test passes unchanged; the suite, mypy and lint green.

## notes
Most of these are stale annotations: change `Callable[[TopologyBuilder], None]` to `Topology` where the factory returns one. Verify each factory's actual return before changing the annotation — if it returns a builder function (builds via `b.*`), CONVERT it to a `Topology` and FLAG that it was a conversion, not an annotation fix. Reword the two docstrings to name the `Topology`. Do NOT touch any other file or the `TopologyBuilder` class. Parallel workers edit other test files — grade each card on its own files.

## self-review checklist
- [ ] The 6 files name no `TopologyBuilder` (grep clean); annotations are `Topology`; docstrings reworded.
- [ ] Any factory that returned a builder function converted to return a `Topology` (flagged); every test passes unchanged.
- [ ] Suite + mypy + lint green.
```

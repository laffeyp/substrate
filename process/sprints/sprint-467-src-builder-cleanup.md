# Sprint 467 — src builder cleanup: honest bundled annotations, remove the vestigial best_of_n_correction (stage 11, wave B, card B2)

```yaml
---
id: 467
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [465]
plan: stage-11 breakdown wave B
---
```

## scope

Card 465 made every bundled topology a `Topology` instance (card 464's equality test now requires all 18). Two src leftovers follow from that, both byte-safe:

1. The bundled factories carry a stale builder type-label. `topologies/bundled.py:38` defines `_Topo = Callable[[api.TopologyBuilder], None]` and annotates `_code_review`/`_pair_coding`/`_recursive`/`_fanout_review_ci`/`_best_of_n_verified_ci`/… with it, and `swebench_solver/bundled.py:65` annotates `swebench_repair_ci() -> Callable[[api.TopologyBuilder], None]` — yet each RETURNS a `Topology` (`swebench_repair_topology` is `-> Topology` at `assemble.py:233`). Correct the annotations to `Topology`: `_Topo = Topology` (or drop the alias for `Topology` directly) and `swebench_repair_ci() -> Topology`. The returned objects do not change.

2. DEFERRED — not this card. `best_of_n_correction(b, ...)` (`topologies/best_of_n/__init__.py`) is a vestigial builder function, but it is NOT referenced only by comments: three test files still CALL it — `tests/test_best_of_n.py:59`, `tests/test_joins_449.py:80`, `tests/test_swebench_repair.py:54`/`:96` (each `lambda b: best_of_n_correction(b, …)`), and the `:220` comment says it stays "until its last caller converts." Removing it now breaks collection in those three files. Its removal (the function, its `__all__` entry, the guard test `tests/test_best_of_n_verified_declared_380.py::test_best_of_n_correction_builder_is_unchanged`) moves to a later wave-B card, AFTER those three callers convert to `best_of_n_fragment` composed into a `Topology`. This card does PART 1 ONLY.

Behaviour-preserving, byte-identical: a return-annotation change does not alter any returned object; every committed record stays byte-identical. This clears the stale builder type-labels from the bundled factories. The `TopologyBuilder` class, the `BuilderFunction` adapter, `Topology.__call__`, `best_of_n_correction`, the param-type acceptors (`session_registry`, `runs/hold`, `Embedded.of`) and the 51 inline-builder test files are removed/converted in the following wave-B cards.

## prerequisites

- 465 (all bundled topologies are `Topology`; `best_of_n_fragment` is the live twin).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-builder-removal.md`.
- `src/substrate/topologies/bundled.py` (the `_Topo` alias + every factory it annotates).
- `src/substrate/topologies/swebench_solver/bundled.py` (`swebench_repair_ci`) and `swebench_solver/assemble.py` (`swebench_repair_topology -> Topology`, to confirm the return type).
- `src/substrate/topologies/best_of_n/__init__.py` IN FULL — `best_of_n_correction`, `best_of_n_fragment`, `__all__`, the comments marking the sibling.
- `src/substrate/topologies/applications/best_of_n_verified.py` (confirms the record uses the fragment/`best_of_n_verified_topology`, not `best_of_n_correction`).
- `tests/test_best_of_n_verified_declared_380.py` (the guard test to remove) and any other test importing `best_of_n_correction` (grep `tests/` for it).

## signal contract

### Emits
No new tag. Every committed record is byte-identical.

### Invariants
- The bundled factory annotations name `Topology`, not `Callable[[TopologyBuilder], None]`; the returned objects are unchanged.
- `best_of_n_correction` and its guard test are gone; `best_of_n_fragment` and the `best_of_n_verified` record are unchanged.

## artifact contract

### Files modified
- `src/substrate/topologies/bundled.py`, `src/substrate/topologies/swebench_solver/bundled.py`, `src/substrate/topologies/best_of_n/__init__.py`
- `tests/test_best_of_n_verified_declared_380.py` (remove the guard test); `WORKING_AGREEMENT.md` if a home note changes

### Content assertions
- `grep -n 'Callable\[\[.*TopologyBuilder' src/substrate/topologies/bundled.py src/substrate/topologies/swebench_solver/bundled.py` returns nothing.
- `grep -rn 'best_of_n_correction' src/substrate tests` returns only comments/history, no live definition, `__all__` entry or test.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/substrate conformance --no-perf` 0 failed.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- `substrate run --topology best_of_n_verified` (or the bundled path a test uses) still produces the byte-identical `best_of_n_verified` record; the golden master proves it.
- `mypy` passes with the factories annotated `-> Topology` (confirms the returned objects are `Topology`, as 465 established).

## done criteria

The bundled factory annotations name `Topology`; `best_of_n_correction` and its guard test are removed; every committed record is byte-identical; the golden master, conformance and both suites green. `src` then has no builder-function topology definition and no stale builder type-label; the remaining wave-B work is the 51 inline-builder test files, then the `TopologyBuilder`/adapter/`__call__`/`_RecordingBuilder`/`params_by_arm` removal and the param-type narrowing.

## notes

Byte-safe: changing a return annotation does not change the object, and `best_of_n_correction` backs no record. If removing `best_of_n_correction` breaks an import other than its guard test, STOP and report — it should be referenced only by `__all__`, the guard test and comments. Do NOT touch the `TopologyBuilder` class, the adapter, `Topology.__call__`, the param-type acceptors or the 51 test topologies — those are later cards.

## self-review checklist

- [ ] `bundled.py`/`swebench_solver/bundled.py` factory annotations name `Topology`; no `Callable[[TopologyBuilder], None]` left in them; returned objects unchanged.
- [ ] `best_of_n_correction`, its `__all__` entry and its guard test removed; `best_of_n_fragment` and the record untouched.
- [ ] Golden master byte-identical (no regeneration); conformance + both suites + mypy + lint green.
```

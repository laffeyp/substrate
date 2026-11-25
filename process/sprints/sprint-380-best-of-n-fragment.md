# Sprint 380 — best_of_n as a Fragment (stage 5, group 5, part 1)

```yaml
---
id: 380
status: closed
status_note: 2026-11-25. best_of_n_fragment(*, n, max_rounds, draft_body, validate_body, judge_body=None, ...) -> Fragment added beside the UNCHANGED best_of_n_correction; it takes bodies (not factories), builds four Producers (seeder + default judge are the loop's own new bodies; drafter/validator from the caller's bodies), the verdicts View, three Triggers; carries no initial/termination (the composer sets both). Producer kinds pinned to _Kind and Trigger ids to _Trig = the committed names (trigger ids pinned deliberately: a derived judge-on-verdict would collide in a flat map with the unchanged `judge` producer kind). best_of_n_verified converted to compose it (its _drafter/_validator factories return bodies now) and returns a frozen Topology adding Initial(seeder) + any_of(Solved/Exhausted/quiescence). Only fingerprint.qualname moved — four lambda→body renames in tests/golden/name_map_best_of_n_verified_380.json; raw diff is exactly one RunStarted frame, those four qualnames, everything else byte-identical. best_of_n_verified's record regenerated scoped; swebench_repair still runs the old best_of_n_correction, record byte-identical. Graded by re-run via the venv (not uv): golden master + equivalence + best_of_n tests 35 passed, mypy --strict clean 3 files; only best_of_n_verified's record changed; declaration.py untouched. Builder-380 had correctly halted on fingerprint.qualname under the old byte-identity premise; resolved by converting (regenerate the one record) per BLACKBOARD 2026-11-25. swebench_solver, coding_flow, code_evolution convert in later cards.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373, 374]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

`best_of_n_correction(b, *, n, max_rounds, draft_factory, validate_factory, judge_factory, …)` (`src/substrate/topologies/best_of_n/__init__.py`) is the shared correction loop: it takes a `TopologyBuilder` and mutates it. Two bundled topologies run it: `best_of_n_verified` (`applications/best_of_n_verified.py`, composes it directly) and `swebench_repair` (`swebench_solver/assemble.py`, wraps it with pre/post phases). (`research_sweep` authors from primitives and does NOT call it — not a user of the loop; BLACKBOARD 2026-11-25.)

Add a `best_of_n_fragment(...)` that returns a `Fragment`, BESIDE the existing `best_of_n_correction(b, ...)` builder function. The Fragment takes BODIES, not caller-supplied factories — so a Producer derives from its body (the design paper declares `Producer(answer, emits=…, key=name)` from a body, not `lambda: body`). Convert `best_of_n_verified` to compose that Fragment, passing bodies. Pin the names a reader or a test depends on (a closed enum); the rest derive.

This is the convert phase for one user — like cards 374 and 379, not a pure expand. Converting `best_of_n_verified` changes its record (the derived names and `fingerprint.qualname`: the old `lambda` qualnames become body qualnames), so regenerate its one record under a committed old→new derived-name map, scoped. Leave `best_of_n_correction(b, ...)` and `swebench_repair` UNCHANGED — swebench keeps calling the old function, its record byte-identical, until its own conversion card; the old function is removed when the last user has moved (Strangler Fig).

`fingerprint.qualname` is why the Fragment takes bodies and the record regenerates: it records the registered factory callable's `__qualname__`, which a declaration composed through `Topology.__call__` cannot pin to a caller's lambda — the body-qualname path plus the name-map handles it, as in every converted group. No `declaration.py` change.

## prerequisites

- 373 (the conversion pattern); 374 (the Fragment/composition pattern — `natural_conversation` composing instrument Fragments)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Other builder declarations" (`as_fragment`), "Names and references"
- `src/substrate/topologies/best_of_n/__init__.py` — `best_of_n_correction`, the factories; `best_of_n/contracts.py` — the Draft/Candidate/Verdict Structs (stay)
- `src/substrate/topologies/applications/best_of_n_verified.py`, `research_sweep.py`, `swebench_solver/assemble.py` — the three callers (read, not changed this card)
- `src/substrate/topologies/instruments/` and `natural_conversation/__init__.py` — the Fragment pattern (card 374)
- `src/substrate/declaration.py` — `Fragment`, `Topology.as_fragment` (read; modify only on a STOP-and-report)
- `tests/test_golden_master_18_360.py`, `tests/test_best_of_n*.py` — guards; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. The loop's events are unchanged; no record changes this card.
### Invariants
- `best_of_n_fragment(...)` returns a `Fragment` taking bodies; `best_of_n_verified` composes it; no author-typed string names a part.
- `best_of_n_correction(b, ...)` and `swebench_repair` are unchanged; swebench_repair's record is byte-identical.
- best_of_n_verified's record regenerates only after its name-mapped comparison is `[]`; no other record changes.
- `declaration.py` untouched (STOP and report if composition needs a form it lacks).

## artifact contract

### Files created or modified
- `src/substrate/topologies/best_of_n/__init__.py` — `best_of_n_fragment(...)` added beside `best_of_n_correction` (which stays).
- `src/substrate/topologies/applications/best_of_n_verified.py` — composes the Fragment.
- the regenerated `best_of_n_verified/records/ci_mode.record`; the committed `tests/golden/name_map_best_of_n_verified_380.json`; `tests/test_best_of_n_verified_declared_380.py` (the old-vs-new equivalence).
### Content assertions
- `best_of_n_fragment` returns a `Fragment`; `best_of_n_verified` composes it; `best_of_n_correction` is unchanged.
- best_of_n_verified's converted run equals its old committed record under the name map (`all_divergences == []`).
- Among records, only `best_of_n_verified` changes (`git status`); `swebench_repair` byte-identical.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_best_of_n_verified_declared_380.py` returns 0 (through the venv, not uv).
- `.venv/bin/mypy --strict src/substrate/topologies/best_of_n/ src/substrate/topologies/applications/best_of_n_verified.py` returns 0.

## observation contract

`pass_kind: functional`. The real path: best_of_n_verified runs on the real `Runtime` composing the Fragment; swebench_repair is untouched.
- best_of_n_verified's converted run vs its old committed record under `all_divergences` with the name map is `[]`. Show it and the map.
- best_of_n_verified's record regenerates; the golden master passes on it; only that record dir changed, swebench_repair byte-identical.
- Rubber Duck Pass: the same events fire; narrate that only the derived names and qualnames moved, pinned by the map, and that swebench still runs the old loop.

## done criteria

`best_of_n_fragment` is a `Fragment` taking bodies, composed by `best_of_n_verified`; best_of_n_verified's record regenerates equivalent under the comparator and passes the golden master; `best_of_n_correction` and `swebench_repair` are unchanged; the subset gate passes; `declaration.py` untouched.

## self-review checklist
- [ ] `best_of_n_fragment` added (bodies, not factories); `best_of_n_verified` composes it; `best_of_n_correction` + swebench unchanged.
- [ ] best_of_n_verified equivalence `[]` (shown); only its record changed.
- [ ] Golden master passes; mypy --strict clean; `declaration.py` untouched.
```

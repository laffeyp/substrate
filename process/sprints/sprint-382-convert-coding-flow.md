# Sprint 382 — convert coding_flow (stage 5, group 5)

```yaml
---
id: 382
status: closed
status_note: 2026-11-25. coding_flow_topology returns a frozen Topology composing best_of_n_fragment (card 380), supplying coding_flow's drafter/validator bodies and a pinned custom judge body (its correction feedback reads "gate exit {rc}", which lands in the next round's Draft.context, so the custom body keeps that field byte-equal). Kinds/trigger ids/View enum-pinned; only fingerprint.qualname moved (four renames). No ci_mode record — the guard is the no-record equivalence against the frozen old builder (pre382_coding_flow.py), all_divergences [] at n=1. Graded via the venv: equivalence + coding_flow tests + golden master 32 passed, mypy clean, no builder form, no record changed, declaration.py untouched. Committed with the group-5 remainder.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373, 380]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Convert `coding_flow_topology` (`src/substrate/topologies/coding_flow/__init__.py`, builder form) to a frozen `Topology` from typed parts, names derived or enum-pinned where a contract. The pattern is cards 373, 379, 380. coding_flow uses the best_of_n contract Structs (Draft/Candidate/Verdict, in `best_of_n/contracts.py` — unchanged); if it composes the best_of_n correction loop, compose `best_of_n_fragment` (card 380); if it authors from primitives, convert directly.

coding_flow has NO committed `ci_mode` record (it is not a bundled ci topology). So nothing regenerates; the guard is the one cards 373 r2/r3 used: the declaration's events equal the old builder's on the real `Runtime` under `all_divergences` with a committed derived-name map, the old builder frozen verbatim as a snapshot — plus coding_flow's own tests.

Do NOT modify `src/substrate/declaration.py`; if a form is missing, STOP and report it.

## prerequisites

- 373 (the conversion pattern); 380 (best_of_n_fragment, if coding_flow composes it)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Names and references"
- `src/substrate/topologies/applications/best_of_n_verified.py` (card 380) and `tests/test_reference_declared_373.py` (the no-record old-vs-new method)
- `src/substrate/topologies/coding_flow/__init__.py` — the builder to convert; `best_of_n/__init__.py` (`best_of_n_fragment`) and `best_of_n/contracts.py` if composed
- `src/substrate/declaration.py` (read, do not modify)
- `tests/test_golden_master_18_360.py` and coding_flow's own tests (grep); `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. Only derived names and `fingerprint.qualname` change, by the map.
### Invariants
- `coding_flow_topology` returns a `Topology`; no author-typed string names a part; no builder-function form remains.
- No committed record changes (coding_flow has none); the 18 golden-master records stay byte-identical.
- `declaration.py` untouched.

## artifact contract

### Files created or modified
- `src/substrate/topologies/coding_flow/__init__.py`; the committed `tests/golden/name_map_coding_flow_382.json`; `tests/support/pre382_coding_flow.py` (the frozen old builder); `tests/test_coding_flow_declared_382.py`.
### Content assertions
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' src/substrate/topologies/coding_flow/__init__.py` returns nothing.
- No file under `records/` changes (`git status`).
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_coding_flow_declared_382.py <coding_flow's own tests>` returns 0 (venv, not uv).
- `.venv/bin/mypy --strict src/substrate/topologies/coding_flow/` returns 0.

## observation contract

`pass_kind: functional`.
- The converted run vs the frozen old builder under `all_divergences` with its name map is `[]`. Show it and the map.
- The 18 golden-master records are byte-unchanged; no record dir changed.
- Rubber Duck Pass: the same events fire; only derived names moved.

## done criteria

`coding_flow_topology` is a `Topology`; its events equal the old builder's under the comparator; no builder-function form remains; no record changed; the subset gate passes; `declaration.py` untouched.

## self-review checklist
- [ ] Declaration; no builder-function form; no author-typed string names.
- [ ] Old-vs-new equivalence `[]` (shown); no record changed.
- [ ] Golden master byte-unchanged; mypy --strict clean; `declaration.py` untouched.
```

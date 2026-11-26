# Sprint 386 — convert the conformance topologies (stage 5, group 6)

```yaml
---
id: 386
status: closed
status_note: 2026-11-26. Every builder-function topology in the conformance suite is now a frozen declaration.Topology. conformance.py: a shared module-level _BASIC counter Topology (reused by checks 3/5/6/9/10/12/14/16 and embedded in check 7) plus the per-check topologies (check 1 retry-enrichment with external=(ProducerFailed,); check 2 doubler; check 4 undeclared-kind; check 8 counter+noop; check 11 cascade; check 13 built-from-list; check 17 keyed producers with a raising input-builder). conformance_perf.py's _reference_topology (beater + 10 Views + 50 Triggers, five distinct named False predicates per kind so ids don't collide). Three checks read a name off the record (trigger_id/producer.kind); they now compare the declaration's derived .id/.kind — the asserted property is unchanged. Graded via the venv: substrate conformance --no-perf = 15 passed/0 failed/1 deferred/1 skipped (byte-for-byte the pre-conversion tally), with perf on 16 passed; the conformance + golden master tests pass; mypy --strict clean; no builder form; no record changed; declaration.py untouched.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Convert the conformance suite's topologies from the builder form to frozen `Topology` declarations. `conformance/conformance.py` (682 lines) builds a small topology per check — seven `def topo(b)` functions, each verifying a kernel property; `conformance/conformance_perf.py` builds the N-PERF-1 throughput topology. Convert each to a `declaration.Topology` built from typed parts, names derived or enum-pinned where a contract.

These are internal check topologies, not bundled ci topologies — no committed `ci_mode` record. The guard is the conformance suite itself: `substrate conformance` must still pass every check (the suite asserts the kernel properties these topologies exercise), plus the conformance tests. Where a check compares specific events, keep them equal.

Do NOT modify `src/substrate/declaration.py`; if a form is missing, STOP and report it.

## prerequisites

- 373 (the no-record conversion method)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Names and references"
- `src/substrate/reference/r1_ensemble.py` (card 373) and `src/substrate/topologies/code_review/__init__.py` (card 379) — the patterns
- `src/substrate/conformance/conformance.py` (the seven check topologies), `conformance/conformance_perf.py`
- how the conformance suite runs a topology (grep the check runner; `cli.py` `conformance` command)
- `src/substrate/declaration.py` (read, do not modify)
- the conformance tests (grep `conformance` under `tests/`); `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- Each conformance check topology returns a `declaration.Topology`; no author-typed string names a part; no builder-function form remains among the converted checks.
- Every conformance check still passes (the suite asserts the same kernel properties).
- No committed record changes; the 18 golden-master records stay byte-identical.
- `declaration.py` untouched.

## artifact contract

### Files created or modified
- `conformance/conformance.py`, `conformance/conformance_perf.py`; any snapshot/map a check's record comparison needs.
### Content assertions
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' src/substrate/conformance/conformance.py src/substrate/conformance/conformance_perf.py` returns nothing.
- No file under `records/` changes (`git status`).
### Command exit codes
- `.venv/bin/python -m substrate conformance --no-perf` (or the conformance test) returns 0 — every check passes.
- `.venv/bin/python -m pytest <the conformance tests> tests/test_golden_master_18_360.py` returns 0 (venv, not uv).
- `.venv/bin/mypy --strict src/substrate/conformance/` returns 0.

## observation contract

`pass_kind: functional`.
- `substrate conformance` passes every check on the converted topologies. Show the check tally.
- The 18 golden-master records are byte-unchanged; no record dir changed.
- Rubber Duck Pass: each check topology fires the same events; only derived names moved.

## done criteria

The conformance check topologies are `declaration.Topology` declarations; `substrate conformance` passes every check; no builder-function form remains among them; no record changed; the subset gate passes; `declaration.py` untouched.

## self-review checklist
- [ ] Each check topology is a declaration; no builder-function form; no author-typed string names.
- [ ] `substrate conformance` passes every check; the conformance tests pass.
- [ ] Golden master byte-unchanged; mypy --strict clean; `declaration.py` untouched.
```

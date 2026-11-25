# Sprint 379 — convert code_review and fanout_review (stage 5, group 4)

```yaml
---
id: 379
status: closed
status_note: 2026-11-25. code_review_topology and fanout_review_topology return frozen Topologies; the five reviewer kinds keep their reviewer-<role> names (pinned); fanout composes code_review as a Fragment. builder-379 converted both sources and wrote the maps + declared test but parked on a thrashed-box mypy without regenerating the records, and was killed in the process-leak cleanup. The Supervisor finished it directly on a clean box via the repo venv (not uv): mypy --strict clean (instant), the two equivalences [] (test_code_review_declared_379), then the two records regenerated scoped (only code_review + fanout_review changed). Graded: full golden master 18 + equivalence + code_review_topology + graph + topology_pressure 62 passed; reviewer-security/performance/style/correctness/clarity all on the regenerated record. The stage-5 single-version gate runs at the stage's close.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Stage 5, group 4: `code_review`, then `fanout_review`, which composes it. `code_review_topology` (`src/substrate/topologies/code_review/__init__.py`) returns the builder form today; convert it to a frozen `Topology`. Its five reviewer Producer kinds are a contract — `reviewer-security`, `reviewer-performance`, `reviewer-style`, `reviewer-correctness`, `reviewer-clarity` (tests `test_graph` and `test_topology_pressure` assert `reviewer-security`; the record names them) — so pin them to a closed enum / per-role key, derived not typed. `fanout_review_topology` (`src/substrate/topologies/applications/fanout_review.py`) composes `code_review` across a git diff; convert it to a `Topology` that composes `code_review`'s declaration as a Fragment (`Topology.as_fragment()` / the composition the design paper describes). Convert `fanout_review` after `code_review`, in this card.

Both have committed `ci_mode` records. For each, compare the converted run against the old committed record with a committed old→new derived-name map (card 359's `all_divergences` == `[]`, only derived names and `fingerprint.qualname` differing), then regenerate, scoped so no other record changes. Converting `code_review` may change `fanout_review`'s record (it composes code_review); regenerate both.

Do NOT modify `src/substrate/declaration.py` unless composition needs a form it lacks; if so, STOP and report the missing form — the Supervisor adds it once.

## prerequisites

- 373 (the conversion pattern); 374 (the Fragment/composition pattern, `natural_conversation` composing instruments)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Names and references", "Other builder declarations" (`as_fragment`)
- `src/substrate/topologies/conversation.py` and `natural_conversation/__init__.py` — the composition pattern (card 374)
- `src/substrate/topologies/code_review/__init__.py` — the engine to convert; its `DEFAULT_ROLES` and reviewer naming
- `src/substrate/topologies/applications/fanout_review.py` — the composer to convert; how it runs code_review per file
- `src/substrate/topologies/bundled.py` — `_code_review` and `_fanout_review_ci` registration, and the scoped record regen
- `src/substrate/declaration.py` — Topology, Fragment, `as_fragment` (read; modify only on a STOP-and-report)
- `tests/test_golden_master_18_360.py`, `tests/test_code_review_topology.py`, `tests/test_graph.py`, `tests/test_topology_pressure.py` — guards; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. Only derived names and `fingerprint.qualname` change, by the maps.
### Invariants
- `code_review_topology` and `fanout_review_topology` return `Topology`; the five reviewer kinds keep their `reviewer-<role>` names (enum-pinned); no author-typed string names a part; no builder-function form remains.
- `fanout_review` composes `code_review`'s declaration as a Fragment; the composed record is byte-identical under the map.
- Each record regenerates only after its name-mapped comparison is `[]`; no other record changes.

## artifact contract

### Files created or modified
- `code_review/__init__.py`, `applications/fanout_review.py`; the regenerated `code_review/records/ci_mode.record` and `fanout_review/records/ci_mode.record`; the committed name maps and `tests/test_code_review_declared_379.py`.
### Content assertions
- `grep -nE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' code_review/__init__.py applications/fanout_review.py` returns nothing.
- `reviewer-security` (and the other four roles) still appear in `code_review`'s record.
- Among records, only `code_review` and `fanout_review` change.
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py tests/test_code_review_declared_379.py tests/test_code_review_topology.py tests/test_graph.py tests/test_topology_pressure.py` returns 0.
- `uv run mypy --strict src/substrate/topologies/code_review/ src/substrate/topologies/applications/fanout_review.py` returns 0.

## observation contract

`pass_kind: functional`.
- For each of code_review and fanout_review: the converted run vs the old committed record under `all_divergences` with its name map is `[]`. Show the two results and maps.
- `reviewer-security` and the other four reviewer kinds are on code_review's regenerated record. Show it.
- Both records regenerate; the golden master passes; only those two record dirs changed.
- Rubber Duck Pass: the same events fire; only derived names moved; the reviewer contract names held.

## done criteria

`code_review_topology` and `fanout_review_topology` are `Topology` declarations, fanout composing code_review as a Fragment; the reviewer kinds keep their names; both records regenerate equivalent and pass the golden master; the subset gate passes.

## self-review checklist
- [ ] Both declarations; no builder-function form; reviewer-<role> kinds preserved.
- [ ] Two old-vs-new equivalences `[]` (shown); only the two records changed.
- [ ] Golden master, test_graph, test_topology_pressure pass; mypy --strict clean.
```

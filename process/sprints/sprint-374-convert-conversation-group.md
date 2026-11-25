# Sprint 374 — convert the conversation engine and its topologies (stage 5, group 2)

```yaml
---
id: 374
status: closed
status_note: 2026-11-25. conversation_topology and the four callers (debate, natural_conversation, prisoners_dilemma, intel_asymmetry — all packages) return frozen Topology declarations; instruments are Fragments (one Producer + a PerEvent Trigger pinned to the same enum name as the Producer kind + an optional Route), composed in natural_conversation over the unchanged instrument bodies. Speaker kinds derive speaker-<i>; the transcript View pins to transcript; round-robin Triggers derive <next-speaker>-on-turn (bijective, distinct). Builder caught an undercount in the card: natural_conversation_bare runs the same engine, so FIVE records go stale, not four — regenerated all five, scoped (git status shows only debate/intel_asymmetry/natural_conversation/natural_conversation_bare/prisoners_dilemma record dirs changed). Each equivalent to its old committed record under a committed derived-name map (all_divergences []; frame counts debate 27, PD 13, intel 33, bare 35, natural 147). Graded by re-run (quiet box 1.24): no builder-function form in the real package sources; golden master on the regenerated records + the five equivalences + conversation_topology 29 passed; the demo/instrument tests 25 passed (t.id===t.starts holds); mypy --strict clean on the correct package paths. (My grep/mypy first used debate.py etc.; they are packages — corrected.) Per-card subset gate; the stage-5 single-version gate runs at the stage's close.
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [373]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Stage 5, group 2: `conversation.py` and `instruments/`, then the topologies built on them — `debate`, `natural_conversation`, `prisoners_dilemma`, `intel_asymmetry`. `conversation_topology(...)` returns the builder form today (`Callable[[api.TopologyBuilder], None]`); the four topologies are thin callers that return whatever it returns, so converting the engine converts them. Convert `conversation_topology` to return a frozen `Topology`, with the `Instrument` NamedTuple becoming the declaration's instrument form — a Fragment holding a Producer, a `PerEvent` Trigger named as the Producer is, and an optional Route (design paper, "Other builder declarations"). Convert the `instruments/` factories (`common_ground`, `repair`) to that Fragment form. Names derive from the code or pin to a closed enum where a name is a contract. `web/app/derive/structure.ts` tags an instrument by `t.id === t.starts`, so the instrument's Producer and its PerEvent Trigger must keep deriving the same id — preserve that.

The four topologies have committed `ci_mode` records. For each, compare the converted run against the old committed record with a committed old→new derived-name map (card 359's `all_divergences` == `[]`, only derived names and `fingerprint.qualname` differing), then regenerate that record, scoped to the four so no other record changes. The golden master (card 360) then passes on the regenerated records.

## prerequisites

- 373 (the conversion pattern and `declaration._wire_kind` for dotted reserved-kind subscriptions)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Topology construction", "Names and references", "Other builder declarations" (the instrument Fragment row)
- `src/substrate/reference/r1_ensemble.py`, `r2_pipeline.py`, `r3_codesynth.py` — the converted pattern (card 373); `tests/test_reference_declared_373.py` — the old-vs-new comparison method
- `src/substrate/topologies/conversation.py` — the engine (`conversation_topology`, `Instrument`, `speakers`, `_speaker_factory`)
- `src/substrate/topologies/instruments/common_ground.py`, `instruments/repair.py` — the instrument factories
- `src/substrate/topologies/debate.py`, `natural_conversation.py`, `prisoners_dilemma.py`, `intel_asymmetry.py` — the callers
- `src/substrate/declaration.py` — Topology, Fragment, instrument form; `src/substrate/topologies/bundled.py` — how a ci_mode record is produced/regenerated (scoped regen, as card 363 did)
- `tests/test_golden_master_18_360.py` — the guard; `process/WORKING_AGREEMENT.md` — gate stack, name-pin rule

## signal contract

### Emits
No new tags. The events are the same; only derived names and `fingerprint.qualname` change, by the maps.
### Invariants
- `conversation_topology` and the four callers return `Topology`; instruments are Fragments; no author-typed string names a part; no `Callable[[TopologyBuilder], None]` form remains among them.
- Each instrument's Producer and its `PerEvent` Trigger derive the same id, so `t.id === t.starts` stays true for `structure.ts`.
- Each of the four records is regenerated only after its name-mapped comparison is `[]`; no other record changes.

## artifact contract

### Files created or modified
- `conversation.py`, `instruments/common_ground.py`, `instruments/repair.py`, `debate.py`, `natural_conversation.py`, `prisoners_dilemma.py`, `intel_asymmetry.py`.
- the four regenerated `ci_mode.record` dirs; the four committed derived-name maps and `tests/test_conversation_declared_374.py` (the old-vs-new equivalence).
### Content assertions
- `grep -rnE 'Callable\[\[.*TopologyBuilder\], None\]|def topo\(b' conversation.py debate.py natural_conversation.py prisoners_dilemma.py intel_asymmetry.py` returns nothing.
- Among records, only the four named `ci_mode.record` dirs change (`git status`).
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py tests/test_conversation_declared_374.py` plus the four topologies' own tests returns 0.
- `uv run mypy --strict src/substrate/topologies/conversation.py src/substrate/topologies/instruments/ src/substrate/topologies/debate.py src/substrate/topologies/natural_conversation.py src/substrate/topologies/prisoners_dilemma.py src/substrate/topologies/intel_asymmetry.py` returns 0.

## observation contract

`pass_kind: functional`. The real path: the four topologies run on the real `Runtime` as declarations.
- For each of the four: the converted run vs the old committed record under `all_divergences` with its name map is `[]`. Show the four results and the four maps.
- The four records regenerate; the golden master passes on them; only those four record dirs changed.
- An instrument's Producer id equals its Trigger's `starts` (the `structure.ts` rule). Show it for one converted instrument.
- Rubber Duck Pass: the same events fire; narrate that only the derived names moved, pinned by the maps.

## done criteria

`conversation_topology`, the two instruments, and the four topologies are declarations/Fragments; each of the four records is regenerated equivalent under the comparator and passes the golden master; `t.id === t.starts` holds for instruments; no builder-function form remains among them; the subset gate passes.

## self-review checklist
- [ ] Engine, instruments and four callers are declarations/Fragments; no builder-function form left; no author-typed string names.
- [ ] Four old-vs-new equivalences are `[]` (shown); only the four records changed.
- [ ] Instrument id derivation keeps `t.id === t.starts`.
- [ ] Golden master passes; mypy --strict clean.
```

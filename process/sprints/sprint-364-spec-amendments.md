# Sprint 364 — specification amendments (sequence stage 2)

```yaml
---
id: 364
status: closed
status_note: 2026-11-24. New spec drafts with the locked drafts byte-unchanged: product docs/specs/product_spec/draft8.md, technical draft6.md, design draft2.md, kernel kernel_spec/v17.md (v17 not v16 — v16 is reserved by v16_reconciliation_note.md for the lifecycle-payload work). Each states nine pieces (Producer, Event, Bus, View, Predicate, Trigger, Route, TerminationPolicy, run record; Bus among them; Topology is the arrangement) and topology-as-frozen-declaration; the contradicted sentences (F-API-2 factory-function, the Trigger tuple, per-instance factories/start(input), subscription by Producer id, the free inspection functions, CLI imports only substrate.api) are rewritten in the new drafts. Vocabulary bumped v0.4 → v0.5 through typed proposals in process/signals/proposals.json (Topology and Trigger redefined, RunRecord and the nine pieces, new Fragment/Initial/Body/Join), process/signals/0.5.json + 0.5-rationale.md written, current.json symlink repointed; v0.4 retained. Nine-count made true in docs/README.md, docs/tutorial.md, docs/design/ui-design-handoff.md, docs/swebench/swebench-solver-design.md, src/substrate/cli.py, src/substrate/projections/inspect.py. My card wrongly named "technical" as the third redraft; the design paper says kernel — the kernel draft was added on a second pass. Graded by re-run: scripts/ci_local.sh 1870 passed, conformance green in all three envs (nothing pinned to the old version broke); the sole failure was the known orthogonal non-deterministic test test_realmodel_background_bash_103. No code behaviour changed (cli.py and inspect.py edits are docstring/comment only).
phase: substrate-refactor-spec-amendments (sequence stage 2)
pass_kind: content
depends_on: []
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

The locked specs describe the old shape; the refactor's code stages (3+) build the new shape; the project's rule is the spec wins when code and prose disagree. So the spec is corrected first, in new drafts, before any code moves. Every change here is known — the design paper enumerates them — and needs no outside input. Nothing in `src/` changes except the two files named in the nine-count sweep. substrate-ui does not change.

New drafts are new files; the locked drafts (`draft7.md`, `draft5.md`, `draft1.md`) are left exactly as they are. Copy each forward to its next number and make the known edits there.

### The known edits

New drafts of the product, technical, and design specs assert:
- a topology is a frozen, validated declaration built from typed parts — not a factory function handed a `TopologyBuilder` (product spec `draft7.md:563` F-API-2 is the line that says the old thing);
- names are derived from the code or pinned by a closed enum, not typed in as strings;
- there are **nine** pieces (Producer, Event, Bus, View, Predicate, Trigger, Route, TerminationPolicy, run record), the Bus among them — not eight (product spec `draft7.md:87,89` "## 0.2 The eight words" / "eight primitives"; design spec `draft1.md:75`; `docs/README.md:25`);
- the typed `Record` read surface returns.

The new drafts amend the specific text the design contradicts:
- the Trigger carries a `producer_factory` in its tuple;
- per-instance factories and `start(input)`;
- the builder is the vocabulary;
- subscription by Producer id;
- the free inspection functions;
- the CLI imports only `substrate.api`.

The vocabulary change goes through the kit, never inline: typed proposals in `process/signals/proposals.json` and a version bump from v0.4 — redefine Topology and Trigger, add `RunRecord` and the nine pieces, and add new entries for Fragment, Initial, Body, Join. Follow `grammar/PRINCIPLES.md`'s eight-proposal taxonomy; write the rationale doc for the new version; keep v0.4 as the locked audit trail.

The nine-count is made true in the six files the done-criterion names: `docs/README.md`, `docs/tutorial.md` (already says nine), `docs/design/ui-design-handoff.md`, `docs/swebench/swebench-solver-design.md`, `cli.py`, `src/substrate/projections/inspect.py`.

## prerequisites

- none (first card of stage 2; independent of stages 0 and 1)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit (first session, read in full), especially `grammar/PRINCIPLES.md` (the eight proposal kinds) and `grammar/BOOTSTRAP.md`
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` — stage 2
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — the target; its "Types for the nine pieces", "Number of pieces", "Topology construction", "Names and references" sections are the source of every edit
- the three locked specs to copy forward: `docs/specs/product_spec/draft7.md` (+ its amendment files), `docs/specs/technical_spec/draft5.md` (+ `draft5_amendment_A1.md`), `docs/specs/design_spec/draft1.md`
- `process/signals/current.json` (→ `0.4.json`), `process/signals/0.4-rationale.md`, `process/signals/proposals.json`
- `process/WORKING_AGREEMENT.md` — the gate stack, the no-in-place-edits rule

## signal contract

### Emits
No runtime tags. The vocabulary itself changes: new proposals ratified and a version bump, recorded in `proposals.json` and the new rationale doc.
### Invariants
- The locked drafts and v0.4 are not edited; new drafts and a new vocabulary version carry every change.
- Every vocabulary change is a typed proposal of one of the eight kinds, with a stated ground; none is inline.

## artifact contract

### Files created or modified
- new drafts: `docs/specs/product_spec/draft8.md`, `docs/specs/technical_spec/draft6.md`, `docs/specs/design_spec/draft2.md` (next number each; the builder confirms the next free number per folder).
- `process/signals/<next>.json` and `<next>-rationale.md`; `process/signals/proposals.json` updated; `process/signals/current.json` symlink repointed.
- edited for the nine-count: `docs/README.md`, `docs/design/ui-design-handoff.md`, `docs/swebench/swebench-solver-design.md`, `cli.py`, `src/substrate/projections/inspect.py`.
### Content assertions
- Each new spec draft states nine pieces and a topology as a frozen declaration; the old drafts still state eight and are unchanged on disk.
- `grep -rniE 'eight (primitiv|word|piece)' docs/README.md docs/specs/*/draft8.md docs/specs/*/draft6.md docs/specs/*/draft2.md` returns nothing in the new drafts and the README.
- The six nine-count files say nine; `cli.py` and `projections/inspect.py` compile.
- The new vocabulary version holds the ratified proposals; v0.4 is retained.
### Command exit codes
- `scripts/ci_local.sh` returns 0 (the two touched `src` files still pass ruff, mypy --strict, and the suite; a content stage must not break the gate). The Supervisor concludes this.

## observation contract

`pass_kind: content`. No runtime behaviour changes; the signal trace is narrated.
- Show the diff of each "eight → nine" edit and each contradicted sentence rewritten, old draft beside new.
- Show the vocabulary proposals added to `proposals.json` and the version bump, each proposal naming its kind and ground.
- Rubber Duck Pass: the stage emits no runtime signals; narrate that the only vocabulary motion is the ratified proposals, listed, with v0.4 retained.

## done criteria

New product, technical, and design spec drafts exist stating nine pieces and topology-as-declaration, with the old drafts untouched; the vocabulary is bumped with the typed proposals ratified; `docs/README`, `docs/tutorial.md`, `docs/design/ui-design-handoff.md`, `docs/swebench/swebench-solver-design.md`, `cli.py` and `projections/inspect.py` say nine; the gate stack passes.

## self-review checklist
- [ ] Locked drafts and v0.4 untouched; new drafts and new version carry the changes.
- [ ] Every vocabulary change is a typed proposal with a ground; none inline.
- [ ] The six nine-count files say nine; no new draft says eight.
- [ ] `scripts/ci_local.sh` passes.

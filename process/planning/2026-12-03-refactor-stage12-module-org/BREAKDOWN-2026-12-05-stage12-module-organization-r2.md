# Stage 12 — module organization: breakdown, round 2

2026-12-05. The round-1 breakdown (`BREAKDOWN-2026-12-03-stage12-module-organization.md`, 52 lines) named Mikado-order categories, not files. This round enumerates every current file under `src/substrate/`, names its r4:902-940 destination, flags the open design questions, and lists the Mikado-ordered chain of moves. The target is r4 as written. Layout B is retired (BLACKBOARD 2026-12-05 user reversal).

## 1. Current `src/substrate/` top level → r4 destination

| Current | r4 destination | Status |
|---|---|---|
| `__init__.py` | re-exports Producer Event Bus View Predicate Trigger Route TerminationPolicy Record Topology Fragment Initial Runtime (r4:903-904) | pending content update at the chain's end |
| `__main__.py` | stays (r4 silent; CLI entry point) | keep |
| `_daemon.py` | `cli/daemon_client.py` (r4:542 "move into cli/") | move |
| `api.py` | removed (Architect-gated; r4:583-598) | last |
| `app.py` | removed (Architect-gated; r4:600-606) | last |
| `composition.py` | stays at top level (r4:926) | keep |
| `declaration.py` | split per r4:906-921 OR kept per stage-3 deviation — SEE Q1 | gated on Q1 |
| `failure.py` | folds into `kernel/errors.py` + per-topology failure Decorators (r4:688-697) | fold |
| `home.py` | removed when `bundles.py` moves (r4:579 "`home.py` exists as a separate module only so `bundles` need not import `api`; it stops being needed when `bundles` moves") | remove-at-move |
| `interpreter.py` | `cli/interpreter.py` (r4:542 "move into cli/") | move |
| `joins.py` | stays at top level (r4:925) | keep |
| `lifecycle.py` | folds into `kernel/event.py` (r4:906 "Event, ProducerRef, one typed Struct per lifecycle event") per Q1 | gated on Q1 |
| `manifest.py` | folds into `kernel/topology.py` (r4:913-914 "the manifest") per Q1 | gated on Q1 |
| `protocols.py` | folds into kernel pieces per Q1 | gated on Q1 |
| `termination.py` | stays at top level (r4:923) | keep |
| `testing.py` | stays at top level (r4:929) | keep |
| `types.py` | folds into `kernel/event.py` per Q1 | gated on Q1 |
| `views.py` | stays at top level (r4:922) | keep |
| MISSING: `predicates.py` | r4:924 ("completed, count_at_least, the common forms and the combinators"); source currently in `declaration.py` + `kernel/policies.py` + inline predicates | create at chain's end |
| MISSING: `record.py` | r4:927 ("Record, the typed read model; inspection queries as methods; attach"); source currently in `kernel/record/*.py` + `projections/*.py` | create at chain's end |
| MISSING: `replay.py` | r4:928 ("replay levels"); source currently in `projections/replay.py` | create at chain's end |

## 2. Current subpackages → r4 destination

### `kernel/` (r4:905-921, 14 piece files + `log/`)

| Current | r4 destination | Status |
|---|---|---|
| `kernel/__init__.py` | stays | keep |
| `kernel/bus.py` | `kernel/bus.py` (r4:915) | keep |
| `kernel/constants.py` | `kernel/constants.py` (r4:920) | keep |
| `kernel/encoding.py` | `kernel/encoding.py` (r4:918) | keep |
| `kernel/errors.py` | `kernel/errors.py` (r4:919, one hierarchy + `ErrorInfo`) | keep (absorb `failure.py`) |
| `kernel/policies.py` | split: `kernel/termination.py` (r4:912 TerminationPolicy, Decision) + top-level `termination.py` recipes (r4:923) | split gated on Q1 |
| `kernel/runstate.py` | dissolves into its owners (r4:471-477; stage 4 already did part of this) | verify + remove |
| `kernel/runtime.py` | `kernel/runtime.py` (r4:917) | keep |
| `kernel/supervisor.py` | `kernel/supervisor.py` (r4:916) | keep |
| `kernel/topology.py` | `kernel/topology.py` (r4:913-914, Fragment + Topology + subscription index + manifest) | keep (absorb `manifest.py` + Topology parts of `declaration.py`) |
| `kernel/triggers.py` | `kernel/trigger.py` (r4:910, singular) | rename gated on Q1 |
| `kernel/record/` | `kernel/log/` (r4:921, writer/framing/segments/blobstore/locking/sidecar) | rename |
| MISSING: `kernel/event.py` | r4:906; source: `types.py` + `lifecycle.py` | create gated on Q1 |
| MISSING: `kernel/producer.py` | r4:907 (`Producer[In, Out]`, `Body[In, Out]`); source: `declaration.py` + `protocols.py` | create gated on Q1 |
| MISSING: `kernel/view.py` | r4:908 (`View[T]`); source: `declaration.py` + `protocols.py` | create gated on Q1 |
| MISSING: `kernel/predicate.py` | r4:909 (`Predicate[E]`); source: `declaration.py` + `protocols.py` | create gated on Q1 |
| MISSING: `kernel/route.py` | r4:911 (`Route[E, S]`); source: `declaration.py` | create gated on Q1 |

### `cli/` (r4:939, one module per command group)

Already a package. Keep. Absorbs `_daemon.py` and `interpreter.py`.

### `conformance/`, `language/`, `assay/`, `models/`

Stay. r4:937-938 keeps `assay/` and `conformance/`; r4:930 keeps `models/`; `language/` stays per r4:936.

### `tools/`

Landed sprint 527 per r4:931. Keep.

### `projections/`

r4:811-819 folds inspection queries into `Record` methods at top-level `record.py`. `projections/__init__.py`, `graph.py`, `inspect.py`, `narrate.py`, `replay.py` → fold into `record.py` + `replay.py` at top level.

### `reference/`

r4:934 says topologies/ holds "one package per topology". The three reference topologies (`r1_ensemble.py`, `r1_ensemble_declared.py`, `r2_pipeline.py`, `r3_codesynth.py`, `walkthrough.py`) are topologies. r4 silent on whether they live under `topologies/reference/` or each as its own `topologies/r1_ensemble/` etc. OPEN Q2.

`reference/_models.py` holds `DeterministicResponder` + `Responder` + `call_responder`. These are models/adapters; move to `models/`.

### `session/` (currently 4 files post sprints 527-529)

Target per r4:932-933: one top-level `session/` package holding BOTH the service AND the session topology. All of `topologies/session/`'s contents move here. See §3 below.

### `topologies/`

Keep. `topologies/session/` moves to top-level `session/` in full (service AND topology together, per r4:932-933). Reference topologies move in per Q2 resolution. `bundled.py` stays (r4:556 "The registry of named topologies; destination `topologies/__init__.py`" — merge into `topologies/__init__.py`).

## 3. `src/substrate/topologies/session/` → `src/substrate/session/` (unified package)

Every entry moves. Destinations are all under the new top-level `session/`.

| Current | r4 destination | Depends on |
|---|---|---|
| `__init__.py` (holds `session_topology`) | `session/__init__.py` (merged with current top-level session/__init__.py) | — |
| `bundles.py` + `bundles/` | `session/bundles.py` + `session/bundles/` | `naming.py` moves |
| `ci.py` | `session/ci.py` | — |
| `config.py` | `session/config.py` | — |
| `context_slice.py` | `session/context_slice.py` | — |
| `context_windows.py` | `session/context_windows.py` | — |
| `environment.py` | `session/environment.py` | — |
| `handoff.py` | `session/handoff.py` | — |
| `interrupt_fragment_producer.py` | `session/interrupt_fragment_producer.py` | — |
| `language_lines.py` | `session/language_lines.py` | — |
| `language_producer.py` | `session/language_producer.py` | — |
| `language_view.py` | `session/language_view.py` | — |
| `mcp_channel.py` | `session/mcp_channel.py` | — |
| `model_class.py` | `session/model_class.py` | — |
| `naming.py` | `session/naming.py` | — |
| `prompts/` | `session/prompts/` | — |
| `record.py` | `session/record.py` | — |
| `records/` | `session/records/` (committed-record fixtures) | — |
| `registry.py` | `session/service.py` per r4:554 | registry rename is Architect-gated (public-path change) — keep `registry.py` name for now; rename later |
| `roles.py` | `session/roles.py` | — |
| `run.py` (holds `RunSpec`, `compose_run`, `first_message`) | `session/run.py` | r4:576 cure #3 reshape (session_topology takes finished fragment) can bundle with move |
| `runs/` | `session/runs/` | r4:577 end-of-session callback cure (cure #4) can bundle with move |
| `session_prompt_producer.py` | `session/session_prompt_producer.py` | — |
| `skills.py` + `skills/` | `session/skills.py` + `session/skills/` | — |
| `structs.py` | `session/structs.py` | — |
| `transcript.py` | `session/transcript.py` | — |
| `turn.py` | `session/turn.py` | — |
| `views.py` | `session/views.py` | — |
| `vocabulary.py` | `session/vocabulary.py` | — |
| `workspace.py` | `session/workspace.py` | — |

Post-move: `topologies/session/` directory is gone. The bundled-registry at `topologies/__init__.py:47` (`from .session.ci import ci_session_topology`) repoints to `from substrate.session.ci import ci_session_topology`.

## 4. Open design questions (settled by resolve-and-record before the dependent moves dispatch)

**Q1. Per-piece kernel file split (r4:906-921) vs today's consolidated form.** r4 names 14 kernel files. Current kernel holds 8 + `record/`. Stage 3 (REVIEW-2026-11-26 §Finding 11) landed types in one `declaration.py` and left kernel pieces consolidated (bus, supervisor, topology, runtime, triggers, policies, encoding, errors, constants, runstate). **Resolution:** follow r4 literally. Split `declaration.py` into `kernel/event.py` + `kernel/producer.py` + `kernel/view.py` + `kernel/predicate.py` + `kernel/trigger.py` (renaming `triggers.py` accordingly) + `kernel/route.py`. Split `kernel/policies.py` into `kernel/termination.py` + top-level `termination.py` recipes. Fold `lifecycle.py` + `types.py` + `protocols.py` into their r4 destinations. Grounds: project — r4:902-940 is the named final state; the user has stated no deviation from r4. SDD — hard rule 1 (never edit foundations; r4 is the project's design canon). Practice — the design paper's own Model-to-code correspondence test at r4:47 ("take a word from the model and find the thing in the code that carries that name and has that shape") requires the per-piece split to pass.

**Q2. Where do the three reference topologies live?** r4:934 says `topologies/` holds "one package per topology". Reference topologies are topologies. **Resolution:** each reference topology becomes a package under `topologies/`: `topologies/r1_ensemble/`, `topologies/r2_pipeline/`, `topologies/r3_codesynth/`. `reference/walkthrough.py` folds into one of them or into `topologies/_shared/` per its content (verify at move time). `reference/_models.py` moves to `models/`. The `reference/` top-level directory goes.

**Q3. `substrate.api` lazy `__getattr__` for bundles after bundles moves.** Today it reaches `substrate.topologies.session.bundles`; after the move it reaches `substrate.session.bundles`. The main contract's `ignore_imports` entry updates. The api.py removal is Architect-gated (last); until then the lazy getattr stays with the updated path.

## 5. Mikado-ordered move chain

Ordered so every move has its prerequisites already landed. Each link is one direct commit (not a sprint card) unless flagged; gates (`lint-imports` + `mypy` + the targeted suite) run at the end of each link.

### Link A — Fold-in root modules into kernel pieces (Q1 resolution)

A1. Split `declaration.py` into `kernel/event.py` (lifecycle Structs from `lifecycle.py` + `types.py`'s Event), `kernel/producer.py` (`Producer`, `Body`), `kernel/view.py`, `kernel/predicate.py`, `kernel/trigger.py` (rename `kernel/triggers.py`), `kernel/route.py`. Each file created; `declaration.py` becomes a pure re-export shim at top level until every importer migrates; then shim removed.

A2. Split `kernel/policies.py` into `kernel/termination.py` (TerminationPolicy, Decision) + absorb into top-level `termination.py` (recipes). Delete `kernel/policies.py` via `git mv`-and-rewrite.

A3. Fold `protocols.py` symbols into the kernel piece files (`Producer`, `View`, `Predicate`, etc.). Remove `protocols.py`.

A4. Fold `types.py` + `lifecycle.py` into `kernel/event.py`. Remove top-level files.

A5. Fold `manifest.py` into `kernel/topology.py`. Remove.

A6. Fold `failure.py` into `kernel/errors.py` + per-topology Decorator surface. Remove.

A7. Resolve `kernel/runstate.py` — stage 4 dissolved most; verify every field is on its owner and remove.

### Link B — Non-topology movers under `topologies/` leave

B1. `topologies/bundled.py` → fold into `topologies/__init__.py` per r4:556. Remove.

B2. `topologies/conversation.py` + `topologies/instruments/` → `topologies/_shared/` per r4:557-558.

### Link C — `cli/` absorbs root modules

C1. `_daemon.py` → `cli/_daemon.py` (or `cli/daemon_client.py`). Update importers.

C2. `interpreter.py` → `cli/interpreter.py`. Update importers.

### Link D — `topologies/session/` → `substrate/session/` (unified package, §3)

One atomic chain. The 33 entries in `topologies/session/` all move. Importers across both repos repoint. The bundled-registry line in `topologies/__init__.py:47` repoints. r4:576 (RunSpec cure, bundled with `run.py` + `runs/` move) and r4:577 (end-of-session callbacks, bundled with `registry.py` move) land in the same chain. This link may run as a card because it carries the two cycle cures (judgment), not just moves.

### Link E — Top-level standard modules completed

E1. `predicates.py` created at top level. Source: predicate combinators from `declaration.py` (now kernel) + `kernel/policies.py`'s predicate side. Re-exports from `kernel/predicate.py`.

E2. `record.py` created at top level. Source: `kernel/record/*.py` (writer stays in kernel as `kernel/log/`; reader + inspection queries from `projections/` fold here).

E3. `replay.py` created at top level. Source: `projections/replay.py`.

E4. Fold `projections/__init__.py` + `graph.py` + `inspect.py` + `narrate.py` into methods of `Record` in `record.py` per r4:811-819.

E5. `projections/` directory removed.

### Link F — Kernel's `record/` → `log/`

F1. `git mv src/substrate/kernel/record src/substrate/kernel/log`. Update importers.

### Link G — Reference topologies disposition (Q2)

G1. Each of `reference/r1_ensemble.py`, `r2_pipeline.py`, `r3_codesynth.py` becomes `topologies/r1_ensemble/__init__.py`, etc. `reference/walkthrough.py` folds per its content. `reference/_models.py` → `models/`.

G2. `reference/` directory removed.

### Link H — `home.py` removal

H1. After bundles moved (Link D) and no caller needs `substrate_home` indirectly through `home.py`, remove `home.py`. Any caller reaches `substrate.api.substrate_home`.

### Link I — `substrate/__init__.py` final export surface

I1. Top-level `__init__.py` exports the 12 primitive types per r4:903-904. Confirm every exported name resolves from its new home.

### Link J — Architect-gated (LAST, separate decision)

J1. `api.py` + `app.py` removal.

J2. `_internal` modules + import contract that forbids them outside the owning layer.

J3. 2.0.0 release.

## 6. Done-when for stage 12

- Every file listed in §1 and §2's "r4 destination" column sits at that destination.
- No file at top level that is not in r4:902-940 (except `__init__.py`, `__main__.py`, `py.typed`).
- `kernel/` holds the 14 piece files per r4:906-921 plus `log/`.
- `topologies/session/` does not exist; `substrate/session/` holds the unified session package.
- `projections/` does not exist.
- `reference/` does not exist.
- Three import contracts kept: 3 kept, 0 broken.
- Every record on disk byte-identical.
- Both repos' full suites green.
- Stage 13 (code style, SEQUENCE:253-261) dispatches next.

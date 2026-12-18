# DECK: pass 1, chunk 2 — `src/substrate/record/`

*2026-12-17. Checklist items A, B4 and C for the 17 tracked files under `src/substrate/record/`, card numbers 339–368. Written against substrate `fbddbee4` (cards 001–228 built and committed) and substrate-ui `ca6087b5`. Every card was typed by this supervisor; no program wrote, laid out or filled any part of one, and no other agent was started. `process/BLACKBOARD.md` was not written; the settlements below are the record.*

**State: 30 cards written (339–368). Two further cards are needed and are listed as rows R-a and R-b, not written, because the block ends at 368; 369 onward belong to another writer's block, so the rows carry no number until the reviewing supervisor assigns one.**

## Inventory

### Files read in full (K4)

The governing documents: `DIRECTIONS-2026-12-16.md`, `PLAN-2026-12-16-refactor-direction-r4.md`, `PROCESS-2026-12-16-pass-to-sprint-cards-r4.md`, `../sdd-kit-3/AGENTS.md`, `../sdd-kit-3/templates/SPRINT_CARD.md`, `pass-1/CHUNKS.md`, and `pass-1/DECK-chunk-1.md` lines 1–94 (header, "Edited under direction 25", the layout, "Settled" 1–16, "What the next card-writing session reads first", the gap-B card section); `pass-1/cards/sprint-010-topology-exceptions-module.md` for the house form.

The 17 chunk files, each in full: `record/__init__.py`, `blobstore.py`, `framing.py`, `inputs.py`, `live.py`, `locking.py`, `read_model.py`, `record_reader.py`, `record_writer.py`, `replay.py`, `sidecar.py`, `projections/__init__.py`, `projections/divergence.py`, `projections/graph.py`, `projections/narration.py`, `projections/provenance.py`, `projections/summary.py`.

Files outside the chunk that a card changes, each in full: `src/substrate/__init__.py`, `src/substrate/exceptions.py`, `src/substrate/runtime/execution.py`, `src/substrate/runtime/producer_input.py`, `src/substrate/cli/__init__.py`, `src/substrate/cli/inspect.py`, `src/substrate/cli/resume.py`, `src/substrate/cli/run.py`, `src/substrate/conformance/record_checks.py`, `pyproject.toml`, `tests/kernel/test_error_hierarchy.py`, `tests/kernel/test_locking.py`, `tests/kernel/test_input_check.py`, `tests/kernel/test_robustness_storage_and_cooldown.py`, `tests/kernel/test_append_at_rest.py`, `tests/record/test_framing.py`, `tests/record/test_read_range.py`, `tests/record/test_record_writer.py`, `tests/record/test_unsupported_frame_version.py`, `tests/record/test_topology_manifest.py`, `tests/record/test_damage_inside_a_record.py`, `tests/record/test_record_integrity.py`, `tests/record/test_record_read_model.py`, `tests/record/test_graph.py`, `tests/record/test_inspect.py`, `tests/record/test_replay.py`.

Read at one fact only: `src/substrate/runtime/__init__.py` (the lazy construction, lines 9–68); `src/substrate/runtime/lifecycle_events.py`, `termination/policy.py`, `view.py`, `event.py`, `limits.py`, `names.py`, `encoding.py`, `embedded.py` (their import lines only, for Settled R4); `process/WORKING_AGREEMENT.md` lines 63, 88, 121–124, 153 (`grep`); `docs/api.md` lines 379, 419, 668, 700–760 (`grep`).

### Searches (all at substrate `fbddbee4`, from the repository root)

**S1, zero-byte files.** `git ls-files src/substrate/record | while read f; do [ -s "$f" ] || echo "$f"; done` — prints nothing.

**S2, `__init__.py` without an import and an `__all__`.** `for f in $(git ls-files 'src/substrate/record/*__init__.py'); do grep -qE '^(from|import) ' "$f" && grep -q '__all__' "$f" || echo "$f"; done` — prints `src/substrate/record/__init__.py` and `src/substrate/record/projections/__init__.py`. Both hold the licence header and a docstring only.

**S3, exception classes outside an exceptions module.** `git grep -nE '^class [A-Za-z_]+\(.*(Error|Exception)\)' -- 'src/substrate/record/*.py'` — prints `src/substrate/record/replay.py:47:class ReplayError(SubstrateError):`.

**S3b, record-only classes in the root exceptions module.** For each class of `src/substrate/exceptions.py`: `git grep -lw <Name> -- 'src/*.py'` (who names it), then `git grep -nE "raise (FrameTooLargeError|TornFrameError|CRCMismatchError|SegmentDamagedError|RecordIncompleteError|RecordGapError|UnsupportedFrameVersion|FsyncError|BusLockedError|UnsupportedPlatformError|InputTypeError|ProducerNotFound|SequenceOutOfRange)" -- 'src/*.py' | grep -v '^src/substrate/record/'` — prints only `src/substrate/runtime/producer_input.py:27: raise InputTypeError(`. So twelve classes are raised only under `record/`; `InputTypeError` is not record-only; `ReentrantAppendError` is raised by `bus.py`.

**S4, module docstrings citing markers.** For each `git ls-files 'src/substrate/record/*.py'`: `python3 -c "import ast,sys,re;d=ast.get_docstring(ast.parse(open(sys.argv[1]).read())) or '';m=re.findall(r'(?i)stage [0-9]+|sprint [0-9]+|§[0-9.]*|round [0-9]+|wave|decision|amendment|amended|\br[0-9]+\b|\bD-[0-9]+|F-[A-Z]+-[0-9]+|N-PORT-[0-9]+|K[0-9]{3}|BLACKBOARD|technical spec|technical §|design spec',d);print(sys.argv[1], sorted(set(m)))" "$f"`. Output:

```
record/__init__.py []
record/blobstore.py ['technical spec', '§17', '§3.7']
record/framing.py ['technical spec', '§3.3']
record/inputs.py ['F-PROD-3', 'K261', 'K267', 'amended', 'technical §']
record/live.py ['F-CLI-5', 'F-OBS-6', 'F-PERS-4', 'technical §', '§3.3']
record/locking.py ['N-PORT-1', 'technical spec', '§11']
record/projections/__init__.py ['D-8']
record/projections/divergence.py ['D-8']
record/projections/graph.py []
record/projections/narration.py []
record/projections/provenance.py ['decision']
record/projections/summary.py []
record/read_model.py ['r4', 'stage 10']
record/record_reader.py ['technical spec', '§3', '§3.5', '§5']
record/record_writer.py ['BLACKBOARD', 'design spec', 'technical spec', 'technical §', '§3', '§3.1', '§3.2', '§5']
record/replay.py ['BLACKBOARD', 'D-5', 'decision', 'technical §']
record/sidecar.py ['F-OBS-6', 'technical §', '§3.8', '§6.4']
```

`provenance.py`'s "decision" is the function name `decisions_between`, not a citation; not an instance. `inputs.py` also cites "sprints 049, 052, 053" (the regex's `sprint [0-9]+` misses the plural; found by reading).

**S5, paths named in docstrings that do not exist.** `python3 -c "...re.findall(r'[\w/]+\.py|\b[a-z_]+\.[a-z_]+\b', d)..."` on the four long docstrings, then `ls` of each: `read_model.py` names `lifecycle.py` and `types.Event`; `replay.py` names `inspect.view_at`; `inputs.py` names `kernel/producer_input.py`. None of `src/substrate/lifecycle.py`, `types.py`, `inspect.py`, `kernel/` exists.

**S6, part code outside its part's home.** By reading the 17 files (A4): `record/inputs.py` holds `check_input`, the Producer input check; it writes and reads no record, and its one library caller is `src/substrate/runtime/producer_input.py:15,24` (`git grep -nE "record\.inputs|check_input" -- '*.py'` prints that file and `tests/kernel/test_input_check.py:11`).

**S7, naming against PEP 8.** By reading: class, function and module names are CapWords and snake_case throughout. Three public exception names lack the `Error` suffix PEP 8 asks of an exception that is an error: `UnsupportedFrameVersion`, `ProducerNotFound`, `SequenceOutOfRange`. Settled R5 records why no card renames them.

**S8, importers.** `git grep -nE "(from (substrate|\.+)exceptions import|substrate\.exceptions)" -- '*.py' | grep -v '^src/substrate/record/'` (23 lines; the ones naming a record class are the O and T instances); `git grep -n ReplayError -- '*.py'`; in substrate-ui, `git grep -nE "substrate\.record|substrate\.exceptions" -- '*.py' | grep -vE '^(_deprecated|runs|process)/'` prints five lines, all `substrate.record.replay` (`assert_replayable`, 4 files) or `substrate.record.record_reader` (`substrate_boundary.py:132`); no card moves either path. `research/` and `scripts/` import neither.

**S9, NOTE comments.** None of the 17 files holds one.

### Instances, in import-graph order (leaves first)

| Id | Where | What |
|---|---|---|
| E1–E12 | `src/substrate/exceptions.py:23-100` | the twelve record-only classes in the root module: `FrameTooLargeError`, `TornFrameError`, `CRCMismatchError`, `SegmentDamagedError`, `RecordIncompleteError`, `RecordGapError`, `UnsupportedFrameVersion`, `FsyncError`, `BusLockedError`, `UnsupportedPlatformError`, `ProducerNotFound`, `SequenceOutOfRange` (S3b; deck chunk 1, Settled 4) |
| E13 | `record/replay.py:47` | `ReplayError` outside an exceptions module (S3) |
| I1–I9 | `blobstore.py:20`, `framing.py:33`, `live.py:36`, `locking.py:21`, `read_model.py:43`, `record_reader.py:18`, `record_writer.py:35`, `replay.py:39`, `projections/provenance.py:14` | record modules importing record exceptions from the root module |
| O1, O2 | `src/substrate/__init__.py:17-36`, `:97` | the root imports the record exceptions and `ReplayError` from their old places |
| O3–O6 | `cli/__init__.py:11`, `cli/inspect.py:11`, `cli/resume.py:13`, `cli/run.py:14` | importers in `cli` |
| O7 | `conformance/record_checks.py:15` | importer in `conformance` |
| O8 | `runtime/execution.py:17` | importer in the runtime (chunk 1's file) |
| T1–T15 | `tests/kernel/test_error_hierarchy.py:6-17`, `tests/record/test_replay.py:20`, `tests/kernel/test_locking.py:7`, `test_robustness_storage_and_cooldown.py:7`, `test_append_at_rest.py:21`, `tests/record/test_damage_inside_a_record.py:13`, `test_framing.py:10`, `test_graph.py:8`, `test_inspect.py:20`, `test_read_range.py:13`, `test_record_integrity.py:21`, `test_record_read_model.py:24`, `test_record_writer.py:8`, `test_topology_manifest.py:16`, `test_unsupported_frame_version.py:11` | test importers of the record exceptions |
| P1 | `record/inputs.py` | `check_input`, Producer code in the record package (S6) |
| P2 | `tests/kernel/test_input_check.py:11` | importer of `substrate.record.inputs` |
| Z1 | `record/__init__.py` | header and docstring only (S2) |
| Z2 | `record/projections/__init__.py` | header and docstring only (S2) |
| D1 | `record/__init__.py:3-5` | docstring, a three-line list; replaced by Z1's card |
| D2 | `projections/__init__.py:3-5` | cites D-8; replaced by Z2's card |
| D3 | `inputs.py:3-16` | cites §8.3, F-PROD-3, K267, K261, sprints, a missing path; goes with the module |
| D4–D13 | `blobstore.py:3-11`, `framing.py:3-21`, `live.py:3-25`, `locking.py:3-11`, `read_model.py:3-23`, `record_reader.py:3-8`, `record_writer.py:3-22`, `replay.py:3-26`, `sidecar.py:3-22`, `projections/divergence.py:3-5` | docstrings citing spec sections, requirement ids, decisions, stage, BLACKBOARD or missing paths (S4, S5) |
| N1–N3 | `UnsupportedFrameVersion`, `ProducerNotFound`, `SequenceOutOfRange` | public exception names without `Error` (S7); no card, Settled R5 |

Order: the record's exceptions module (339, 340) is a leaf every record module and importer needs, so it comes first; importers move next, record modules before the root, `cli`, `conformance`, runtime and tests (341–357); the old places go once nothing imports them (358). The inputs chain (359–361) is independent of the exceptions chain. The package statements (362, 363) come after both, so the record package's `__init__` imports only final homes. Docstrings come last (364–368), each after the card that changes the same file's imports, quoting the file as that card leaves it.

## The cards

| Card | Slug | Kind | Files | Prerequisites |
|---|---|---|---|---|
| 339 | record-exceptions-module | move | `record/exceptions.py` (new), `exceptions.py` | none |
| 340 | replay-error-into-record-exceptions | fold | `record/exceptions.py`, `record/replay.py` | 339 |
| 341 | blobstore-and-framing-import-record-exceptions | retarget | `record/blobstore.py`, `record/framing.py` | 339 |
| 342 | live-and-locking-import-record-exceptions | retarget | `record/live.py`, `record/locking.py` | 339 |
| 343 | read-model-and-record-reader-import-record-exceptions | retarget | `record/read_model.py`, `record/record_reader.py` | 339 |
| 344 | record-writer-and-replay-import-record-exceptions | retarget | `record/record_writer.py`, `record/replay.py` | 339, 340 |
| 345 | provenance-imports-record-exceptions | retarget | `record/projections/provenance.py` | 339 |
| 346 | package-root-imports-record-exceptions | retarget | `src/substrate/__init__.py` | 339, 340 |
| 347 | cli-group-and-inspect-import-record-exceptions | retarget | `cli/__init__.py`, `cli/inspect.py` | 339 |
| 348 | cli-run-and-resume-import-record-exceptions | retarget | `cli/resume.py`, `cli/run.py` | 339 |
| 349 | record-checks-and-execution-import-record-exceptions | retarget | `conformance/record_checks.py`, `runtime/execution.py` | 339 |
| 350 | error-hierarchy-and-replay-tests-import-record-exceptions | retarget | `tests/kernel/test_error_hierarchy.py`, `tests/record/test_replay.py` | 339, 340 |
| 351 | locking-and-storage-tests-import-record-exceptions | retarget | `tests/kernel/test_locking.py`, `tests/kernel/test_robustness_storage_and_cooldown.py` | 339 |
| 352 | append-at-rest-and-damage-tests-import-record-exceptions | retarget | `tests/kernel/test_append_at_rest.py`, `tests/record/test_damage_inside_a_record.py` | 339 |
| 353 | framing-and-graph-tests-import-record-exceptions | retarget | `tests/record/test_framing.py`, `tests/record/test_graph.py` | 339 |
| 354 | inspect-and-read-range-tests-import-record-exceptions | retarget | `tests/record/test_inspect.py`, `tests/record/test_read_range.py` | 339 |
| 355 | integrity-and-read-model-tests-import-record-exceptions | retarget | `tests/record/test_record_integrity.py`, `tests/record/test_record_read_model.py` | 339 |
| 356 | writer-and-manifest-tests-import-record-exceptions | retarget | `tests/record/test_record_writer.py`, `tests/record/test_topology_manifest.py` | 339 |
| 357 | frame-version-test-imports-record-exceptions | retarget | `tests/record/test_unsupported_frame_version.py` | 339, 346 |
| 358 | remove-record-exception-re-exports | remove | `exceptions.py`, `record/replay.py` | 341–357 |
| 359 | check-input-into-producer-input | fold | `runtime/producer_input.py`, `record/inputs.py` | none |
| 360 | input-check-test-imports-producer-input | retarget | `tests/kernel/test_input_check.py` | 359 |
| 361 | remove-record-inputs | remove | `record/inputs.py` (deleted), `pyproject.toml` | 359, 360 |
| 362 | record-package-states-its-parts | fold | `record/__init__.py` | 358, 361 |
| 363 | projections-package-states-its-parts | fold | `record/projections/__init__.py` | 345, 362 |
| 364 | describe-blobstore-and-framing | fold (docstring) | `record/blobstore.py`, `record/framing.py` | 341 |
| 365 | describe-live-and-locking | fold (docstring) | `record/live.py`, `record/locking.py` | 342 |
| 366 | describe-read-model-and-record-reader | fold (docstring) | `record/read_model.py`, `record/record_reader.py` | 343 |
| 367 | describe-record-writer-and-replay | fold (docstring) | `record/record_writer.py`, `record/replay.py` | 344, 358 |
| 368 | describe-sidecar-and-divergence | fold (docstring) | `record/sidecar.py`, `record/projections/divergence.py` | none |

Deck order is the table's order. Paths without a prefix are under `src/substrate/`.

### Not written: the block ended at 368

| Card | Slug | Kind | Files | Prerequisites |
|---|---|---|---|---|
| R-a | registry-names-the-record-exceptions-home | retarget (docs) | `process/WORKING_AGREEMENT.md` (line 88, the note "The error types and `describe_error` are in `substrate/exceptions.py`") | 358 |
| R-b | import-contracts-name-record-exceptions | retarget (config) | `pyproject.toml` (line 197, the bottom layer; the `source_modules` list at lines 201–227): add `substrate.record.exceptions` beside `substrate.topology.exceptions`, as chunk 1's card 014 did for the topology module; runs `lint-imports` | 361 |

Neither is needed for any command of 339–368 to exit 0: `lint-imports` passes with `substrate.record.exceptions` unlisted (an unlisted module is unconstrained by a layers or forbidden contract), and the registry is documentation. The writer of each reads its file in full first; `process/WORKING_AGREEMENT.md` was not read in full here.

## Coverage: every instance and its card

| Instance | Card |
|---|---|
| E1–E12 | 339 (move), 358 (old place goes) |
| E13 | 340 (fold), 358 (alias goes) |
| I1, I2 | 341 |
| I3, I4 | 342 |
| I5, I6 | 343 |
| I7, I8 | 344 |
| I9 | 345 |
| O1, O2 | 346 |
| O3, O4 | 347 |
| O5, O6 | 348 |
| O7, O8 | 349 |
| T1, T2 | 350 |
| T3, T4 | 351 |
| T5, T6 | 352 |
| T7, T8 | 353 |
| T9, T10 | 354 |
| T11, T12 | 355 |
| T13, T14 | 356 |
| T15 | 357 |
| P1, D3 | 359 (fold), 361 (file goes) |
| P2 | 360 |
| Z1, D1 | 362 |
| Z2, D2 | 363 |
| D4, D5 | 364 |
| D6, D7 | 365 |
| D8, D9 | 366 |
| D10, D11 | 367 |
| D12, D13 | 368 |
| N1–N3 | none (Settled R5) |

No instance has two cards for the same change; E1–E13 and P1 each have a move or fold card and the remove card that ends the parallel change.

## Cross-package

Importers this chunk's cards change that lie in other second-half packages. Their own chunk supervisors quote these files as the cards below leave them, or run first and leave these lines alone:

- `cli`: `src/substrate/cli/__init__.py:11` (347), `src/substrate/cli/inspect.py:11` (347), `src/substrate/cli/resume.py:13` (348), `src/substrate/cli/run.py:14` (348). Each card changes one import line. Other `cli` instances seen while reading (not carded here): the NOTE comment at `cli/__init__.py:5-6`; docstrings citing "design §5.3" (`cli/inspect.py:3`, `:45`), "F-CLI-1" (`cli/run.py:3`, `:63`), "F-TERM-3 / F-CLI; design §6" (`cli/resume.py:59`).
- `conformance`: `src/substrate/conformance/record_checks.py:15` (349). The file has no module docstring, an instance for the conformance chunk.

Files of chunk 1 (built) that cards change: `src/substrate/__init__.py` (346), `src/substrate/exceptions.py` (339, 358), `src/substrate/runtime/execution.py` (349), `src/substrate/runtime/producer_input.py` (359), `pyproject.toml` (361). No substrate-ui file changes (Settled 12 of chunk 1 holds).

## Settled

Each on the three grounds of `../sdd-kit-3/AGENTS.md` "Resolve-and-record". Chunk 1's Settled 1–16 bind this deck; R1–R6 add to them.

- **R1. Which classes are the record's.** Decision: a class goes to `record/exceptions.py` when only modules under `record/` raise it: the twelve of E1–E12, and `ReplayError`. `InputTypeError` stays in the root module because `runtime/producer_input.py:27` raises it, and after card 359 both its raise sites are there. `ReentrantAppendError` stays: `bus.py` raises it. The root keeps `SubstrateError`, so every record class stays a `SubstrateError` (`tests/kernel/test_error_hierarchy.py`). Grounds: project — chunk 1 Settled 4 ("the record-only classes stay in the root module until chunk 2 reads `record/`") and the plan's row "One exceptions module per package"; search S3b; SDD — hard rule 7, one home per name; practice — requests `exceptions.py` and httpx `_exceptions.py`, one module per package for what the package raises. Revisit when a module outside `record/` starts raising one of the twelve.
- **R2. Where `check_input` goes.** Decision: into `runtime/producer_input.py` (359), not `producer.py`; `record/inputs.py` is removed (361). Grounds: project — the plan lists `producer_input.py` with the Producer in pass 3 ("`producer_input.py`, `producer_supervisor.py` (Producer)"), the function's own docstring calls it the "Producer input check", it neither writes nor reads a record, and its one library caller is `producer_input.py:24`; `producer.py` is the public Producer part, and `check_input` is not public (not in `substrate.__all__`); SDD — hard rule 6, a fold of two files; practice — Fowler, *Move Function* ("move it to the context it references most"). The old docstring (D3) is not rewritten: the file it describes goes in 361 (Settled 5 of chunk 1 asks a description only of a file that stays). Revisit in pass 3, when `producer_input.py` folds into the Producer.
- **R3. What `record/__init__.py` and `projections/__init__.py` state.** Decision: each lists the names `substrate/__init__.py` already publishes from it: 27 for `record` (its modules other than `projections/`, the thirteen exceptions included) and 16 for `projections`. `RecordWriter`, the fsync policies, the lock and sidecar functions, which only the runtime uses, are not listed. Grounds: project — the plan's gate ("every `__init__.py` has an `import` and an `__all__`") and "a package's `__init__.py` imports the package's public parts"; the root's `__all__` is the project's statement of what is public; SDD — one concept a card; practice — httpx's `__init__.py` re-exports its public names under one `__all__` (the plan's own source); PEP 8 on `__all__`. Revisit in pass 3, when `Topology.run()` takes the writer loop and decides what of the record stays public.
- **R4. Eager imports in the record package's `__init__`.** Decision: `record/__init__.py` and `projections/__init__.py` import their names at module level, not through `TYPE_CHECKING` and a module `__getattr__` as `runtime/__init__.py` does. Grounds: project — `runtime/__init__.py` is lazy because of a real cycle (chunk 1 Settled 7); here there is none: `substrate.bus` imports `record.sidecar`, which loads `record/__init__.py`, whose imports reach `blobstore`, `exceptions`, `framing`, `live`, `read_model`, `record_reader`, `record_writer`, `replay`, and through them only `limits`, `encoding`, `event`, the root `exceptions` and `runtime.lifecycle_events` (whose package `__init__` is lazy); none of these imports `bus`, `runtime.execution` or `embedded` (their import lines, read for this); projections import `read_model`, `termination.policy`, `view`, `runtime.lifecycle_events`, `limits`, `encoding`, and nothing imports `projections` below the root; card 362 imports `substrate.bus`, `substrate.runtime.execution` and `substrate.embedded` to prove it; SDD — the simplest change that meets the gate; practice — httpx (eager re-exports). The root `exceptions.py` is lazy during 339–357 only, because there the cycle is real (`record/exceptions.py` needs `SubstrateError` from it); PEP 562. Revisit if a record module ever imports `bus` or `runtime.execution`.
- **R5. Names against PEP 8, and the D-8 private names.** Decision: no card renames `UnsupportedFrameVersion`, `ProducerNotFound` or `SequenceOutOfRange`, nor the private `_D8_DROP_KEYS`, `_D8_NORMALIZE_KEYS`, `_d8_normalize_lifecycle` in `divergence.py`. Grounds: project — the plan, pass 1: "Behavior unchanged; public names unchanged", and public names change only by parallel change in pass 3 and go in pass 6; chunk 1 left `InnerRootRequired` (also without `Error`) as it is; the `_D8` names are private code, not docstrings, and the docstring concern does not reach them; SDD — one concept a card; practice — PEP 8, "Exception Names" (the suffix where the exception is an error) and Fowler's *ParallelChange* for a published name. Revisit in pass 3, which adds new public forms beside the old.
- **R6. Strings inside code that cite the spec stay.** Decision: the messages in `check_input` ("§8.3", "§4.2/§8.3"), `locking.py:27` ("N-PORT-1"), `replay.py` ("DRAFT 7 amendment A1.1"), `framing.py:47,63` ("§3.3", "§3.7"), `provenance.py:49` ("§14") and `record_reader.py:173` ("§3.6") are not changed. Grounds: project — the concern is module docstrings ("Every module docstring opens with one plain sentence"), and chunk 1's gap-B note left "Sprint" in printed strings for the same reason; a message is behavior, and pass 1 is behavior-preserving; tests match on these messages (`test_input_check.py:58`); SDD — no card asks the builder to decide; practice — a refactoring preserves observable behavior (Fowler, *Refactoring*, 2nd ed., ch. 2). Revisit with the pass that reworks each message's code.

## Checklist C on cards 339–368

- **C1–C2, C10.** Each card has one scope paragraph with one checkable property, every template section, a signal contract reading "None — behavior-preserving", and six ticked self-review boxes.
- **C3.** At most two files a card; a test file counts only when the card changes it. 361 deletes one file and edits one.
- **C4.** Each card quotes the exact old and new lines, or the whole new file where a card replaces one (339, 358, 359, 362, 363), from the files as read at `fbddbee4` and as earlier cards leave them; line numbers after an earlier card's edit are stated as such (340, 344, 358).
- **C5.** One path is created, `src/substrate/record/exceptions.py`; nothing exists there at `fbddbee4`. One is deleted, `record/inputs.py`.
- **C6.** Every test file named exists at `fbddbee4` (`ls tests/record/`, and each `tests/kernel/`, `tests/command_line/`, `tests/conformance/test_conformance.py`, `tests/examples/test_topology_replay.py`, `tests/test_public_api.py` from the S8 and test-map searches).
- **C7, C11.** Each assertion is a `grep -q`/`grep -qxF`, `test`, `sh -c "! ..."` or `python -c` with `assert`, passing on exit 0; none records a count.
- **C8.** Each card runs the tests that import its files, `ruff check` and `ruff format --check` on its changed Python files, and `mypy` on changed files under `src/substrate`. `lint-imports` runs on 339, 359, 361, 362, 363, which change the import graph the contracts govern or the contracts themselves.
- **C9.** No card changes a run record.
- **C12.** No test is removed or skipped.

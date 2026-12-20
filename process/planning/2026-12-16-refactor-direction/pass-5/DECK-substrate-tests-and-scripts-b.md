# Deck: substrate-tests-and-scripts, writer b, cards 331–350

The files are `tests/record/` (27) and `tests/runtime/` (23), 50 of the 109 that `CHUNKS.md` lists under "substrate-tests-and-scripts". Writer a has the rest. The cards are written against substrate `28afd394` and quote each file as cards 001 to 186 and 381 to 394 leave it. Cards 351–360 are unused, and no row is left unwritten.

All cards are committed in substrate; 350 also changes one line in substrate-ui.

## Concerns

From the plan, pass 5, and `CHUNKS.md`:

1. Rule 21, and rules 11 to 20, for the two folders.
2. Every code of the standard on for them, with no ignore by tree.
3. What tests a form that is deprecated until pass 6 stays.

## Searches

Run from the root of substrate.

### S1. The codes

`ruff check --isolated --line-length 100 --target-version py312` with the codes of the standard but `INP001`, over both folders: 65 findings.

| Code | `tests/record/` | `tests/runtime/` | Cards |
| --- | --- | --- | --- |
| `PLC0415` | 16 | 14 | 333, 335–337, 339, 341–343, 347 |
| `ANN401` | 4 | 24 | 331, 338, 341, 343–345 |
| `SLF001` | 5 | 0 | 331–334 |
| `FBT001` | 1 | 0 | 339 |
| `N818` | 0 | 1 | 342 |

The other codes find nothing, `S110` and `BLE001` among them.

### S2. What earlier cards change in these files

`git grep -nE '(from|import) (substrate\.(testing_support|models|tools|topologies|cli|conformance|installation|evaluation)|examples)'` over both folders: eleven imports of `substrate.testing_support`, in nine files of `tests/runtime/`, which card 112 rewrites by its command. No card of 001–186 or 381–394 changes another line of the 50 files.

### S3. Who imports these files

`git grep -nE 'tests[./](record|runtime)'` outside both folders and `process/`: `scripts/gen_fixture_records.py:17`, which imports three names of `record_topologies.py`. Inside them, `test_damage_inside_a_record.py:27` imported `Note` from a test of the other folder. Card 337.

### Found by reading

| Where, at `28afd394` | What | Card |
| --- | --- | --- |
| `test_topology_manifest.py:92` | replaces a private method by its name in a string, which `SLF001` does not see | 334 |
| `test_blob_path_traversal.py:7` | imports two private names, which `SLF001` does not see | 334 |
| `test_record_integrity.py:99` | replaces the writer's `append` to make it fail | 337 |
| `test_errors_name_the_value.py:91` | looks for a repr in two re-exports and a declaration; the code has stood elsewhere since pass 3 | 346 |
| `test_input_isolation.py:20` | a global that four tests clear and share | 344 |
| `test_budget.py`, `test_budget_wall_seconds.py` | five tests of one behavior; two are named for a sprint | 342 |
| `test_budget.py`, `test_graph.py`, `test_errors_name_the_value.py` | `try`, `except` and `raise AssertionError` in place of `pytest.raises` | 333, 342, 346 |
| `test_record_comparator.py`, `test_lifecycle_structs.py` | tests that print, and tests of several behaviors | 338, 348 |
| `test_record_writer.py` | one loop written six times, and `sealed_segments` written again twice | 340 |
| `test_attach.py`, `test_damage_inside_a_record.py` | `sealed_segments` written again | 335, 337 |
| `test_resume.py:36,167` | a function and a class nobody uses | 346 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 331 | a-range-is-read-from-its-own-segments | add | `opened_segments.py`, `test_read_range.py` | none |
| 332 | an-opened-record-is-read-once | finish | `test_record_read_model.py`, `test_record_sources_agree.py` | 331 |
| 333 | the-projections-are-tested-from-outside | finish | `test_narrate.py`, `test_graph.py` | 331 |
| 334 | a-digest-and-a-manifest-are-tested-by-what-is-read | finish | `test_blob_path_traversal.py`, `test_topology_manifest.py` | none |
| 335 | a-follower-is-tested-by-the-files-it-opens | finish | `test_attach.py`, `test_blob_claim_check.py` | 331 |
| 336 | each-frame-is-checked-by-itself | finish | `test_framing.py`, `test_read_first_envelope.py` | none |
| 337 | damage-and-a-full-disk-come-from-outside | finish | `test_record_integrity.py`, `test_damage_inside_a_record.py` | none |
| 338 | two-records-are-compared-case-by-case | finish | `test_record_comparator.py`, `test_unsupported_frame_version.py` | none |
| 1151 | stop-the-record-follower-after-its-test | repair | `test_record_runs.py` | 338, with 331 and 332 built |
| 339 | a-scout-says-how-long-it-looks | finish | `record_topologies.py`, `test_inspect.py` | 1151 |
| 340 | a-record-for-a-test-is-written-in-one-place | finish | `test_record_writer.py` | none |
| 341 | the-tests-of-a-record-at-rest-say-what-they-take | finish | `test_append_at_rest.py`, `test_run_finalised_is_terminal.py` | 337 |
| 342 | a-budget-is-declared-without-a-warning | finish | `test_budget.py`, `test_budget_wall_seconds.py` | 112 |
| 343 | a-live-run-is-reached-by-typed-bodies | finish | `test_cancel_producer.py`, `test_inject_event.py` | none |
| 344 | each-test-of-an-input-keeps-its-own | finish | `test_input_isolation.py` | none |
| 345 | an-entry-is-one-of-three | finish | `test_external_event.py`, `test_runtime_liveness.py` | none |
| 346 | the-repr-is-looked-for-where-errors-are-recorded | finish | `test_errors_name_the_value.py`, `test_resume.py` | 112 |
| 347 | two-tests-of-a-run-import-at-their-top | finish | `test_failure_frames.py`, `test_robustness_storage_and_cooldown.py` | 112 |
| 348 | every-lifecycle-event-has-a-case | finish | `test_lifecycle_structs.py` | none |
| 349 | the-codes-are-on-for-the-tests-of-the-record-and-the-runtime | finish | `pyproject.toml` | 324, 331–348, 1151 |
| 350 | the-lifecycle-events-are-tested-with-the-events | move | `test_lifecycle_structs.py` to `tests/event/`; a line of `names.json` in substrate-ui | 186, 348 |

One file is changed by two cards of this deck: `test_lifecycle_structs.py`, by 348 and then 350. Card 350 does not meet writer a's cards: of 301 to 316 none names `tests/event/`.

## Coverage of the 50 files

The table above names the 33 files that a card changes, including 1151's repair discovered during the build. The other 17 were read whole and need no change:

- `tests/record/`: `frames.py`, `test_input_check.py`, `test_locking.py`, `test_read_last_envelope.py`, `test_replay.py`, `test_runs_on_a_record.py`, `test_sidecar.py`, `projections/test_summary.py`
- `tests/runtime/`: `robustness_topologies.py`, `test_cancel_before_start.py`, `test_cancel_others.py`, `test_hold_resumed_run_start.py`, `test_liveness.py`, `test_producer_timeout_error.py`, `test_robustness_failures.py`, `test_robustness_ingestion.py`, `test_runtime.py`

Tests that join or split are named in their cards (333, 334, 336, 338, 342, 345, 348), with where each assertion stands. Card 337 makes an append fail with the error of a full disk in place of a planted `FrameTooLargeError`.

## The settings, and writer a

`"tests/**"` in `pyproject.toml` is one block for every folder of `tests/`. Ruff adds up the ignores of every pattern that matches a file, so no added line can turn a code on: the block itself must be narrowed.

Writer a's card 324 narrows it. It leaves `"tests/**"` with `INP001` and the codes of bandit that the standard does not name, and adds an entry for `"tests/record/**"` and one for `"tests/runtime/**"`, each with the twelve codes set aside. Card 349 runs after it, takes those two entries out and touches nothing else. Card 324 was not on disk when this was written; its text is as its writer gave it.

`*` in these patterns also matches `/`, so an entry `"tests/*.py"` would turn its codes off in every folder again.

`scripts/gen_fixture_records.py` imports `RECORDS_DIRECTORY`, `TOPOLOGIES` and `committed_record` from `tests/record/record_topologies.py`. Card 339 changes none of the three.

## Cross-package

Files outside the group that a card changes: `pyproject.toml`, by 349, and `scripts/baselines/names.json` of substrate-ui, by 350.

The app's two gates on names and private imports hold files of both folders by path. Both fail for a higher count or a file that is gone, and neither for a lower count. The gate's own functions, read over the blocks of cards 331 to 348 that parse by themselves, find no new abbreviated name. `private_imports.json` still holds five private imports in four files that cards 332 to 334 take out; a card that writes that baseline again drops the four lines.

For pass 6: the tests of both folders make their runs with `Runtime(…).run`, and most import from `runtime/execution.py`, `producer/definition.py` and `topology/definition.py`. None of that breaks a rule of 11 to 21, and these cards leave it. `test_append_at_rest.py`, `test_external_event.py` and `test_inject_event.py` test old forms alone, and go with them.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| Where the helper that sees opened files stands | `tests/record/opened_segments.py` | the form, "Tests": `tests/support/` is for helpers several folders share; `frames.py` stands beside its users |
| How a test sees what is read | by standing in for `os.open` | rule 21: a test replaces only the outside world |
| How an append is made to fail | `os.write` raises `ENOSPC` once | the same |
| Names of tests and helpers | chosen by the cards | a name inside a file is left to the writer |

## To report

- **One spy on the library stays.** `test_damage_inside_a_record.py` counts the calls of `framing.verify_line`, a public function. How often a line is verified is all that its two tests ask, and nothing outside the library shows it. No code of ruff's sees it, so it has no ignore.
- **Two files stay where they are, by the supervisor's ruling.** `test_inspect.py` and `test_record_comparator.py` test `record/projections/`. Rule 10 mirrors the area, and the projections are in the area `record`. `test_lifecycle_structs.py` tests another area, and card 350 moves it.

## How it was read, and the probes

Read whole with Read: the standard, its template, the plan, the checklist, the directions, the runbook, both forms, `CHUNKS.md`, the four decks of the substrate groups, the kit's documents but for `AGENTS.md`, which the session loads whole, and all 50 files. Read whole with `cat`: the kit's `example/`, `pyproject.toml`, the commit hook, both `conftest.py`, `tests/support/pause_resume.py`, cards 123, 183 and 184, and from `src/substrate/` the modules `record/replay.py`, `blobstore.py`, `read_model.py`, `record_reader.py`, `live.py`, `record_writer.py`, `framing.py`, `projections/provenance.py`, `bus/bus.py` and `testing_support/assertions.py`. Read in part: `bus/open_bus.py`, `topology/runtime.py`, `runtime/external_event.py`, and cards 020, 112, 118, 122 and 185.

Probes:

- The sites that write a repr: none in any module card 346 lists.
- Lines typed in a shell, on records in a temporary folder: a full disk ends the run as failed, with the seqs 0 to 3 and no gap; `replay` verifies no decision for a digest that is a path, and `BlobStore.get` refuses it; a range at the end of a record opens 2 segments where 15 are sealed; `Record.open` opens one segment of a committed record.
- Ruff on a few small files: an entry `"tests/*.py"` also matches `tests/record/a.py`, and a probe file given to ruff by standard input, as card 349 gives it, exits 1 where the codes are on.
- Every old block was looked up in the file it is quoted from, with the rewrite of card 112 made in memory. The new blocks that parse by themselves were checked for format over standard input, and the whole files for the codes too.

No card was applied to any copy of the tree. A script that would have written the changed test files to the scratch folder and run them there was refused by the session's permissions, so the tests these cards write have not been run. The new blocks that begin or end inside a statement have not been through `ruff format`.

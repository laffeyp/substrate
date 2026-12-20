# Deck: session-records-and-language, cards 551–583

The group is the 60 files `CHUNKS.md` lists under "session-records-and-language", all in substrate-ui; `session_vocabulary/refusals.py` is gone after card 425. The cards are written against substrate-ui `c8944615` and quote each file as cards 384, 385, 405, 408, 419, 425 to 430, 443, 445, 447, 451 to 455 and 467 leave it. Cards 584–600 are unused, and no row is left unwritten.

All cards are committed in substrate-ui. They run after 468, in the order of their numbers, and the app works after each. Cards 462 and 463 take entries out of `scripts/complexity_baseline.json`, which seven cards here also change.

## Concerns

1. The faces of the five folders and of the packages inside them, by the form's rule on layers.
2. Docstrings without history.
3. `program_dependencies.py` declares Protocols in place of the types of `launch` (the form, "Layers").
4. Rules 11 to 21 for every module of the group, and every code of the standard.
5. Every measure gives the number it gave; every record, manifest, transcript and state folder still reads.

## Searches

Run from the root of substrate-ui at `c8944615`, each without `_deprecated/`, `runs/` and `process/`.

**S1. Empty files.** `find language_analysis session_management session_records session_vocabulary workspace_access -name __init__.py -size 0`, from `topologies/session/`: eight. Cards 551 to 553. Two more have a face, `text_measurement/` (554) and its `catalog/` (no change).

**S2. The codes.** `ruff check --isolated` with the codes of the standard, over the five folders: 41 findings.

```
D104   seven empty faces                                             551, 552, 553
D100   program_dependencies.py, current_record.py                    565, 578
N818   child_process.py 1, name_index.py 1, refusals.py 7            426, 428, 425
FBT001 refusals.py:27                                                581, in exceptions.py
FBT001 text.py:243                                                   556
FBT001 manifest_edits.py:130                                         570
FBT001 session_records/catalog.py:135                                575
SLF001 drift.py:131,132                                              558
SLF001 session_record.py:74                                          577
PLC0415 manifest.py:58,59,60,87,119                                  567
ANN401 producer.py:50,62                                             561
ANN401 session_catalog/catalog.py:177                                569
ANN401 manifest.py:160, manifest_file.py:16                          567
ANN401 name_index.py:48, three                                       568
ANN401 claude_code_transcript.py:14                                  573
ANN401 from_manifest.py:87                                           574
```

`BLE001` and `S110` find nothing because each line carries a `noqa`. Cards 566 and 580 read them: two lacked a reason and two caught more than they needed.

**S3. Complexity.** `grep` of the five folders in `scripts/complexity_baseline.json`: eight functions in seven files. `language_lines` (560), `language_producer_factory` (561), `claude_code_continuation` (573), `SessionRecord.turns` (577), `ManifestEdits.set_driver_params` (570), `recent_workspaces` and `remember_workspace` (580), `parse` (556). Each entry goes with its card, and none is left for the group.

**S4. Who uses what from outside.** An `ast` scan of every tracked Python file, package by package. It gives the names of each face.

**S5. History.** `git grep -nE 'sprint|RESEARCH-|kind 1'` in the docstrings of the group: `child_process.py` (564), `text_measurement/__init__.py` (554), `measures.py` (559). `profile.py` and `text.py` had a sentence that was broken or untrue (557, 556).

**S6. `launch`.** `git grep -nP '^\s*(from|import) launch\b' -- topologies`: `program_dependencies.py:6,7`. Card 565.

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `text_measurement/__init__.py` | gives the function `profile`, which hides the module `profile` | 554 |
| `workspace_access/` | the function `recent_workspaces` bears the name of its module, so the face leaves it out | 552 |
| `lines.py:21,23` | passes on two names of `kinds.py` for one test | 560 |
| `views_cache.py` | an event, a view and an error that others set, where the library has `Future` | 563 |
| `child_process.py` | two processes that know the keys of the same dicts | 564 |
| `manifest.py:142` | `status` is typed `SessionStatus` and holds a plain string | 567 |
| `name_index.py` | a class whose lock is no file until it is entered | 568 |
| `session_catalog/catalog.py` | a manifest is written in five places | 569 |
| `git_rules.py` | the steps of `git worktree add` stand twice | 579 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 551 | three-folders-list-their-modules | finish | three `__init__.py` | 426, 454 |
| 552 | names-lineage-and-workspace-state-their-public-names | finish | three `__init__.py` | 425, 430, 455, 551 |
| 553 | the-catalog-and-the-opening-state-their-public-names | finish | two `__init__.py` | 428, 453, 552 |
| 554 | the-profile-of-a-text-stays-at-its-module | retarget | `text_measurement/__init__.py`; seven importers by command | 419, 551 |
| 555 | the-numbers-of-a-text-are-pinned | add | a test | 554 |
| 556 | a-text-is-read-line-by-line | finish | `text.py` | 555 |
| 557 | a-profile-names-its-steps | finish | `profile.py` | 555, 556 |
| 558 | the-sums-of-the-drift-test-stand-alone | finish | `drift.py`, its test | 555 |
| 559 | the-fluctuation-of-one-window-is-a-function | finish | `measures.py`, its test | 555 |
| 560 | the-lines-of-a-record-come-from-a-reader | finish | `lines.py`, its test | 554, 555 |
| 561 | the-language-producer-names-its-steps | finish | `producer.py` | 443, 554, 558 |
| 562 | each-part-of-the-language-view-is-a-function | finish | `view.py` | 558, 560 |
| 563 | requests-for-one-view-wait-on-one-future | finish | `views_cache.py` | 426 |
| 564 | what-the-language-child-says-has-a-type | finish | `child_process.py` | 426, 562 |
| 565 | the-sessions-say-what-they-need-of-the-program | finish | `program_dependencies.py`, `sessions.py` | 429, 453, 551 |
| 566 | an-end-says-how-it-came-out-in-one-place | finish | `ending.py`, `removal.py` | 429, 447, 448 |
| 567 | a-manifest-is-checked-where-it-is-read | finish | `manifest.py`, `manifest_file.py`, a test | 552, 553 |
| 568 | the-index-of-names-is-held-by-a-with | finish | `name_index.py`, its test | 428, 567 |
| 569 | the-catalog-writes-a-manifest-in-one-place | finish | `session_catalog/catalog.py` | 567, 568 |
| 570 | each-driver-parameter-has-its-check | finish | `manifest_edits.py`, a new test; one argument in `routes_edit.py` | 427, 428, 569 |
| 571 | the-state-of-a-record-is-one-of-three | finish | `record_status.py`, `dispatcher.py`; a name of the face | 447, 553, 569 |
| 572 | the-list-of-sessions-trusts-its-own-rows | finish | `status_buckets.py` | 567 |
| 573 | a-transcript-is-read-in-three-steps | finish | `claude_code_transcript.py`, its test | 553 |
| 574 | a-session-opens-in-named-steps | finish | `from_manifest.py` | 452, 453, 565 |
| 575 | the-row-of-a-record-is-made-from-its-events | finish | `session_records/catalog.py` | 551 |
| 576 | a-slice-of-a-record-has-names-for-its-parts | finish | `context_slice.py`, its test | 385 |
| 577 | a-turn-takes-its-own-events | finish | `session_record.py` | 384 |
| 578 | two-readers-of-a-record-are-plain | finish | `handoff_measure.py`, `current_record.py` | 385 |
| 579 | a-worktree-is-added-in-one-place | finish | `git_rules.py`, its test | 552 |
| 580 | the-folders-used-lately-are-read-in-one-place | finish | `recent_workspaces.py`, a new test | 552 |
| 581 | a-missing-builder-is-told-by-name-that-it-is-a-composites | finish | `topologies/session/exceptions.py` | 425 |
| 582 | the-folder-of-the-worktrees-has-its-name | fold | `state_folders.py`, `git_rules.py` | 579 |
| 583 | the-catalog-and-the-runs-read-that-name | retarget | `session_catalog/catalog.py`, `build_and_review_runs/start.py` | 467, 569, 582 |

Changed by more than one card, in the order of the numbers: `git_rules.py` (579, 582), `session_catalog/catalog.py` (569, 583), `WORKING_AGREEMENT.md` (551 to 553, 564, 571, 582), `scripts/complexity_baseline.json` (556, 560, 561, 570, 573, 577, 580), `scripts/baselines/names.json` (557, 561, 567, 570), `scripts/dead_code_baseline.json` (556, 568), `session_catalog/__init__.py` (553, 571).

## Coverage of the 60 files

| Files | Card |
| --- | --- |
| the ten `__init__.py` | 551 to 554; `catalog/__init__.py` no change |
| `language_analysis/`: `child_process`, `lines`, `producer`, `view`, `views_cache` | 564, 560, 561, 562, 563 |
| `text_measurement/`: `drift`, `measures`, `profile`, `text` | 558, 559, 557, 556 |
| `session_management/`: `ending`, `removal`, `program_dependencies`, `sessions` | 566, 565 |
| `session_catalog/`: `catalog`, `manifest`, `manifest_edits`, `manifest_file`, `name_index`, `record_status`, `status_buckets` | 569, 567, 570, 567, 568, 571, 572 |
| `session_creation/`: `claude_code_transcript`, `from_manifest` | 573, 574 |
| `session_records/`: `catalog`, `context_slice`, `current_record`, `handoff_measure`, `session_record` | 575, 576, 578, 578, 577 |
| `workspace_access/`: `git_rules`, `recent_workspaces` | 579 and 582, 580 |
| `session_management/state_folders.py` | 582 |
| `session_vocabulary/refusals.py` | gone after 425; what it held, 581 |

No change by this group. Each was read against rules 8 and 11 to 21:

- `settings.py`, the text measures' `lexicon.py` and `relation.py`, and the five files of `text_measurement/catalog/`
- `background_work.py`, `end_callbacks.py`
- `damage.py`, `record_tail.py`, the three modules of `run_lineage/`; `views.py`, whose body card 445 rewrites
- `controls.py`, `prompt_sources.py`; `kinds.py`, which card 443 changes
- `folder.py`, which card 430 changes

`@dataclass` stands in `drift.py`, `lexicon.py`, `profile.py`, `text.py`, `catalog/measure.py`, `ending.py`, `from_manifest.py` and `run_record.py`. No card adds one, and they come out after pass 6 (direction 27).

## The tests that pin today's answers

- **New, card 555:** three digests taken from the untouched tree. The split of 1,262 committed texts, their whole profiles, and fifteen language lines of one list of events.
- **New, cards 570 and 580:** fifteen refusals of a driver parameter, word for word; the recent folders' damaged files, order and cap, and a relative `SUBSTRATE_HOME`, whose folders are not shown. Each card runs its test on the old code first.
- **New tests in old files:** 558, 559, 567, 568, 573, 576 and 579.
- **Standing:** `test_language_drift_305.py` against river, `test_language_measures_304.py` against four libraries, `test_language_producer.py` with its pinned frames, `test_manifest_on_disk.py` byte for byte, `test_session_record_turns.py` over the committed records.

No test goes (C12). One test changes two imports (560).

No committed record or fixture changes.

## Differences that cannot be seen, or are named

- **569, 572:** no manifest on disk can reach the list with a status that has no bucket. `manifest_from_dict` refuses any status but the four, and the boot scan then skips the folder; `test_the_status_of_a_manifest_is_one_of_the_four` (567) pins the refusal. The catalog's map is filled in three ways: from that reader, from `create`, which writes `RUNNING`, and from `update` and `set_name`, which go through `replace` and so through the same reader. All four statuses have a bucket. So no code and no test is added for a fifth.
- **562:** nothing differs. The guard that gave an empty change for a payload that is no mapping never ran: `language_lines` reads the payload first and raises. Today's view was given `null`, a list, a string and a number as the payload of a `SessionChanged` and of a `LanguageDrift`, and raised for all eight. An earlier text of this deck said such a record gave an empty change; that was wrong. There is no answer to keep, so no test pins one.
- **568:** the read inside the exclusive lock also takes a shared lock on `by-name.json`, which nobody locks exclusively.
- **580:** a stored folder that cannot be asked whether it exists is not shown; it ended the reading of the file, and the rows after it were not shown either.

## Cross-package

- **`session-forms`**: card 571 changes three lines of `dispatcher.py` as card 447 leaves it, and card 574 changes `from_manifest.py` as 453 leaves it. Card 583 changes one argument in `start.py` as card 467 leaves it. Cards 460 to 468 touch no file of this group. Card 467 says `start_build` and `start_review` keep their parameters, which 574 uses.
- **`session-prompts-and-drivers`**: no name they use changes. `extract_context_slice` gives a named tuple, and their two callers unpack it as before. Card 565 takes `ApplicationStarter` from `session_tools/run_topology.py`, which must stay there. Card 574 calls `responders.mcp_flags` and `write_mcp_config` by place, with the three arguments card 504 leaves.
- **`backend`**: card 570 changes one argument in `daemon/sessions/routes_edit.py`. After 565 no module of `topologies/` imports `launch`; the contract `session-below-daemon` is theirs to change.
- **`app-tests-session`** has the docstrings of the tests of the group, which tell of sprints, and `test_language_measures_304.py:_cmu`, a private name read by a test.
- **`app-scripts`**: `scripts/language_crosscheck_textstat.py`, `language_drift_table.py` and `language_window_minimums.py` keep the paths they import.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| Which folders are collections | `language_analysis/`, `session_management/`, `session_records/` | the form's rule, read against `session-layers` |
| What a full face names | what code outside the folder imports, the types those names take or give, and the folder's errors; what only tests use is left out | `FORM-substrate.md`, "Package faces"; rule 11 |
| Where `ApplicationStarter` is declared | it stays where it is, and the sessions take it from there | rule 12: the Protocol exists |
| How a changed number would be found | digests of today's values, written to nine digits, without those a zlib build decides | the brief; Feathers's characterization tests, which the plan names |
| The home of the folder name `wt`, which three modules write | `WORKTREES_FOLDER` in `state_folders.py`, which names the other folders; a name and not a path, because the catalog is given its own sessions folder. Two cards, for C3 | rules 7 and 12; the supervisor's word |
| Names of private steps, types and tests | chosen by the cards | a name inside a part is left to the writer |

## To report

1. **The language view of a record with such a damaged event fails, today and after.** It is the case under "562" above. The daemon answers 500 and the session's other pages read. A refactor keeps it; mending it would be a change of behavior.
2. **`__all__` of `controls.py` and `kinds.py` leave out names that other modules import**, such as `Control` and `COMPACTION_ROLLING_WINDOW`. The faces list them. No rule asks a module for an `__all__`, and the cards leave the two lists.

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist, both forms, `CHUNKS.md` and the five decks; of the kit its documents at the top, `foundations/`, `grammar/` and the card template, and its `AGENTS.md` as the session loads it; every file of the group that is not empty but `refusals.py`; and `test_delegate_context_slice.py`, `test_workspace.py` and `routes_edit.py`. Read whole with `cat`: `refusals.py`, the rest of the kit's text, cards 384, 385, 405, 408, 419, 420, 425, 426, 428 to 430, 443, 445 and 452 to 455, and the other tests the cards change. Card 447 was read in its edits, and cards 427, 448 and 451 through the decks' rows. `.importlinter` was read from `session-layers` on. `WORKING_AGREEMENT.md` was read in "Comments", its identity, "Tone canon", "Build and verification commands", "Observation contract environment", and every row that names a file of the group. Read at the lines a card quotes: `dispatcher.py`, through card 447, and `routes_open.py`, `routes_catalog.py`, `owners.py`, `assembly.py`, `run_topology.py`, `launch/catalog.py`, `launch/one_shot_runs.py`, `registrations.py`, `fragments.py`, `delegate_tool.py` and substrate's `read_model.py`.

Probes, in the session's scratch folder, none of which wrote to a repository:

- **The load order.** An `ast` scan walks the imports of each of the 132 modules of `topologies/` as if the faces of cards 455, 516 and 551 to 554 stood. It finds no name asked of a module still loading. With full faces for the three collections it finds 114, so it sees a cycle where there is one.
- **The digests** of card 555, twice on the untouched tree, with one result.
- **Two patterns of card 556** against the scans they replace, over 1,262 committed texts and 200,000 random strings: none differed.
- **The library:** what msgspec raises for five damaged inputs; `Future.result` gives each waiter the same error; `json` and msgspec write a `StrEnum` as its string; `sum()` corrects the rounding of floats; vulture reports a field read only by `getattr`, as an attribute and as a variable.
- **The new tests on today's code.** The three whole test files and the tests added by 558, 559, 567, 568, 573 and 579 were run from the scratch folder against the untouched tree: 158 passed, 1 skipped, which its own file skips. The test of 576 names two new fields; it was run with their places in the tuple instead, and passed.
- **The blocks of the cards.** A script read the cards and changed none. Each old block stands in the tree or in an earlier card. Each new block that parses alone went through ruff. The five modules given whole in 560, 561, 563, 570 and 573 were type-checked as single files, and mypy found nothing.

No card was applied to any copy of the tree. `lint-imports`, the dead-code check and the standing tests have not seen the new code, and mypy has not seen the modules changed in part: the build is their first run.

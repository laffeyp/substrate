# Deck: harness, writer b, cards 920–940

The group is `harness/library/` in substrate-ui: 44 files of the group `harness`. Outside it the cards change 18 gates and measures that held a copy of a function the library has, two Python files of `harness/shakeout/` that stand in neither list of 62, and `ruff.toml`. Card 920, added by the Architect's ruling on this deck, merges the copies that only gates held, over 136 files and the library. `writer-harness-a` has the rest of the group, cards 901 to 907. The cards are written against substrate-ui `c8944615` and quote each file as the earlier cards leave it.

All are committed in substrate-ui. 929 runs after 925. 920 runs after 937, and 901 and 902 before it. 940 runs last of the whole group, after every Python card of both writers. The others need nothing of each other, but nine of them, and 920 after them, change `eslint-suppressions.json`, so one builder takes them: 921 to 937, then 920, then 938 to 940.

The block is used up. "Found and left" names what has no card.

## Concerns

1. The new paths that earlier cards left to the harness.
2. Descriptions without sprint history in the files these cards change.
3. One version of each helper, where two files of the harness hold the same one.
4. Every code of the standard for the Python, and no ignore by tree for rules 11 to 21.
5. Every helper, check, option, variable, output line, artifact and exit code stays.

## Searches

Run from the root of substrate-ui at `c8944615`.

**S1. The paths.** `git grep -nE 'web/|electron/|daemon/|launch/|scripts/|reveal\.html|boot\.ts|demo_topologies|substrate_boundary' -- harness/library`: three imports, seven lines of descriptions, the usage line of `launch.ts`, and `product_imports.json`. Cards 691, 821, 822 and 851 rewrite every one by command, and none is left over. The descriptions written here name the new paths.

**S2. History.** `git grep -nEi 'sprint|card [A-Z0-9]|cards [0-9]|stage [0-9]|§|plan |BLACKBOARD|Moved from|review' -- harness/library`: seven files.

```
daemon_client.ts, daemon_relay.ts               921
request_tracker.ts, transcript_reveal.ts        922
long_pane_views.ts, long_session_fixture.ts     923
scratch_folders.ts                              924
fold_frame_profile.spec.ts                      stays: `sprint-724` is the name of a folder the tool writes
```

**S3. The same helper twice.** A script in the scratch folder, `same_helpers.cjs`, read every TypeScript file of `harness/` but the fixtures with TypeScript's parser, and compared the body of each named function at the top of a file, with parameters and local names made alike and types left out. It wrote nothing. With the library:

```
step_verdicts sleep            hung_route_relay.spec (wait), fold_frame_profile          926, 928
main_process_driving           clickMenuItem: menu_commands, new_window (clickMenu)      931
pane_driving                   openEditor, leaveEditor: editor_two_panes                 930
scratch_repository git         session_hunks, sent_message_chips, image_chip_claude,
                               transcript_spacing, type_metrics                          933–935
statistics round               connection_baselines                                      936
trace_reading traceFolder      trace_reading latestBoot                                  925
window_reading untilSettled    message_refused_order, narrow_text, sent_message_chips    932, 933
```

**S4. The codes.** `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select <the codes> harness --exclude harness/fixtures/code`: 16 findings, 15 in `harness/observation/` (903, 904, 906, 907) and one in `write_session_shapes.py` (938). The library holds no Python.

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `stream_resume_controller.ts`, `reveal_timing.ts`, `quit_key_latency.ts` | `sleep`, with its type written another way | 926, 927 |
| `fold_frame_profile.ts` | `describeRecord`, with two of its seven fields, and `nearestRank` as `nearest` | 928 |
| `renderer_crash_recovery.ts` | `traceRecords` as `mainRecords` | 929 |
| `editor_two_panes.ts` | `firstTurn`, asked through another call of Playwright | 930 |
| `connection_budget.ts` | `printVerdicts` | 936 |
| `daemon_events_probe.ts` | `standInCli` as `standIn` | 937 |
| `trace_reading.ts` | the trace folder written out eight times, the last boot six, and two readers that repeat `traceRecords` | 925 |
| `write_session_shapes.py` | `Runtime.run`, which pass 6 takes away as a public entry | 938 |
| `prompt_after_change.py` | one loop of 39 lines with one-letter names | 939 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 921 | the-client-and-the-relay-say-what-they-are | docstring | `daemon_client.ts`, `daemon_relay.ts` | 691, 821, 822, 876 |
| 922 | the-tracker-and-the-reveal-say-what-they-are | docstring | `request_tracker.ts`, `transcript_reveal.ts` | 821, 876 |
| 923 | the-long-panes-helpers-say-what-they-are | docstring | `long_pane_views.ts`, `long_session_fixture.ts` | 876 |
| 924 | the-scratch-folders-say-what-they-are | docstring | `scratch_folders.ts` | 876 |
| 925 | the-last-boot-is-found-in-one-place | fold | `trace_reading.ts`, its spec | 691, 876 |
| 926 | the-relays-spec-and-the-resumed-stream-wait-with-sleep | fold | `hung_route_relay.spec.ts`, `stream_resume_controller.ts` | 691, 821, 876 |
| 927 | the-reveal-gate-and-the-quit-key-wait-with-sleep | fold | `reveal_timing.ts`, `quit_key_latency.ts` | 876 |
| 928 | the-frame-profile-reads-its-record-with-the-library | fold | `fold_frame_profile.ts` | 691, 821, 876 |
| 929 | the-crash-gate-reads-mains-trace-with-the-library | fold | `renderer_crash_recovery.ts` | 876, 925 |
| 930 | the-gate-of-two-panes-drives-them-with-the-library | fold | `editor_two_panes.ts` | 876 |
| 931 | two-gates-click-the-menu-with-the-library | fold | `menu_commands.ts`, `new_window.ts` | 876 |
| 932 | two-gates-wait-for-the-page-with-the-library | fold | `message_refused_order.ts`, `narrow_text.ts` | 876 |
| 933 | two-gates-make-their-repository-with-the-library | fold | `session_hunks.ts`, `sent_message_chips.ts` | 821, 876 |
| 934 | the-image-and-the-spacing-use-the-librarys-repository | fold | `image_chip_claude.ts`, `transcript_spacing.ts` | 876 |
| 935 | the-type-capture-uses-the-librarys-repository | fold | `type_metrics.ts` | 876 |
| 936 | the-connection-gates-report-with-the-library | fold | `connection_budget.ts`, `connection_baselines.ts` | 691, 821, 876 |
| 937 | the-events-probe-uses-the-librarys-stand-in | fold | `daemon_events_probe.ts` | 821, 876 |
| 938 | the-two-session-shapes-are-run-by-their-topology | finish | `write_session_shapes.py` | 419, 463, 551–583, 876 |
| 939 | the-check-of-a-changed-prompt-names-its-steps | finish | `prompt_after_change.py` | 419, 876 |
| 920 | the-gates-share-one-copy-of-each-helper | fold | 136 files by one program, 18 by hand or by ESLint | 618, 672–676, 691, 694, 821, 822, 851, 876, 901, 902, 921, 924, 925–937 |
| 940 | the-codes-are-on-for-the-harness | finish | `ruff.toml` | 900, 903–907, 920, 938, 939 |

920 is one card by direction 25, as the Architect ruled: one change, repeated. It changes eleven modules of the library and beside it again, after 921 to 925, and 12 of the 18 gates of 926 to 937.

## Coverage of the 44 files

| Files | Card |
| --- | --- |
| `daemon_client.ts`, `daemon_relay.ts` | 921 |
| `request_tracker.ts`, `transcript_reveal.ts` | 922 |
| `long_pane_views.ts`, `long_session_fixture.ts` | 923 |
| `scratch_folders.ts` | 924 |
| `trace_reading.ts`, `trace_reading.spec.ts` | 925 |
| `hung_route_relay.spec.ts` | 926 |
| `streaming_sessions.ts`, `launch.ts` | no card here: 821 changes an import of the first, 851 the usage line of the second |
| the other 32: `app_environment.ts` and its spec, `binding.ts`, `code_fixture_workspace.ts`, `committed_records.ts`, `daemon_relay_contract.ts`, `editor_load_exercise.ts`, `editor_load_families.ts`, `editor_reading.ts`, `fold_frame_profile.spec.ts`, `frame_sampler.ts`, `gate_runner.ts`, `http_framing.ts`, `language_record_sizing.ts`, `launch.spec.ts`, `long_record_build.ts`, `main_process_driving.ts`, `pane_count_sweep.ts`, `pane_driving.ts`, `person_state.ts` and its spec, `planted_host.ts`, `process_lookup.ts`, `record_reading.ts`, `request_tracker_page_script.ts`, `run_folder.ts`, `scratch_repository.ts`, `scripted_cli_fixture.ts`, `service_host_route_checks.ts`, `statistics.ts`, `step_verdicts.ts`, `window_reading.ts` | read whole; no history, no old path and no helper that a second file of the library holds |

`product_imports.json` is data of a check. 691, 821 and the fold of 876 keep it.

920 changes nine of these modules once more, and adds `json_text.ts`, `digests.ts` and `host_ports.ts`.

No test goes. Three come in `trace_reading.spec.ts`, which hold on the old module too, and three in the new `step_verdicts.spec.ts` (920), because the verdicts of 15 gates and rigs rest on the two classes it tests.

## What differs

- **`traceFolder`** of `trace_reading.ts` goes. It was `latestBoot` under a second name, and no other file imported it (925).
- **The failure of a first turn** in `editor_two_panes` reads `waitForExpression: timeout 30000 ms exceeded: …` where it read Playwright's words for the same question and the same 30 s (930).
- **`prompt_after_change.py`** stops with `IndexError`, where it stopped with `StopIteration`, on a record that holds a change before any user message (939).
- Nothing else: steps, bounds, checks, printed lines, variables, artifacts with their folder names, and exit codes are as today.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| What counts as the same helper | a named function at the top of a file with the same body, or one that answers the same question with the same limits | the brief's words, "one version of each helper"; lines inside a longer function are no helper |
| Who takes a gate that copies the library | this writer, but for the files at the top of `harness/` and `harness/observation/` | proposed to `writer-harness-a` by message; its cards 901 to 907 touch none of the 20 files |
| Where the merged helpers of 920 stand | in the module that holds their subject; three new modules where none did. `hexColour`, which existed, and `colourDistance` are in `harness/pixel/screenshot_colours.ts`, and `StepReader` in `harness/shakeout/multiple_pane_steps.ts`, not in the library | rules 7 and 12: those two modules hold the type and the function already |
| What becomes of a copy that writes to a variable of its own file (`check`, `read`) | a class that holds the variable and the function, one object in each file | rule 15 |
| The two Python files of `harness/shakeout/` | 938, 939 | card 940 needs the first free of `ANN401`, and rules 11 to 21 hold for the harness's Python |
| A library module with no description | left without one | rule 8's check is ruff's, for Python; `WORKING_AGREEMENT.md` says a file *may* open with one |
| The folder names `sprint-724`, `sprint-452` and the like | they stay | they are the names of artifacts, and one spec looks for the first |

## Found and left

The first two were settled by the Architect and are card 920; what is left of them is named here. The others are no helper of two files, or no work of this group:

1. **Of the 42 groups of same functions that only gates held**, card 920 merges 40. `out` (2 files) and `waitingLines` (3) stay, because the import is about as long as the function. `flag` of `reveal_keys.ts` stays, because it reads something else than `num`.
2. **Of the 41 files that worked out the last boot's folder themselves**, 33 call the library after 920 and 929. Eight stay, because they read every boot or answer otherwise where there is none. Card 920 names each with its reason.
3. **Look-alikes that stay**, because they differ: `mainRecords` of `invariant_signals.ts` (an empty list where the trace folder is empty), `connectionsTo` of `drawing_thread_free_pool.ts` (does not block the gate it measures), `paneCount` of `menu_commands.ts` (drawn panes only), `findOpen` of `escape_order.ts` (reads the page, not the store), `labelInCode` of `editor_markdown_links.ts` (the first editor, not the visible one), `until` of `image_chip_claude.ts` (cuts its text), `median` of `search_worker_pool.ts` (the upper of two), `git` of `topologies_live.ts`.
4. **Two types named `DaemonAnswer`**, in `daemon_client.ts` and `http_framing.ts`, with different fields.
5. **The rest of the gates' descriptions** still tell of sprints. `DECK-electron-main.md` and `DECK-window-move.md` left them to the harness; the brief limits this work to the files a card changes.
6. **Rows of `WORKING_AGREEMENT.md`** that name files of the library still say which sprint made them.

## Cross-package

| Files | Card | Whose |
| --- | --- | --- |
| the 18 gates and measures of `harness/shakeout/` and `harness/measurements/` | 926–937 | harness, "files that move and do not change" |
| `harness/shakeout/fixtures/write_session_shapes.py`, `prompt_after_change.py` | 938, 939 | harness, in neither list |
| `eslint-suppressions.json` | 926–928, 930–935 | the harness's own lines, by ESLint's command |
| `ruff.toml` | 940 | app-scripts, card 900 |

- **`writer-harness-a`** answered: it withdrew its own cards for the two Python files, 938 and 939 stand, and 940 follows its 903 to 907. Its 901 cuts the parity gate into `harness/file_service_parity/`. 920 quotes `report.ts` as 901 writes it, and takes the 23 modules it changes there from the imports 901 gives them. If a build correction to 901 changes such an import, the list of files in 920 follows it.
- **`app-tests`**: `tests/test_harness_session_shapes_fixture.py` moves with that group. Card 938 finds it by its name at either place.
- **Pass 6** finds no `Runtime.run` in the harness's Python after 938.

## For the close of the pass

Old and new print the same lines and verdicts:

- the set `electron`, whose launches read their traces through `trace_reading.ts`; in it `stream_resume_controller`, `reveal_timing`, `editor_two_panes`, `menu_commands`, `connection_budget`, `connection_budget_window`, `daemon_events_probe`, `both_session_shapes` and `controls_mid_session`;
- by name, because they are in no set: `renderer_crash_recovery`, `message_refused_order`, `narrow_text`, `session_hunks`, `sent_message_chips`; and `connection_baselines`;
- for 920 also the pixel gate, the flow `electron_deeplink`, and `lifecycle_gates` with the packaged app. The ten gates that open no window run in the card itself;
- with Claude Code logged in, `image_chip_claude`; with a live model, `attachments_by_reference_live`;
- on the visible desktop, `new_window`.

`fold_frame_profile`, `quit_key_latency`, `transcript_spacing` and `type_metrics` are of kind `measurement` and are not run for a pass.

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist, the app's form, `CHUNKS.md`; the five decks the brief names; of the kit its documents at the top, `grammar/`, `foundations/` and the card template, with `AGENTS.md` as the session loads it; the 44 files; the 18 gates and measures and the two Python files these cards change. The rest of the kit, `templates/`, `handoffs/`, `lib/sdd.py` and `example/`, was read whole as printed by `cat`. Cards 762 and 900 were read whole.

Read in part: the lines of the other decks that name `harness`; of cards 691, 821, 822, 851 and 419 the commands that change these files, and of 883 and 887 the beginning; of cards 901 to 907 the lists of files and the codes they run; the bodies of the look-alikes above; `WORKING_AGREEMENT.md` in its rules and in the rows that name `harness/library/`, some of them cut at 600 characters; `check_code_unchanged.py`, `strip_comments.py` and `wrap_comments.py` at their descriptions. `check_names.py` and `check_gate_index.py` were printed whole.

Probes, in the scratch folder `harness-b/`:

- The new functions of 925, typed in a file beside an import of today's module: the three new tests pass on both.
- `printVerdicts` of the library and the copy of `connection_budget`, on one verdict kept and one missed: the same lines.
- `standInCli` with the arguments of 937: the program answers as the card's assertion says.
- The new script of 939 against today's, on 3,000 made-up records with 6,307 changes: the same line each time. The card's own comparison was run the same way and passed.
- Today's `write_session_shapes.py` and a copy with the changes of 938: the same kinds, numbers and events. The card's own comparison was run on the two and passed.
- The settings of 940 in a scratch `ruff.toml`: the codes fall as the card says, and today the harness has the 16 findings of S4.
- `npx tsc -p harness` on today's tree: exit 0. With the repository's own settings, `tsc` also passes a typed file that calls `untilSettled`, `printVerdicts`, `describeRecord` and `nearestRank` as the cards do, the new functions of 925 and its tests.
- A script read the cards and changed none. It looked up each block marked "Old" in the tree, with the moves' paths turned back, and found every one. It sent the new TypeScript through Prettier, which spoke only of fragments that stand at their own indentation, and counted the width of each comment. Thirteen lines were over 100 columns and were mended by hand.

For 920, in `harness-b/join/`:

- The new functions and classes, typed in files that import today's library: `tsc` with the repository's settings, ESLint and Prettier find nothing, and the three tests of the new spec pass.
- The program's search half, which stops before it works out any new text, ran on today's tree. The new functions and six small stand-ins for the modules of 901 were given to it in memory. It found every copy, each alike with its group and, where the card says so, with the library's function, and named 119 files. The other 17 of the 136 are the importers that 901 declares.
- The whole program ran on a small typed repository with an exported copy and its importer, a counter, an added argument, a call over several lines, a local of the same name, a file with no import, and a last boot. The result passed `tsc`. With a copy left over, the program stopped and wrote nothing. These runs found four faults in it, which were mended before the card was written.
- A script compared the program and the functions in the card with the files that were tried: they are the same, but for a switch in the program that ended it after the search half, which the card leaves out.

- 920 and 940 were read again against the standard and C1 to C13, after the standard, the directions, the plan, the checklist, the app's form, the runbook and the two decks of the harness had been read again whole. The corrected functions, with the `setEditor` that now calls `isAnyDrawn`, were joined in memory to today's modules: `tsc` finds nothing, and ESLint only what is held today. The search half finds the same 119 files, the program passes on the typed repository, and the three tests pass.

- The review ran the whole program in memory and found two stops. `golden_master.ts` has a `canonicalJson` of its own, which does something else, so the shared function is `jsonWithSortedKeys`. `flag` of `reveal_keys.ts` looks like a copy of `num` to a program that compares without types, so the program names it in `STAYS`.
- After those corrections the whole program ran in memory again, with the review's scripts copied to `harness-b/whole/`: over the cut of 901, the edits of 921 to 937 and the hand edits of 920, with the paths of `src/` put in. It ended by itself with exit 0 and changed the 136 files of the list and no other. `tsc` with the harness's settings finds no error, and no name is newly unused. The files that still name the traces folder are the card's nine. Run again, the program stops where the card says. Nothing was written but in the scratch folder.

The program has not run on the files themselves, and no gate has run on its result. The four gates changed by hand, `multiple_pane_steps.ts` and `screenshot_colours.ts` were read whole. The gates that only the program changes were read at the copies, their uses and their lines on the last boot.

But for that run in memory, no card was applied to any copy of the tree. No source file was changed, and no window was opened. The gates as edited have not been run: the build and the close are their first run.

# Deck: harness, writer a, cards 901–907

The group is every file of `harness` in `CHUNKS.md` that is not in `harness/library/`: the two long files and the 16 modules of `harness/observation/`, 18 files, all in substrate-ui. `writer-harness-b` has `harness/library/` and the Python of `harness/shakeout/`. The cards are written against substrate-ui `c8944615` and quote each file as the earlier cards leave it. Numbers 908–920 are unused, and no row is left unwritten.

All cards are committed in substrate-ui, by one builder, in the order of their numbers, after 900. `writer-harness-b`'s 940, which takes the harness's ignore out of `ruff.toml`, follows 903–907.

## Concerns

1. No source file is over 500 lines: `file_service_parity.ts` (5,286) and `gate_index.ts` (1,419) are cut.
2. Every gate, case, option, variable, line of output and exit code stays, and every gate fails on what it fails on today.
3. Rules 11 to 21 and every code of the standard for the Python of `harness/observation/`.
4. No deprecated form of substrate.
5. No sprint history in the opening texts of the files changed.

## Searches

Run from the root of substrate-ui at `c8944615`.

**S1. Size.** `scripts/baselines/file_size.json` holds `file_service_parity.ts` at 5,370. `gate_index.ts` is in no baseline, because `source_files.py` passes over its name. Cards 901, 902.

**S2. The codes.** `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select <the codes> --ignore-noqa harness --exclude harness/fixtures`: 24 findings, of which eight are lines that carry a `noqa`.

```
scene.py                 5 ANN401, 1 PLC0415      903
scenes_attachments.py    1 PLC0415                903
scene_report.py          3 ANN401                 904
stable_names.py          3 ANN401                 904
observe.py               6 E402, 1 BLE001, held   905
shared_store.py          1 ANN401; 1 BLE001, held 906
shared_store_launch.py   1 PLC0415                907
write_session_shapes.py  1 ANN401                 938, writer b
```

**S3. Deprecated forms.** `git grep -nE 'Runtime\(|\.run\(|external=|resume_event' -- 'harness/*.py'`: `write_session_shapes.py:134` (938, writer b). Nothing in this writer's files.

**S4. What names the two files.** `git grep -nE 'file_service_parity|gate_index'`, without history: `package.json`, the runbook, `README.md` and `WORKING_AGREEMENT.md` by the paths that stay; `py_regex.ts:44` and `WORKING_AGREEMENT.md:407,664`, which name something inside the parity gate (901); `check_gate_index.py:11`, `run_gates.ts:7` (902); `run_flows.ts:12`, `smallest_test_set.ts:9`, which keep their import; `source_files.py:14`, which stays.

**S5. The parity gate's declarations.** A read-only program over TypeScript's own checker listed 244 top-level declarations, what each uses of the others, and what of the imports. The plan of the modules was checked against it: every declaration has one home, no module imports in a circle, and each opening of card 901 imports what its module uses and nothing else.

**S6. The held findings of the parity gate.** ESLint with no suppressions: 113 of `id-length`, none other. `check_names.findings`: 27.

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `file_service_parity.ts` 1–105 | an opening text of 105 lines that tells the gate's growth by sprint | 901 |
| `file_service_parity.ts` 156–211 | three variables and a table of the module, written by the checks, the timings and `main` | 901 |
| `file_service_parity.ts` 2951, 3883, 4151, 4905 | the Python is started from a folder worked out from the file's own place | 901 |
| `smallest_test_set.ts`, `selectGates` | knows a gate by its one file, and would no longer see a change in the parity gate's cases | 901 |
| `check_gate_index.py` | reads the entries of one file | 902 |
| `observe.py`, `main` | the list, the shared store, the play, and two reports in one function | 905 |
| `shared_store.py`, `play_shared_store` | the requests of three steps inside the function that starts the daemons | 906 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 901 | the-parity-gate-is-a-program-in-modules | move | `file_service_parity.ts`, its folder of 32 modules; `smallest_test_set.ts`, the baselines | 417, 423, 601, 629, 630, 673, 678, 691, 821, 851, 876–879, 895 |
| 902 | the-gate-index-is-put-together-from-its-parts | move | `gate_index.ts`, its folder of eight modules; the check of the index and its test; `run_gates.ts` | 601, 691, 821, 851, 883, 894, 901 |
| 903 | a-scene-reads-a-record-with-substrate | finish | `scene.py`, `scenes_attachments.py` | 419, 900 |
| 904 | a-played-scene-has-a-type | finish | `scene_report.py`, `stable_names.py` | 900 |
| 905 | the-observation-tool-plays-then-reports | finish | `observe.py` | 904 |
| 906 | the-shared-store-passes-through-three-named-steps | finish | `shared_store.py` | 903 |
| 907 | the-launcher-loads-substrate-after-it-is-checked | finish | `shared_store_launch.py` | 900 |

901 is one card by the rule of `CHUNKS.md` and direction 25: a mechanical change that tools make whole is not cut into hand-made pieces. Card 854 cut `sync-kernel.sh` the same way.

## Coverage of the 18 files

| Files | Card |
| --- | --- |
| `file_service_parity.ts`, `gate_index.ts` | 901, 902 |
| `scene.py`, `scenes_attachments.py` | 903 |
| `scene_report.py`, `stable_names.py` | 904 |
| `observe.py`, `shared_store.py`, `shared_store_launch.py` | 905, 906, 907 |
| `scene_list.py`, `scenes_agent.py`, `scenes_fields.py`, `scenes_records.py`, `scenes_refusals.py`, `scenes_runs.py`, `scenes_session.py`, `scenes_shutdown.py`, `scenes_work.py` | no change: read whole against rules 8 and 11 to 21. Each description says what its scenes do, each scene is a list of requests with their labels, and no code finds anything |

No test goes. One is added, in 902.

## Old against new

| Card | Compared |
| --- | --- |
| 901 | the whole gate before and after: every `PASS`, `FAIL` and parity row in its order, the cases timed, the last line; then a planted wrong answer, which must exit 1; then one module changed against a commit of the files as they stand, which must select the gate |
| 902 | the index as JSON, byte for byte; the check's count; an entry taken out, which the check must name |
| 903 | a stream, a page and a list read as an answer; two scenes played |
| 904 | both modules over one value with each kind of field, and a report of four lines |
| 905 | the help, the list and three refusals, with their exit codes, both scripts under the name `observe.py`; two scenes played against the same checkout |
| 906 | every request and the recording, whole and broken at two steps, with made-up launches |
| 907 | the test of the launcher, with three made-up installs |

901 runs the gate twice, one after the other and with nothing beside it, because some of its checks read a clock.

## What differs

- **Opening texts.** They say what each file does, and the 105 lines of the parity gate are told by the modules they speak of.
- **`smallest_test_set.ts`** selects a gate for a change in the folder that bears its name, as it did when the cases stood in its file.
- Nothing else: gates, cases, sets, order, output, variables, artifacts and exit codes are as today, and no check is stricter or looser.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| Where the pieces of the two files stand | a folder beside each, with its name; the file keeps its path | the form says both are cut and not where; `package.json`, the index, the runbook and two checks name the files by path; card 854 |
| The names of the modules | chosen by the cards for what each does | a name inside a part is left to the writer |
| How the index is cut | seven runs of entries, in their order | a code fact: `run_gates.ts` runs a set in the order of the index |
| Who writes what the parity gate has found | `report.ts` alone | rules 15 and 18 |

## Cross-package

- **`writer-harness-b`**. Cards for `write_session_shapes.py` and `prompt_after_change.py` were written by both of us. Mine, 908 and 909, were withdrawn and their files removed, because 938 and 939 do the same and 940 names them. It was told by message of that, of 903–907 before 940, of the names the modules of 901 take from the library, and of where `GateEntry` stands after 902.
- **`app-tests-layout`**. Its 941 renames `_quit_daemon` and `_damaged_record` in `harness/observation/` by a command, after these cards. 903 to 907 keep the import lines it changes.
- **`closing`**. The runbook's table of hooks says every gate has an entry "in `harness/gate_index.ts`"; after 902 the entry stands in one of its lists.

## To report

1. **`source_files.py` still passes over the name `gate_index.ts`** in the checks of size and names, and `tests/test_check_baseline_gates.py` asks for it. The file is 33 lines after 902, and its lists have other names, so they are read. Taking the name out would make a check read more, so no card does.
2. **The parity gate on this machine.** `DECK-electron-hosts.md` found the runbook's command failing for want of substrate's extras; `c8944615` has since made the harness start the server in the app's own environment. 901 uses the runbook's command, as 629 and 630 do. If its first run fails, the builder stops before anything is changed.

## Found and left

- `make`, which puts a route and a query into a case, stands five times in the parity gate's case modules. 901 moves bodies and joins none.
- `GateEntry.drives` is set by no entry.
- In `scenes_work.py`, `interrupted_turn` asks whether `"deterministic"` is in a label, and no label holds it.
- `Session` in `shared_store.py` stays a `@dataclass` until after pass 6 (direction 27).

## For the close of the pass

The whole parity gate, with every group; the set `electron` once, which reads the new index; `observe.py --compare` of two checkouts. The shared store needs two checkouts with their own installed substrate, and a person starts it.

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist, the app's form; the five decks the brief names; of the kit its six documents at the top beside `AGENTS.md`, `grammar/`, `foundations/` and the card template, with `AGENTS.md` as the session loads it; the 18 files of the group, `write_session_shapes.py` and `prompt_after_change.py`. `CHUNKS.md` was read in its table, its section on this group and its end.

Read whole with `cat`: the kit's other templates, `handoffs/`, `lib/sdd.py` and `example/`; `run_gates.ts`, `check_gate_index.py`, `source_files.py`, `check_file_size.py`, `check_names.py`, `smallest_test_set.ts`, which 901 and 902 change in part; `test_observation_tool.py`, `test_store_compatibility.py`, `test_harness_session_shapes_fixture.py`, `test_harness_embedded_python.py`; the settings `ruff.toml`, the hook's list, `knip.jsonc`, `.dependency-cruiser.cjs`, `eslint.config.mjs`. K4 asks for Read on the files a card changes; `cat` gave the same text, and the form is named here.

Read in part, at the lines that change a file of this group or that a card quotes: cards 417, 419, 423, 601, 629, 630, 673, 691, 821, 851, 876, 877, 883, 894, 900, 938–941; `py_regex.ts`; `_quit_daemon.py`; the other decks at the lines that name `harness`. `WORKING_AGREEMENT.md` was read in its rules and in every row that names a file of the group.

Probes, in the scratch folder `harness-a/`:

- `move` of 901 and `list` of 902 on small typed files: the named declarations and entries go over in the order given, and a name that is not there stops the command.
- ESLint's suppression options on two typed files: what stands unused makes the first command exit 2 without `--pass-on-unpruned-suppressions`, and `--prune-suppressions` then takes it out.
- substrate's `wrap_comments.py` and Prettier on two opening texts of 901.
- ruff's `E402` on typed lines: an assignment to a part of `sys.path` between imports is a finding, so the `noqa` of `observe.py` stays.
- A script read card 901 and changed nothing: every declaration is moved once, to the module planned, and is exported when another module uses it.
- The typed comparisons of 903, 904 and 906 ran over today's modules, which stood for both sides: the values they ask for are the ones today's code gives.
- The refusals of `observe.py` that 905 compares: each exits 2 today.

After the review two assertions were written again, by hand. In 905 the old script ran under a longer name, and argparse indents by it, so the help could not be equal. In 901 the question whether a module selects the gate was asked while the entry had changed too, and passed without the new function. Probes for both, in `harness-a/fix/`:

- Today's `observe.py` in a folder and in a copy of it: the five calls say the same, and one word of the help changed in one of them ends the comparison.
- A small repository with a typed gate, one module and the rule of selection in its old and new form. Against `HEAD` both forms select the gate; against the commit of `git stash create` only the new one does. The files, the index and the list of stashes stay as they were.

No card was applied to any copy of the tree. The cut of 901, the new index, and the new forms of 903 to 907 have not been run: the build is their first run. The whole parity gate was not run here either, before or after.

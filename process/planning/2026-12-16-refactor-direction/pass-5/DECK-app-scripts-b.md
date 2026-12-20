# Deck: app-scripts, writer b, cards 876–887, 889–895 and 900

The group is the part of `app-scripts` that goes to `scripts/checks/` and `scripts/generate/`, but for `gen_demo_records.py`: 22 files, all in substrate-ui. `writer-app-scripts-a` has the rest and the moves, cards 851 to 875, and its card 865 also has `demo_topologies.py`, one of the 22, because the two demo files change together. The cards are written against substrate-ui `c8944615` and quote each file as the earlier cards leave it, 851 and 852 the last of them. Numbers 888 and 896–899 are unused, and no row is left unwritten.

All cards are committed in substrate-ui. They run after 852, in the order of their numbers. 900 runs last of the whole group: after 895 and after every card of `writer-app-scripts-a` that changes Python.

## Concerns

1. The entries of the earlier groups are folded into the shared baselines, and the empty `.gitkeep` goes.
2. Rules 11 to 21 and descriptions without history for every check and generator.
3. `gen_kinds.py` imports at its top.
4. Every code of the standard is on, and what is set aside names its folder, its reason and the group that closes it.
5. Every check finds what it finds today, and every generator writes the same bytes.
6. A check fails, naming the place, when a place it is set to read is gone or gives it no file (the form, "What a move takes with it"; the supervisor's ruling on this deck). `check_complexity.py` reads `scripts/` at any depth (the same ruling).

## Searches

Run from the root of substrate-ui at `c8944615`.

**S1. The codes.** `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select <the 30 codes> scripts demo_topologies.py gen_demo_records.py`: 63 findings, of which 25 are `INP001`, which does not apply to scripts. In this writer's files:

```
gen_kinds.py                     16 PLC0415            885
gen_parked_session_record.py      2 ANN401             887
demo_topologies.py                5 ANN401             865, writer a
```

The other 15 are `writer-app-scripts-a`'s.

**S2. The trees that still break them.** The same command without `INP001`: `tests/` 556 findings in twelve codes; `harness/` 55, of which 39 are in the two frozen files of `harness/fixtures/code/` and the other 16 are `PLC0415` and `ANN401`. `vulture_whitelist.py` and `signals_gen.py` have none. Card 900.

**S3. The entries.** `grep -hoE 'scripts/baselines/entries/[a-z0-9-]+\.json' cards/*.md | sort -u`: 23 files, 18 of `electron-hosts`, three of `window-editor`, `window-app.json` and `window-move.json`. Two more are committed, `electron-main-M19.json` and `harness-F17.json`. Card 876.

**S4. What reads the folder of entries.** `git grep -n 'entries' -- .dependency-cruiser.cjs scripts`: `.dependency-cruiser.cjs:4,5`, which throws when the folder is gone, and `baselines/entries.py`, which does not. Card 876.

**S5. History.** `git grep -nEi 'sprint|audit|review 20|addendum'` over the 22 files: `check_complexity.py`, `check_dead_code.py`, `check_vocabulary_parity.ts`, `gen_kinds.py`, `gen_signals.py`, `gen_parked_session_record.py`, `build_syllables_cmudict.py`, `make_icon.py`, `render_design_frames.ts`, `mutate_changed.sh`.

**S6. Deprecated forms.** `git grep -nE 'external=|Runtime\(|resume_event='` over the same files: `demo_topologies.py:80` (865, writer a), `gen_ci_records.py:37` and `gen_parked_session_record.py:117,124` (446, 887).

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `check_names.py`, `check_private_imports.py` | one rule and one form of baseline written twice; the form a third time in `check_file_size.py`, a fourth in `fold_entries.py` | 877–879 |
| `check_complexity.py`, `run_ruff` | lists the files and runs ruff | 880 |
| `check_code_unchanged.py` | a change is a letter and a list whose first and last items have meanings; no test covers the check | 882 |
| `check_gate_index.py` | no function says what it takes | 883 |
| `check_server_refs.py` | a set still named `daemon` | 883 |
| `check_vocabulary_parity.ts` | a list of the module that one function fills and another reads; three functions over the complexity limit, 24 short names, held in `eslint-suppressions.json` | 884 |
| `gen_kinds.py` | the object of an enum written out three times, the head of a file four | 885 |
| `gen_parked_session_record.py` | a bare function as a Trigger's `when`, a deprecated form; `demo_topologies.py` had the other one of the 22 files (865, writer a) | 887 |
| `gen_signals.py` | each function knows the keys of the vocabulary's dicts | 886 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 876 | the-entries-are-folded-into-the-baselines | fold | the baselines by their script; `.dependency-cruiser.cjs` | 651–681, 731–763, 781–799, 821–825, 851, 852 |
| 877 | a-baseline-is-read-and-written-in-one-place | finish | `baselines/entries.py`, `fold_entries.py` | 876 |
| 878 | two-checks-share-one-form-of-baseline | finish | `baselines/entries.py`, `check_private_imports.py` | 877 |
| 879 | the-check-of-names-reads-its-baseline-like-the-others | finish | `check_names.py`, `check_file_size.py` | 877, 878 |
| 880 | the-complexity-check-names-its-steps | finish | `check_complexity.py` | 601, 602, 851, 852, 877 |
| 881 | the-dead-code-check-reads-one-finding-at-a-time | finish | `check_dead_code.py` | 602, 851, 852, 877 |
| 882 | a-changed-file-has-a-type | finish | `check_code_unchanged.py` | 851, 876 |
| 883 | two-checks-of-names-in-text-say-what-they-take | finish | `check_gate_index.py`, `check_server_refs.py` | 601, 821, 851, 876 |
| 884 | the-vocabulary-check-finds-each-kind-of-drift-apart | finish | `check_vocabulary_parity.ts` | 601, 602, 691, 821, 823, 851 |
| 885 | the-generator-of-kinds-imports-at-its-top | finish | `gen_kinds.py` | 443, 452, 453, 463, 551–583, 601, 821, 851 |
| 886 | a-tag-of-the-vocabulary-has-a-type | finish | `gen_signals.py` | 691, 821, 851 |
| 887 | the-committed-records-come-from-a-topologys-own-run | finish | `gen_ci_records.py`, `gen_parked_session_record.py` | 446, 452, 453, 851 |
| 889 | the-icon-and-the-syllables-are-made-in-named-steps | finish | `make_icon.py`, `build_syllables_cmudict.py` | 851 |
| 890 | two-tools-run-by-hand-say-what-they-do | docstring | `mutate_changed.sh`, `render_design_frames.ts` | 416, 821, 851, 852 |
| 891 | a-repository-that-gives-no-file-fails-its-checks | add | `source_files.py`, one line of `check_private_imports.py`; their test | 851, 878, 879 |
| 892 | the-complexity-check-reads-every-script | finish | `check_complexity.py`, its test | 854, 880, 891 |
| 893 | the-dead-code-check-fails-on-an-empty-folder | finish | `check_dead_code.py`, its test | 691, 821, 881, 891 |
| 894 | two-more-checks-fail-on-an-empty-folder | finish | `check_gate_index.py`, `check_server_refs.py`; a test and a new one | 883, 891 |
| 895 | the-vocabulary-check-fails-on-an-empty-folder | finish | `check_vocabulary_parity.ts` | 884 |
| 900 | the-codes-of-the-standard-are-on | finish | `ruff.toml` | 1143–1145, 402–618, 626–645, 851 and after of writer a, 876–887, 889–895 |

Changed by two cards, in the order of the numbers: `check_private_imports.py` (878, 891), `check_complexity.py` (880, 892), `check_dead_code.py` (881, 893), `check_gate_index.py` and `check_server_refs.py` (883, 894), `check_vocabulary_parity.ts` (884, 895). 876 to 890 were taken before the ruling, and stay as they were. `baselines/entries.py` is changed by 877 and 878; `names.json` by 876, 882 and 883, one line each after the fold, and by 855 to 857 of the other writer.

## Coverage of the 22 files

| Files | Card |
| --- | --- |
| `scripts/baselines/entries.py`, `fold_entries.py` | 877, 878 |
| `check_private_imports.py`, `check_names.py`, `check_file_size.py` | 878, 879, 891 |
| `check_complexity.py`, `check_dead_code.py`, `check_code_unchanged.py` | 880 and 892, 881 and 893, 882 |
| `check_gate_index.py`, `check_server_refs.py`, `check_vocabulary_parity.ts` | 883 and 894, 884 and 895 |
| `mutate_changed.sh`, `render_design_frames.ts` | 890 |
| `source_files.py` | 891 |
| `smallest_test_set.ts` | no change: read against rules 8 and 11 to 21; its description says what it does, and each choice of tests has its function. 851 gives it the new folders |
| `gen_kinds.py`, `gen_signals.py` | 885, 886 |
| `gen_ci_records.py`, `gen_parked_session_record.py` | 887 |
| `demo_topologies.py` | 865, of `writer-app-scripts-a` |
| `make_icon.py`, `build_syllables_cmudict.py` | 889 |

No test goes. Two of `test_check_complexity.py` are written again, because they expected a pass where folders were missing (892); every assertion they made about ruff's command stands. Nine lines of `test_check_baseline_gates.py` (891) and the fixture of `test_check_dead_code.py` (893) give the checks the files they now ask for.

## What each check asks of the tree

| Check | Fails by name when one of these gives nothing | Card |
| --- | --- | --- |
| `check_file_size.py`, `check_names.py` | substrate-ui, substrate: Python or TypeScript | 891 |
| `check_private_imports.py` | substrate-ui, substrate: Python | 891 |
| `check_complexity.py` | `backend`, `topologies`, `command_line`, `scripts`, and each module at the root | 892 |
| `check_dead_code.py` | `src`, `harness` for knip; the four Python folders for vulture | 893 |
| `check_gate_index.py`, `check_server_refs.py` | `harness`; `backend` | 894 |
| `check_vocabulary_parity.ts` | each path of `SCAN_PATHS` | 895 |
| `check_code_unchanged.py` | nothing: it reads the files that differ from a revision, and an empty list is its pass | — |

`smallest_test_set.ts` and `mutate_changed.sh` also start from a list of changes, and judge nothing. No hook of these checks is given the staged files: each sets `pass_filenames: false`.

## Old against new

Each card that rewrites a check or a generator runs both forms before its commit. The old one comes from `git show HEAD:`.

| Card | Compared |
| --- | --- |
| 876 | what every check holds, before and after the fold |
| 877 | the bytes both folds write from one made-up entry |
| 878, 879 | output, exit code and baseline: as it is, with an empty one, after `--update`; for names, retired words too |
| 880, 881 | the command to ruff; output, exit code and baseline with and without `--prune`, for three baselines |
| 882 | eight calls in the repository; seven kinds of change in a small repository made for it |
| 883 | the repository, and planted faults in a small one |
| 884 | both streams and the exit code, for the repository and twelve planted faults |
| 885, 886 | the generated files, a stale one, and a made-up vocabulary |
| 887 | records event for event |
| 889 | the table's bytes, the icon's pixels, the refusals |

## What differs

- **A file that is there and cannot be read** stops `check_vocabulary_parity.ts` with Node's error; it was passed over without a word (rule 19). git gives no such file.
- **A record that holds a kind whose name merely contains `SessionEnded`** would no longer be refused by `gen_parked_session_record.py`. The session has no such kind.
- **A place that gives a check no file** fails it, where it passed (891–895).
- **`check_complexity.py` reads more:** `scripts/checks/baselines/entries.py` and the modules of `scripts/release/sync_kernel/` (892). No entry is added for them.
- Nothing else: options, words, order, streams, exit codes and generated bytes are as today.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| When the entries are folded | first, right after the moves | the brief: after every card that writes one. A later change of a baseline then goes into the shared file |
| What `.dependency-cruiser.cjs` does without the folder | reads it as an empty one | a code fact: git keeps no empty folder, and `readdirSync` throws |
| Where the shared form of a baseline stands | `baselines/entries.py` | the module that applies an entry over a baseline already |
| The types of `gen_signals.py` | `NamedTuple` | a code fact: the script runs under a plain `python3`, so no msgspec; direction 27 bars `@dataclass` |
| The codes set aside for `tests/` and `harness/` | one line for each folder, with the codes found there today | the standard, "Tooling" |
| Where the helper for an empty place stands | `require_files` in `source_files.py` | the checks stand beside that module, and it lists files for three of them already |
| A module at the root that is gone | fails `check_complexity.py` like a folder | a code fact: ruff warns and passes; vulture refuses such a path itself |
| The helper for the TypeScript check | the same words, in the check | a Python function cannot serve it |
| Names of private steps and types | chosen by the cards | a name inside a part is left to the writer |

## Cross-package

- **`harness`** takes `PLC0415` and `ANN401` out of the line `harness/**` of `ruff.toml`. The frozen files keep their own line for good. A card that needs an entry under `scripts/checks/baselines/entries/` makes the folder, and folds it before the pass closes.
- **`app-tests-daemon`** and **`app-tests-session`** take the codes from `S110` on out of the line `tests/**`; the later of the two leaves `INP001`, `S101`, `S102`, `S108` and `S310`. The tests of these checks name private things of the modules they test: `cc.run_ruff`, `BASELINE`, `REPOSITORIES`. The cards here keep every such name, so those groups may change both together. `check_code_unchanged.py` has no test. 894 writes the first one of `check_gate_index.py`, in `tests/scripts/`.
- **`writer-app-scripts-a`** was told by message that 876 folds the entries, that its Python comes before 900, and to send any code a file must keep for a lasting reason. It was first told, wrongly, that `gen_demo_records.py` resumes the demo; a second message took that back. A card 888 for `demo_topologies.py` was written here and withdrawn, because 865 does the same.
- **`closing`**: the comments of `.pre-commit-config.yaml` and CI still tell of sprints, and `.pre-commit-config.yaml` says why these checks exist. The hook `eslint-directive-reasons` is a `grep` written in that file. By its text it passes when a folder it names is gone, because only what `grep` prints is judged; it is no check of `scripts/checks/`, so no card here changes it. The structure test of substrate-ui is the closing group's, by the supervisor's ruling.

## To report

Nothing is open. The three points first reported here were answered: a check that finds no file fails (891–895), `check_complexity.py` reads `scripts/` at any depth (892), and the structure test is `closing`'s. No function in the text of cards 854 to 857 is over the limit, so none went back to `writer-app-scripts-a`; 892 is the first run over the files as built.

**The review** found two faults, and both are mended. Card 884 had a line of 105 characters in its opening comment, which ESLint refuses (`reviewer-11.md`, 3). Card 887 wrote a bare function as a Trigger's `when`, which S6 had not searched for; it is a Predicate now (`reviewer-coverage.md`, 5). The parked record does not change for it, because the Trigger has a name of its own.

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist, the app's form, `CHUNKS.md`; the six decks the brief names; of the kit its documents at the top and the card template, with `AGENTS.md` as the session loads it; `foundations/`, `grammar/`, `handoffs/`, `lib/sdd.py` and `example/`, printed to files and read there; the 22 files; cards 851, 852 and 857. Read whole as printed by `cat`: the kit's other templates, `gen_demo_records.py`, the hook and its list, CI, `ruff.toml`, `.importlinter`, `.dependency-cruiser.cjs`, `setup.cfg`, `pytest.ini`, `.coveragerc`, the six tests of the checks and generators, `tests/conftest.py`, cards 392, 413, 414, 446 and 452.

Read in part, at the lines that change a file of this group: cards 416, 419, 443, 453, 601, 602, 691, 821, 823, 854 and 855. Every other earlier card was searched for the names of the 22 files. The rows of the registry in `WORKING_AGREEMENT.md` that name these files were read whole, and the rows of its dated log cut at 1,200 characters; its rules "Comments", "Tone canon", "Build and verification commands" and "Observation contract environment" too.

Cards 876 to 880 were first written before 851 and 852 were on disk, from their writer's message, and then read against both. Cards 878 and 879 were written again, because 877 had held a function nothing used until 878.

Probes, in the scratch folder `app-scripts-b/`:

- Today's eleven checks and generators in check mode, as they are: all exit 0.
- ruff's `E402` on a few typed lines: a change of `sys.path` between imports is allowed, and an assignment between them is not.
- The settings of card 900 in a scratch `ruff.toml`, over typed text under seven paths and over `harness/` and `tests/` as they stand: the codes fall as the card says, and both trees pass.
- A typed topology of two stages with an input Producer: it pauses, resumes through `Topology.resume`, and a refused approval starts nothing.
- The word each tag and field gives under the old `pascal` and `str.capitalize`: the same for every one.
- A typed topology whose Trigger asks the same rule as a function and as a Predicate: the records are equal when the Trigger has a name; without one, its id loses the function's name.
- `Path.glob` on a folder that is not there gives nothing.
- ruff over a module that is gone warns and exits 0; vulture over a path that is gone exits 1, and over an empty folder 0.
- A script sent each block of Python in cards 854 to 857 through ruff's `C901` at 10, and changed none: no finding.
- A script read the cards and changed none. It sent each block of Python through ruff, the TypeScript of 884 through Prettier, and each shell comparison through `bash -n`, and looked up each old block in the tree. It found two lines laid out otherwise, mended by hand. The one old block not in the tree is text that 877 writes.

No card was applied to any copy of the tree. The new code of the checks and generators has not been run, and neither have the comparisons the cards carry: the build is their first run.

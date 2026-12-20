# Deck: closing, writer b (substrate-ui), cards 1111–1123

The group is the settings `CHUNKS.md` lists for substrate-ui, the app's documents that are not history, the new `tests/test_structure.py`, and the app's part of the comparison the plan's gate asks for. Writer a has substrate, cards 1081–1110. The cards are written against substrate-ui `c8944615` and quote each file as cards 381 to 1018 and 1081 to 1090 leave it. Cards 1124–1140 are unused, and no row is left unwritten.

The cards run in the order of their numbers, after every other card of both repositories and after writer a's. All are committed in substrate-ui but for 1121 and 1122, which are committed in substrate. Card 1113 is committed in both: the form's tree in substrate first, then the test.

**What is done and what is not.** Every row has its card or its reason. No card has been applied to a tree, so the checks run on the finished app for the first time at the build.

## Concerns

From the plan, pass 5 and its gate; `FORM-substrate-ui.md`; `CHUNKS.md`; and the brief:

1. What the earlier decks left to `closing` in substrate-ui.
2. `tests/test_structure.py` compares the app's Python with the form's tree and holds the standard's section "The structure test", in the commit hook and CI.
3. Every setting names what is there: no path that is gone, no ignore that nothing needs, no list that misses a folder.
4. `WORKING_AGREEMENT.md`, `README.md`, `docs/` and the runbook say what is so.
5. Nothing of the app is lost from `main` to the end of the pass.

## What the earlier decks left to `closing` in substrate-ui

| Deck | What | Card |
| --- | --- | --- |
| app-imports | `testing_support` in the gate of the packing script and in its test | 1112 |
| session-forms, backend-a | `docs/architecture/session-and-substrate.md`: `bus.py`, and that the library owns the manifests | 1119 |
| backend-a, electron-main, window-move | the `emit_site` notes of the locked vocabulary | none: the vocabulary is locked and changes by its own process, and no check reads the notes |
| backend-a | `string-literal-discipline.md` 139 and 217, in substrate | writer a's 1086 |
| electron-main, window-move | `README.md`, the runbook, `docs/architecture/`, `.githooks/README.md` | 1119, 1120 |
| window-move | `AGENTS.md` and `CLAUDE.md` of the app | none: card 821 gives them the vocabulary's path, and nothing else in them is out of date |
| window-move | substrate's hook names `web/` | card 824 has it |
| window-move | the `AGENTS.md` above both repositories | none: it speaks of the working copy from before the refactor, and is true of it |
| app-scripts-b | the comments of `.pre-commit-config.yaml` and CI tell of sprints | 1117 |
| app-scripts-b | the hook `eslint-directive-reasons` passes on a folder that is gone | 1115 |
| app-scripts-b | the structure test | 1113, 1114 |
| harness-a | the runbook's table says where a gate has its entry | 1120 |
| app-tests-layout | `RUNBOOK.md` of this planning folder names three tests at old places | none: the supervisor brings that file up to date at the close (G5) |
| app-tests-layout, app-tests-backend, app-tests-topology | what the structure test meets: tests in `support/` and `fixtures/`, helpers beside tests, three files at the top of `tests/` | 1113 |
| app-tests-repeated, app-tests-backend, app-tests-topology | the rows of `WORKING_AGREEMENT.md` for the helpers of the tests and the fixtures of the drivers | 1118 |
| the form, "What goes" | the empty `per-turn.md` and `style.md` of the shipped bundle `harness`; no earlier card takes them out | 1111 |
| closing-a | the routes, the tools of a session and the app's commands in the comparison | 1121–1123 |

## Searches

Run from the root of substrate-ui at `c8944615`, each without `_deprecated/`, `runs/`, `process/`, `captures/`, `handoffs/`, `harness/fixtures/`, `BLACKBOARD.md` and `KIT_DIARY.md`.

- **S1. The Python.** `git ls-files '*.py'`, followed through every card that creates, moves or removes a module: 202 modules are the form's to name at the end of the pass. Card 1113 writes them out.
- **S2. Empty files.** `git ls-files | while read -r f; do test -s "$f" || echo "$f"; done`: what is left after 608, 825 and 876 is the two files of card 1111.
- **S3. History in the settings.** `git grep -nEi 'sprint|audit|ratified|stage [0-9]|review' -- .pre-commit-config.yaml .github knip.jsonc setup.cfg .coveragerc .gitignore audit-ci.jsonc ruff.toml electron-builder.config.js .githooks package.json`: twelve files. Card 1117.
- **S4. Ignores.** Each ignore of `knip.jsonc`, `.jscpd.json`, `.nycrc.json`, `stryker.config.json`, `eslint.config.mjs`, `harness/tsconfig.json` and `vulture_whitelist.py` was taken away in turn in a scratch copy of the setting, and the tool run. Card 1116.
- **S5. The runbook.** Paths, counts and numbers of lines in `RUNBOOK-2026-12-18-project-r13.md`, by the pattern of card 1120's first assertion: 54 paths, three references to a line.
- **S6. What the app offers.** The readers of card 1122 over `main`: 53 routes, 13 commands, 48 options, 2 applications with 4 inputs, 11 tools, 37 Structs with 169 fields, 337 in all. The tool events the app took from substrate, read at `pass1-before-build`, add 4 Structs, 20 fields and 2 values: 363. Over `c8944615` the 337 are there with the same defaults. The 26 are told as lost, because the session declares them only from card 393 on.

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `.githooks/README.md` | lists seven hooks of 21 | 1119 |
| `.githooks/pre-commit` | says thirteen checks run | 1117 |
| `dependabot.yml` | says the Python packages are those of substrate's lock | 1117 |
| the runbook, chapter 13 | says the runbook is never edited in place, where `WORKING_AGREEMENT.md` says it is | 1120 |
| the runbook and `WORKING_AGREEMENT.md` | say 18 advisories, where `audit-ci.jsonc` lists 21 | 1118, 1120 |
| `WORKING_AGREEMENT.md` | `import-cycles` with one rule and four known cycles; today many rules, and no cycle is held | 1118 |
| `knip.jsonc` | an ignore for `harness/shakeout/editor_large_text.ts`, which is in no folder | 1116 |
| `compare_offers.py` with the app's readers | over the 500 lines the app's size check allows, which reads substrate's files too | 1121 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 1111 | a-bundle-ships-no-empty-file | remove | two files of the bundle `harness` | 510, 608, 951 |
| 1112 | the-gate-of-the-runtime-knows-one-package-of-test-helpers | finish | `fetch-python-runtime.sh`, its test; installs substrate again | 402, 851, 864, 949, 1081–1110 |
| 1113 | the-structure-test-holds-the-app-to-its-form | add | `tests/test_structure.py`; the form's tree; one description | 315, 421–645, 852, 941–1018, 1111, 1112 |
| 1114 | the-commit-hook-runs-the-structure-test | add | `.pre-commit-config.yaml`, one line of `smallest_test_set.ts` | 821, 851, 900, 943–955, 1113 |
| 1115 | the-check-of-reasons-fails-on-a-folder-that-is-gone | finish | `.pre-commit-config.yaml` | 691, 821, 1114 |
| 1116 | a-setting-ignores-only-what-is-there | finish | seven settings | 821, 851, 852, 858, 865, 876, 901, 902, 920, 1113 |
| 1117 | the-settings-say-what-they-hold | docstring | twelve settings, comments alone | 602, 691, 821, 851, 1018, 1114–1116 |
| 1118 | the-working-agreement-names-what-is-there | docstring | `WORKING_AGREEMENT.md` | 941–1018, 1113–1117 |
| 1119 | the-readme-and-the-guide-describe-the-app-as-it-is | docstring | `README.md`, `.githooks/README.md`, `session-and-substrate.md` | 411, 420, 443, 451–453, 601, 602, 691, 692, 821–823, 851, 902, 1114 |
| 1120 | the-runbook-names-the-checks-and-files-of-today | docstring | the app's runbook | 402, 404, 420, 601, 602, 691, 692, 821–823, 851, 902, 949, 1085, 1114–1118 |
| 1121 | what-a-commit-offers-is-read-in-a-module-of-its-own, in substrate | move | `scripts/offers.py`, `compare_offers.py`; imports of the test | 1087–1090 |
| 1122 | the-comparison-reads-the-offers-of-the-app, in substrate | add | `scripts/offers.py`, its test; `compare_offers.py`, its description and the argument `--tool-events` | 1121 |
| 1123 | nothing-of-the-app-is-lost-since-main | add | `scripts/checks/offer_changes.toml` | 1122 and every card of substrate-ui |

Changed by more than one card, in the order of the numbers: `.pre-commit-config.yaml` (1114, 1115, 1117), `vulture_whitelist.py` (1113, 1116), `knip.jsonc` (1116, 1117), `WORKING_AGREEMENT.md` (1118, 1123), `scripts/offers.py`, `compare_offers.py` and their test (1121, 1122).

## Coverage of the settings

| Setting | Card |
| --- | --- |
| `.pre-commit-config.yaml` | 1114, 1115, 1117 |
| `.github/workflows/`, `package.json`, `electron-builder.config.js`, `ruff.toml`, `setup.cfg`, `.coveragerc` | 1117 |
| `knip.jsonc` | 1116, 1117 |
| `.jscpd.json`, `.nycrc.json`, `stryker.config.json`, `eslint.config.mjs`, `harness/tsconfig.json` | 1116 |
| `vulture_whitelist.py` | 1113, 1116 |
| `WORKING_AGREEMENT.md` | 1118 |
| `pyproject.toml`, `uv.lock`, `.importlinter`, `tsconfig.json`, `src/tsconfig.json`, `scripts/tsconfig.json`, `vite.config.ts`, `.dependency-cruiser.cjs`, `mypy.ini`, `pytest.ini` | no change: read against the tree as the cards leave it, and every name in them is there |
| `eslint-suppressions.json`, `.dependency-cruiser-known-violations.json`, the baselines of `scripts/checks/`, `harness/library/product_imports.json` | no change: data of checks that fail on a stale entry, so each card keeps its own lines |

Outside the list: `.githooks/pre-commit`, `.gitignore`, `audit-ci.jsonc` and `dependabot.yml` (1117). `.gitleaks.toml`, `.git-blame-ignore-revs`, `.prettierignore` and `gitleaks-baseline.json` were read and stay.

## What differs

- **The commit hook and CI have one check more** (1114). The form asks for it.
- **`eslint-directive-reasons` fails on a folder with no file** (1115). The form names this one way in which a check becomes stricter.
- **The description in `package.json`** says what the app is (1117). No code reads it.
- **`npm run knip`, `dup` and the others find what they find today** (1116); a spare ignore is gone.
- **The bundle `harness` is two files and not four** (1111). It loads to the same bundle.
- Nothing else: no route, command, option, tool, application, record, default or text of the app changes.

## The comparison

`../substrate/scripts/compare_offers.py main HEAD scripts/checks/offer_changes.toml --tool-events ../substrate pass1-before-build`, from the app's folder. In substrate-ui the state from before the refactor is `main`, `ca6087b5`: the first commit after it is card 470 of pass 1. `origin/main` is older and offers the same 363 things. Writer a's program is the one program; card 1122 adds five readers to its table and the argument `--tool-events`, and card 1123 the app's own list. Writer a proposed this by message and named the functions that changed late in card 1088. None of them is quoted by 1122, which was checked against the card as it stands after that change. As writer a asked, 1122 runs the comparison of 1089 again.

Today's state shows nothing lost but the 26 tool events that card 393 brings. With that card's text, the moves of card 851 and the moves of the two folders made in memory, all 363 offers are kept: the list of card 1123 names 28 options that move, and every other offer has its name and its default.

**What the review found (findings 5 and 6).** The program did not see the five tool events, which crossed from substrate to the session, nor `--host` and `--port` of `server.py`. Card 1122 reads both, and the default of every field, and has a test for each that shows the loss told. Card 1123 also checks the values behind `HOST` and `PORT`, because the comparison reads their names. With field defaults read, substrate's own comparison tells the same losses as before and no changed default, and no card of the pass writes another default for one of the 64 fields that have one.

**What it still does not read** stands in the notes of 1123: the query, the body and the answer of a request, the environment, `config.toml`, slash commands, the menu, the native channels, the scripts of `package.json`, arguments read from `sys.argv`, the options of `release.sh` and `observe.py`, the projections of a record, the session's 28 enums outside `events.py`, the types of fields, the other keys of a manifest, and the shipped guidance.

The three manifests that stood in substrate at `pass1-before-build` and are the app's now cross from one repository to the other, which the program does not follow. Card 1123 compares them itself: the same names, inputs and defaults.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| How the structure test knows the modules that keep their names "from" a folder | the form's tree writes every one out, with the names the cards give | the brief; checklist F4 |
| Where the app's list of moved names stands | `scripts/checks/offer_changes.toml` | the form's table gives `scripts/checks/` to the checks and their data; writer a's deck asks for "a list of its own in substrate-ui" |
| How the program stays under 500 lines | the readers in `scripts/offers.py`, cut at two lines of the program | rule 11; the app's size check reads substrate |
| The runbook: a new round or an edit | an edit in place, with the old text in `process/archive/` | `WORKING_AGREEMENT.md`, "Documents"; the round was changed so before, and cards 601 to 949 change it so |
| The edition of `WORKING_AGREEMENT.md` from before the pass | `process/archive/` | the project's practice |
| What the README of the hooks says of the list | it points to it | rule 16 |
| Names of functions, tests and rows | chosen by the cards | a name inside a file is left to the writer |

## Cross-package

- **Substrate.** 1113 changes `FORM-substrate-ui.md`; 1121 and 1122 change `scripts/`, one test and one row of `process/WORKING_AGREEMENT.md`.
- **Writer a.** 1112 installs substrate after 1081 and every later card of writer a. 1120 names `RUNBOOK-2026-12-20-substrate-r8.md`, which 1085 makes. 1121 goes by two lines of `compare_offers.py` and quotes nothing between them; 1122 quotes places of it and of its test, as card 1088 stood on 2026-12-20 at 03:41. A later change of one of those places changes 1122. After the review 1088 gives `Offer` and `Declaration` a method `to_text` in place of `__str__`, because the app's gate of names refuses `str`. That touches none of the places quoted, and neither card needed a change for it. The corrections of 1122 after the review were made on that text.
- **The build order.** 1121 runs after 1087 to 1090. 1123 is the last card of the pass.
- **`CLOSE.md`** holds the output of 1089's command and of 1123's.

## To report

1. **Two rows of `WORKING_AGREEMENT.md`, "Documents", give directions of 2026-12-13 and 2026-12-14** with the editions that were current then. They are the Architect's words, and no card changes them.
2. **A rule of the runbook names one file where it meant all of main.** Chapter 8A.4 asks for a new review of Electron's checklist when `src/main/index.ts` or the preload script changes. When it was written, `electron/main.ts` held the windows it speaks of; they are in `src/main/windows/` now. Widening it is a ruling, and no card makes it.
3. **The baseline of `gen_demo_records.py`.** Its topology still gets `baseline=`, and `tests/backend/runs/test_read_api.py` reads it. Three earlier decks report it. Pass 6 ends what that test reads, so it needs a ruling before then.
4. **The opening texts of the window's and the harness's TypeScript** still tell of sprints, 173 files in the window. `DECK-window-move.md` and `DECK-harness-b.md` report them. The plan names no such work, and no card is written.

5. **The comparison does not read everything the app offers.** The kinds it passes over are listed above. Whether the plan's gate asks for any of them is for the supervisor to say.

## How it was read, and the probes

**The context was summarized four times.**

1. Before card 1111. The documents were read again whole, and then the card was written.
2. After 1112 and before 1113. Cards 1113, 1114, 1115 and 1116 were written before the documents were read again, against T1a. The standard, the brief's documents, the 21 decks, the kit, the working agreement and the structure test were then read whole, and the four cards held against them. One count in 1115 was corrected, and nothing else.
3. After 1118 and before 1119. The rows of two helpers in card 1118 were mended, and the first probe of the comparison was run, before the documents were read again. They were then read whole, card 1118 was read again whole beside them, and it needed no further change. 1119 to 1123 were written after that.
4. After the review's findings came and before any was corrected. Card 1117 was corrected, and the new readers were tried in the scratch folder, before the documents were read again, against T1a. The standard, the directions, the plan, the checklist, `FORM-substrate-ui.md` and this deck were then read whole, and 1121, 1122 and 1123 after them; 1122 and 1123 were corrected only then. 1117 was held against the checklist and needed no further change. The other documents of the brief were not read again this time.

Read whole with Read, each of the first three times: the standard and its template, the runbook, the directions, the plan, the checklist, both forms, `CHUNKS.md`, the 21 decks of the app, `DECK-closing-a.md`, the kit's documents at the top, `grammar/`, `foundations/` and the card template, `test_structure_template.py` and substrate's `tests/test_structure.py`; `WORKING_AGREEMENT.md` in five parts that cover it. The kit's other templates, `handoffs/`, `lib/sdd.py` and `example/` were printed whole with `cat`. Every file a card changes by hand was read whole.

Of the earlier cards, read whole: 012, 161, 1081 to 1083, 1088 as it stood at 03:11, with its later changes read as a diff. Read in their edits: 402, 404, 411, 453, 459, 601, 602, 611, 691, 692, 821 to 823, 851, 852, 854, 864, 876, 902, 949, 1085, 1087, 1089. Card 315, which the brief names, was read whole only after all the cards were written. The test of 1113 was then held against it: the seven tests of a module and their helpers are the same, and nothing was changed. The others were searched for the names of the files.

Probes, in the scratch folder `closing-b/`. None is a card applied to a tree, and both repositories were clean but for the cards and this deck:

- The structure test of 1113 over the tree of `c8944615`, and over a small app with one planted fault for each test, which each test found.
- The programs of 1114 and 1115 on the hook's list, changed in scratch; `eslint-directive-reasons` in a small repository.
- knip, jscpd and vulture with each ignore taken away (S4); `tsc -p harness` for the files it reads.
- The settings of 1117 with and without their comments parse to the same values.
- Each old phrase of 1118 and 1120 stands once in the file of today, but for those an earlier card writes.
- The files of 1121 and 1122, lifted from card 1088 and from the cards by a script that wrote to the scratch folder alone: ruff with the standard's codes, the format and mypy in strict mode find nothing, and the 36 tests pass, on the text after the review. The cut program of 1121 gave the same output as the whole one on `pass1-before-build` and HEAD.
- The comparison over the real states of both repositories, and over the app with its moves made in memory.
- Every shell block of the thirteen cards went through `bash -n`: no fault.

## Not done

- No assertion or command of a card was run on the finished tree.
- The window's gates, the packed app and the tests with a live model run at the close (G1).

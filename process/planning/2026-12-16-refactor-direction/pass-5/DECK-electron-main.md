# Deck: electron-main, cards 691–696

The group is the main process of the app, its preload script and what the processes share: 54 files of `electron/` in substrate-ui. The cards are written against substrate-ui `c8944615`. They move the whole of `electron/` to `src/`, the 11 files of `electron-hosts` and the modules cut from them included, and then do what the form asks of main beyond the move. Cards 697–730 are unused, and no row is left unwritten.

All cards are committed in substrate-ui, in the order of their numbers, by one builder. They run after the cards of `backend` and `electron-hosts`, and before `window-move`.

## Concerns

From the plan, pass 5, "The Electron and React layout"; `FORM-substrate-ui.md`, "The app" and "What a move takes with it"; `CHUNKS.md`:

1. `electron/` becomes `src/main`, `src/preload`, `src/window_host`, `src/service_host` and `src/shared`, with `src/tsconfig.json`.
2. Everything that names an old path follows in the card that moves it.
3. `daemon_process.ts` and `daemon_readiness.ts` become `backend_process.ts` and `backend_readiness.ts`.
4. `application.ts` is folded into the entry and the modules it calls, so that the entry does something (comment 23).
5. No opening text tells history (rule 8).
6. No file of the group is over 500 lines: the longest written by hand is `application.ts`, 340. `signals.gen.ts` is generated and not judged.

## Searches

Run from the root of substrate-ui at `c8944615`. `LIVE` is every tracked file but those of `_deprecated/`, `runs/`, `process/`, `captures/`, `handoffs/`, `harness/fixtures/`, `web/vocabulary/signals/`, `BLACKBOARD.md`, `KIT_DIARY.md`, `gitleaks-baseline.json` and `package-lock.json`.

**S1. The paths.** `git grep -nP '(?<![\w.@-])electron/(?:preload…|menu_commands|signals\.gen|identity\.json|tsconfig|(?:main|window_host|service_host)(?=/))'` over `LIVE`: 213 lines. The files:

```
settings   .dependency-cruiser.cjs, electron-builder.config.js, eslint.config.mjs, eslint-suppressions.json,
           knip.jsonc, package.json, tsconfig.json
baselines  scripts/baselines/file_size.json, names.json, entries/electron-main-M19.json;
           harness/library/product_imports.json
scripts    check_vocabulary_parity.ts, gen_signals.py, sync-kernel.sh
tests      test_signals_generated.py, test_sync_kernel.py
documents  RUNBOOK-2026-12-18-project-r13.md, WORKING_AGREEMENT.md, docs/architecture/session-and-substrate.md
web/       surface/menu_commands.ts, window/boot.ts (imports); transport/pane_port_client.ts, window_link.ts
harness/   27 files
electron/  14 files, in their opening texts
```

**S2. The old entry.** `git grep -nP '(?<![\w-])electron/main\.ts'` over `LIVE`, without the dated rows of `WORKING_AGREEMENT.md`: 28 lines. Nineteen tell of code that left the file for a module of its own in an earlier refactor, five with a line number. Card 660 takes one of them away, in `window_host/main.ts`. Card 691, step 4, gives each of the others the module that holds the code now.

**S3. The folder as a word.** `electron/` bare, `"electron"` in a list, `tsc -p electron`, `web harness electron`: `.github/workflows/ci.yml`, `.gitignore`, `.jscpd.json`, `.pre-commit-config.yaml`, `setup.cfg`, `package.json`, `eslint.config.mjs`, `knip.jsonc`, `smallest_test_set.ts`, `check_vocabulary_parity.ts`, `sync-kernel.sh`, `packaged_app_smoke.ts`, `test_harness_driver_profiles.py`, `test_quit_clocks_519.py`, `test_sync_kernel.py`, `gen_signals.py`, the runbook and `WORKING_AGREEMENT.md`.

**S4. The built files.** `git grep -n 'dist-main'` and the places main works out from itself: `package.json` `main`; `create_window.ts` (the preload script); `install_identity.ts` (the identity records); `window_hosts.ts` and `service_host.ts` (the hosts' entries, whose built paths stay); `main_import_clean.ts`, `health_nav_characterization.ts`, `window_host_isolation.ts`, `close_and_cancel.ts` (the gates that read or edit a built file).

**S5. What is no path of the folder**, and stays: `node_modules/electron/`, `electron/cli.js`, the folder `electron/` of a `SUBSTRATE_HOME` with its logs and profile, which about 40 files of the harness and one test read, `harness/gates/electron_main/`, the verb `npm run electron`.

**S6. The two renamed files.** `git grep -nP 'daemon_(process|readiness)(?=\.(?:ts|js)\b|"|\|)'` over `LIVE`: nine imports in eight modules of `electron/main/`, `.dependency-cruiser.cjs`, four lines of `health_nav_characterization.ts`, `test_quit_clocks_519.py`, two rows of `WORKING_AGREEMENT.md`, two lines of the runbook. `tests/test_daemon_open_file_limit.py` has a Python name spelled the same, which stays.

**S7. `application.ts`.** Its rule in `.dependency-cruiser.cjs`, one row of `eslint-suppressions.json`, one of `names.json`, `main_import_clean.ts`, `window_host_isolation.ts`, three rows of `WORKING_AGREEMENT.md`.

**S8. History.** `git grep -nE '^//.*([Ss]print|BLACKBOARD|stage [0-9])|\(sprint' -- electron`: in this group `menu.ts`, `preload.ts`, `build_commits.spec.ts` and a test's name in `invariants_t4.spec.ts`.

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `application.ts` 57–294 | twelve writers of the service host's reports, with their checks, in the module that says the order of the start | 693 |
| `application.ts` 44–55 | two variables of the module, set during the start and read later | 694 |
| `window_host_isolation.ts` 152–174 | the planted fault names a file and a line that the code left; with `HOST_PLANT` set the gate stops before it launches | 694 |
| `preload.ts` 4–7 | calls itself a placeholder | 695 |
| `build_commits.spec.ts` 3 | names `electron/build_commits.js`, gone since it became TypeScript; the searches of S1 to S3 do not ask for it | 691 gives the path its new form, 696 takes the line's history out |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 691 | the-electron-folder-is-src | move | `electron/`, by command, and every file that names it; by hand `install_identity.ts`, `create_window.ts`, `src/tsconfig.json`, two settings, `README.md` | 404, 601, 602 and the later cards of `backend`, 651–681 |
| 692 | the-backends-process-and-its-readiness-have-its-name | move | the two files, by command, and what names them | 691 |
| 693 | the-service-hosts-reports-have-their-module | move | `hosts/service_reports.ts`, `application.ts` | 692 |
| 694 | the-entry-starts-the-app | fold | `index.ts`, `application.ts`; two gates, two rules | 693 |
| 695 | the-menu-and-the-preload-script-say-what-they-are | docstring | `menu.ts`, `preload/index.ts` | 691 |
| 696 | two-specs-of-main-tell-no-history | docstring | `build_commits.spec.ts`, `invariants_t4.spec.ts` | 691 |

691 is one card by the rule of `CHUNKS.md`: a folder that moves whole moves in one card, with every setting that names it.

Changed by more than one card, in the order of the numbers: `.dependency-cruiser.cjs` (691, 692, 694), `eslint.config.mjs` (691, 694), `eslint-suppressions.json` (691, 693), `names.json` (691, 694), `WORKING_AGREEMENT.md` (691–694), `health_nav_characterization.ts` (691, 692), `window_host_isolation.ts` (691, 694), `main_import_clean.ts` (694).

## Coverage of the 54 files

| Files | Cards |
| --- | --- |
| `electron/main.ts` | 691, 694 |
| `main/application.ts` | 691, 692 (two imports), 693, 694 |
| `main/daemon_process.ts`, `daemon_readiness.ts` | 691, 692 |
| `main/install_identity.ts`, `windows/create_window.ts` | 691, by hand: each works out a path; `create_window.ts` also 692 |
| `channels/sender.ts`, `ports/link_posting.ts`, `quit.ts`, `windows/navigation_policy.ts`, `windows/renderer_recovery.ts` | 691, and 692 for one import |
| `main/menu.ts`, `electron/preload.ts` | 691, 695 |
| `__tests__/build_commits.spec.ts`, `invariants_t4.spec.ts` | 691, 696 |
| `electron/menu_commands.ts`, `electron/signals.gen.ts` | 691, to `src/shared/` |
| the other 37: `build_commits.ts`, `deep_links.ts`, `dialogs.ts`, `log_file.ts`, `login_path.ts`, `sender_check.ts`, `channels/native_channels.ts`, the six of `hosts/`, the six of `invariants/`, `ports/link_table.ts`, the six of `trace/`, `windows/window_table.ts`, the nine other specs and their support | 691 moves them, and rewrites an import of `signals.gen` where they have one. Read whole against rules 8 and 11 to 21; what was found and left is below |

`identity.json` and the two `tsconfig.json` files of `electron/` are not in the list of `CHUNKS.md`. Card 691 moves them.

## What differs

- **`WINDOW_FAULTED.where`**, for a preload script that fails to load, is `index.js` and was `preload.js`. Main writes the base name of the file, and the form gives the file the name `src/preload/index.ts`. No gate reads the name of the real file.
- Nothing else: windows, menu, keys, dialogs, links, channels and their answers, ports, restarts, the checks of a message's sender, time limits, the order of the start and of the quit, the place of logs and profile, and the built entries of the two hosts are as today. No check of main is stricter or looser.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| Where the writers of the service host's reports go, when `application.ts` is folded into "the modules it calls" | `src/main/hosts/service_reports.ts` | the project's own plan for this layer, `PLAN-2026-12-10-master-refactor-electron-main.md`, row 13, names the module and what it holds; `WORKING_AGREEMENT.md:46` says they wait there "until the cards that move them" |
| Where `identity.json` goes | `src/main/identity.json` | the form: "main/ … with identity.json" |
| How the settings name the new folders | `eslint.config.mjs` and `src/tsconfig.json` name the five folders; the others name `src` | the window's code comes to `src/renderer/` with lint rules and a `tsconfig` of its own (the form, "The app") |
| What the gate `main_import_clean` loads, when the entry starts the app as it loads | the modules the built entry requires, and one check that the entry starts the app once | the form: "index.ts is the entry and starts the app itself"; the gate's question is asked of the same modules |
| The comments that named `electron/main.ts` for code that left it | each names the module that holds the code | rule 8: a text says what is so |

## Cross-package

Files outside the group that a card changes, each in the lines that name a path:

| Files | Card | Whose |
| --- | --- | --- |
| the modules of `window_host/` and `service_host/` | 691 | electron-hosts, built before |
| `web/surface/menu_commands.ts`, `web/window/boot.ts`, `web/transport/pane_port_client.ts`, `window_link.ts`, `web/editor/link_follow.ts` | 691 | window-move |
| about 35 files of `harness/`; `main_import_clean.ts` and `window_host_isolation.ts` by hand | 691, 692, 694 | harness |
| `scripts/` and its baselines, `tests/test_sync_kernel.py`, `test_quit_clocks_519.py`, `test_signals_generated.py`, `test_harness_driver_profiles.py` | 691, 692, 694 | app-scripts, app-tests |
| `WORKING_AGREEMENT.md`, the runbook, `README.md`, `docs/architecture/` | 691–694 | closing |

For the groups that follow:

- **`window-move`**. `src/tsconfig.json`, `electronFiles` in `eslint.config.mjs` and the rules of `.dependency-cruiser.cjs` name main's five folders and leave `src/renderer/` out. `package.json` (`eslint`, `depcruise`), `.jscpd.json`, `.pre-commit-config.yaml`, `sync-kernel.sh`, `smallest_test_set.ts`, `check_vocabulary_parity.ts` and `packaged_app_smoke.ts` name `src` beside `web`, so there `web` can simply go. `knip.jsonc` gives `src/**/*.ts` and needs `.tsx`. Three specs of `src/main/__tests__/` import `../../../web/vocabulary/envelope_kinds.gen`.
- **`app-scripts`**. `gen_signals.py` writes to `src/shared/`. The keys of `scripts/baselines/entries/electron-hosts-*.json` have the new paths after 691.
- **`harness`**. Several opening texts in `harness/shakeout/` still tell the history of sprints; 691 changes their paths alone.
- **`closing`**. The vocabulary's `emit_site` notes name files of `electron/`. It is locked, and no check reads them.

Card 618 of `backend` changes one value of `invariants_server_pairing.spec.ts`, at its old path. No card here quotes that file: 691 moves it as 618 leaves it. `writer-backend-a` was sent no message.

## For the close of the pass

The packed app, which 691 and 694 change: `packaged_app_smoke`, `lifecycle_gates`, and `two_installs` for the second identity record. The gates that open windows and cover what moved: the whole set `electron`, and the flows `electron_deeplink` and `electron_menu`. `window_host_isolation` with `HOST_PLANT=restart-all` and `health_nav_characterization` with `NAV_PLANT=is-external` and `NAV_PLANT=health` must each exit 1: their planted faults edit the built files these cards rename.

## Found and left

Neither the plan nor the form asks for these, and no card changes them:

- The word "daemon" inside `backend_process.ts` and in the names other modules import from it. The form renames the two files; card 601 keeps the word where it is no path.
- `distMain` is declared in `install_identity.ts` and in `build_commits.ts`. The second module is loaded by a spec in plain Node, and the first imports Electron.
- The hint to the log file is written twice in `dialogs.ts`, and the records of a recovery twice in `renderer_recovery.ts`.
- `noteServiceReport` writes a record for any window number it is given. The older plan asks for a check against the window table; it would be a stricter one.
- The modules of main keep their state in variables of the module (`trace.ts`, `quit.ts`, `window_table.ts` and others), each with its one writer named in `WORKING_AGREEMENT.md`.

## Corrected after the review

Findings 5, 6 and 7 of the review, all in card 691:

- Step 10 quotes `electronFiles` as step 6 leaves it, `["src/**/*.ts"]`.
- The check for the old folder passes over `node_modules/electron/`, which stays.
- Step 4 gives `electron/build_commits.js`, in `build_commits.spec.ts`, its new path. Card 696 quotes the line as 691 leaves it, and no longer speaks of a path that is gone.

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist, the app's form, `CHUNKS.md`; the five decks the brief names; cards 601 and 602; of the kit its seven documents at the top, `grammar/`, `foundations/`, `templates/`, `handoffs/`, `lib/sdd.py`, and `example/`, printed to one file and read there; the 54 files of the group; `package.json`, `vite.config.ts`, `eslint.config.mjs`, `electron-builder.config.js`, `knip.jsonc`, `.dependency-cruiser.cjs`, `.pre-commit-config.yaml`; `main_import_clean.ts`, `menu_commands_agree.ts`, `planted_host.ts`, `health_nav_characterization.ts`, `window_host_isolation.ts`, `packaged_app_smoke.ts`, `smallest_test_set.ts`, `check_vocabulary_parity.ts`; cards 404, 660, 677, 679 and 681.

Read whole with `cat`: the `tsconfig.json` files, `identity.json`, `.jscpd.json`, `.nycrc.json`, `stryker.config.json`, `setup.cfg`, the two ignore files of Prettier's, `gen_signals.py`, `relaunch.sh`, the four checks of `scripts/` with `source_files.py` and `entries.py`, `test_signals_generated.py`, and substrate's `format_staged.sh` and `wrap_comments.py`.

Read in part, at the lines a card quotes or a search found: `eslint-suppressions.json`, `names.json` and `file_size.json`; `README.md`, the runbook of 2026-12-18, `docs/architecture/session-and-substrate.md`; `.gitignore` and CI; `sync-kernel.sh`, `test_sync_kernel.py`, `test_quit_clocks_519.py`, `test_harness_driver_profiles.py`, `read_trace.py`, `release.sh` and `fetch-python-runtime.sh`; the harness files that only a command of 691 changes. `WORKING_AGREEMENT.md` was read in its rules ("Comments", "Tone canon", "Build and verification commands", "Observation contract environment", "Documents") and in every row that names a file of `electron/`, some of them cut at 1,800 characters.

Probes, in the scratch folder `electron-main/`:

- `tsc -p electron` of today's main, unchanged, with its output in the scratch folder: exit 0. It shows how the built `host_supervisor.js` spells the line the planted fault edits.
- A small typed file: a `Map` keyed by `unknown` may name functions declared below it, and a type guard narrows a property of a `Record<string, unknown>`.
- ESLint's `Linter` on five typed lines: the selector of card 694 passes `startApplication();` and refuses another call, an assignment, a method's call and a string.
- The path command of 691 on one typed line with each form it must take or leave.
- The search patterns, with `git grep`, which changes nothing.
- After the review, the 31 `perl` commands and nine hand edits of 691, read from the card and followed in order on the text of the 1,407 live files at `c8944615`, held in memory by a script that writes no file. Every file a command names is there, and every command changes something. Each old block of 691, and each of 696 after it, stands once. The check "No live file names the old folder" finds no line. It passes over five: `.dependency-cruiser.cjs:160`, `WORKING_AGREEMENT.md:513` and `relaunch.sh:18`, which name the package in `node_modules/`; `relaunch.sh:39`, its `electron/cli.js`; and `read_trace.py:35`, the logs of a `SUBSTRATE_HOME`. The text did not hold the earlier cards of the pass; a search of cards 401 to 681 and 731 to 799 finds no other form of an old path in what they write. The formatters of step 12 were not followed.

`check_names.py` and `check_file_size.py` exit 0 at `c8944615`.

No card was applied to any copy of the tree. The moves, the new `service_reports.ts`, the new entry, the gates as edited and the packed app have not been run: the build is their first run.

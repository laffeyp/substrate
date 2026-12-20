# Deck: window-move, cards 821–825

The group is the window's code outside `web/app/`, `web/window/` and `web/editor/`: 160 files of `web/` in substrate-ui. The cards move the whole of `web/` to `src/renderer/`, the modules of `window-app` and `window-editor` included, and give the page and the entry the names the form gives them. They are written against substrate-ui `c8944615` and quote each file as the earlier cards leave it. Cards 826–850 are unused, and no row is left unwritten.

821, 822, 823 and 825 are committed in substrate-ui, 824 in substrate. One builder takes them in the order of their numbers, after `electron-main`, `backend`, `window-app` and `window-editor`, and before `app-scripts`.

## Concerns

From the plan, pass 5, "The Electron and React layout"; `FORM-substrate-ui.md`, "The app", "What goes" and "What a move takes with it"; `CHUNKS.md`:

1. `web/` becomes `src/renderer/`, with every setting that names it. The built files stay in `web/dist`.
2. `web/reveal.html` becomes `src/renderer/index.html`.
3. `web/window/boot.ts` becomes `src/renderer/main.tsx`, which mounts `App`.
4. The root `tsconfig.json` checks `src/renderer` and the specs.
5. `tools/globalthis_allowed.txt` goes.
6. No file of the group is over 500 lines: the longest is `pane_port_client.ts`, 492.
7. Comment 32, on `App.tsx`, asks after the folder's layout: it is the plan's.

## Searches

Run from the root of substrate-ui at `c8944615`. `LIVE` is every tracked file but those of `_deprecated/`, `runs/`, `process/`, `captures/`, `handoffs/`, `harness/fixtures/`, `web/vocabulary/signals/`, `BLACKBOARD.md`, `KIT_DIARY.md`, `gitleaks-baseline.json` and `package-lock.json`.

- **S1. The paths in the window's own files.** `git grep -nP '(?<![\w@-])web/' -- web ':(exclude)web/vocabulary/signals'`. The output is at the end.
- **S2. The paths everywhere else.** The same pattern over `LIVE` without `web/`. The count for each file is at the end; the lines of the harness's TypeScript are 119, of which 84 are imports.
- **S3. The folder as a word.** `git grep -nE '"web"( /|, "|,$|\])|^ +web/$|eslint web/|depcruise(-baseline)? web|scripts web[^ ]|"!?web/\*\*'` over `LIVE`: the settings, the generators, five scripts, three gates, two tests, the runbook and `WORKING_AGREEMENT.md`.
- **S4. Imports that leave the folder.** Two: `web/window/boot.ts:17` and `web/surface/menu_commands.ts:13`, both of the menu's words. No module of `web/` reads a file by its own place.
- **S5. The page.** `git grep -nP 'reveal\.html'` over `LIVE`. Live: `vite.config.ts`, `exchange.py:205`, `.dependency-cruiser.cjs`, `boot.ts:89`, `README.md`, the runbook twice, `WORKING_AGREEMENT.md` three times, `daemon_client.ts:5`, `health_nav_characterization.ts:10,49`. The others say "`web/reveal.html` at `d4322e1`" and tell of that commit.
- **S6. The entry.** `git grep -n 'boot\.ts'` over `LIVE`: the page, `knip.jsonc`, `eslint-suppressions.json`, `names.json`, `check_shape.py`, five opening texts and three rows of `WORKING_AGREEMENT.md` name it by its path; seven texts tell what it once did.
- **S7. What serves and packs the built page.** `backend/paths.py`, `server.py` (which makes the folder if it is not there), `electron-builder.config.js` (`web/dist/**`, twice), `.gitignore`, `.prettierignore`. Main loads the page from the server's address, never by a path.
- **S8. The other repository.** `git grep -nE 'substrate-ui/web'` in substrate: `.githooks/pre-commit:59`, and three lines of a roadmap in `docs/swebench/`, which is history.

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `electron/tsconfig.json`, `rootDir` | `tsc` refuses a module of main or a host that imports `web/`, because it stands outside the root. In `src/` nothing would refuse it | 821, a rule of dependency-cruiser |
| `packaged_app_smoke.ts`, `BUILD_SOURCES` | `src` whole would take in the window's source and judge more packages stale | 821 |
| `check_vocabulary_parity.ts`, `SCAN_PATHS` | `src` whole would read `workspace/`, which the check does not read, and each other file twice | 821 |
| `test_harness_driver_profiles.py`, `_SCANNED` | with `src` whole, 150 files of the window would satisfy the 20 asked of main | 821 |
| `menu_commands_agree.ts`, `pageReads` | it searched `web`, and so the built page too | 821 |
| `signal_emitter.ts` 11 | a comment about a comment, which the command would have made false | 821 |
| `workspace_calls.ts` 4 | names `substrate/topologies/tool_loop/tools.py`, a file long gone; `read_file` is in `src/substrate_tools/file_tools.py` after card 061. `DECK-app-imports.md` left it to this group | 821 |
| `.githooks/pre-commit` of substrate | its gate passes in silence on a folder that is gone | 824 |
| `.dependency-cruiser.cjs`, two rules; `check_shape.py`; `SCAN_PATHS` | they held `boot.ts` by its folder, and would lose `main.tsx` | 823 |
| `TopBar.tsx` 7 | places the Electron rules in `boot.ts`; they are in `window.css` | 823 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 821 | the-web-folder-is-the-renderer | move | `web/`, by command, and every file that names it; nine by hand | 061, 403, 419, 601 and later of `backend`, 681, 691–696, 731–763, 781–799 |
| 822 | the-windows-page-is-index-html | move | `index.html`, `backend/exchange.py`; what names the page | 607, 609, 611, 626, 631–633, 636, 821 |
| 823 | the-window-starts-in-main-tsx | move | `main.tsx`, `index.html`; the checks that held `boot.ts` | 761, 821, 822 |
| 824 | the-hook-reads-the-window-where-it-is | retarget | substrate's `.githooks/pre-commit` | 161, 821 |
| 825 | the-empty-list-of-allowed-globals-goes | remove | `tools/globalthis_allowed.txt`; `check_shape.py`, `tsconfig.json` | 821, 823 |

821 is one card by the rule of `CHUNKS.md`: a folder that moves whole moves in one card, with every setting that names it.

Changed by more than one card, in the order of the numbers: `.dependency-cruiser.cjs` (821–823), `vite.config.ts` (821, 822), `check_shape.py` (821, 823, 825), `check_vocabulary_parity.ts`, `knip.jsonc`, `eslint-suppressions.json` and `names.json` (821, 823), `tsconfig.json` (821, 825), `README.md` and the runbook (821, 822), `WORKING_AGREEMENT.md`, `boot.ts` (821–823), `index.html` (822, 823).

## Coverage of the 160 files

| Files | Cards |
| --- | --- |
| `web/instrumentation/signal_emitter.ts` | 821, one sentence by hand |
| `web/views/workspace_calls.ts` | 821, one sentence by hand |
| `web/surface/menu_commands.ts` | 821, its import; 823, the name of the entry |
| `web/vocabulary/*.gen.ts`, five | 821 moves them; the header of `signals.gen.ts` follows its generator |
| `web/transport/daemon_requests.ts` | 821, by two commands |
| the other 151 | 821 moves them and changes the paths their opening texts name. No import changes, because each names its neighbor by a relative path inside the folder |

Not in the list of `CHUNKS.md`, and moved by 821: `web/reveal.html`, the three stylesheets, and the vocabulary's 177 files under `web/vocabulary/signals/`, which do not change by a byte.

No test goes. One is added, in 822.

## What differs

- **`/index.html`** answered 404 and answers with the page, because the file bears that name. In the dev server `/` did not answer either, and does.
- **`WINDOW_FAULTED.where`**, in the dev server alone, names `main.tsx` where it named `boot.ts`. The built script keeps its name, `reveal-<hash>.js`.
- **A build made before 822** holds no `index.html`. `npm run build` comes first.
- Nothing else: the routes, the page's title, policy and globals, the styles, the assets' addresses, what is packed, and what each check reads are as today.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| What keeps main from importing the window's code, when both stand in `src/` | the rule `main-and-hosts-not-window` of dependency-cruiser | no check becomes looser; `rootDir` refused it. The rule is of the kind of `main-no-host-internals` beside it |
| The address `/reveal.html`, when the file is `index.html` | the server answers both with the page | an address the server answers stays |
| The names of the built files | the input of the build keeps its key, `reveal` | a record, `WINDOW_FAULTED.where`, holds the name |
| Whether `src/renderer/` needs a `tsconfig.json` of its own | no | the form's tree has none; the probes below |
| The settings where `src` stood beside `web` | `web` goes, but where `src` whole would read other files than before; there the folders are named | no check becomes stricter or looser |
| Paths in texts that tell of files long gone | they stay | a text says what is so |
| `tools/globalthis_allowed.txt` | 825 | the form says it goes, and no earlier deck has it; `tools` is in the `tsconfig.json` of this group |

## Cross-package

Files outside the group that a card changes, each in the lines that name a path:

| Files | Card | Whose |
| --- | --- | --- |
| the modules of `web/app/`, `web/window/`, `web/editor/` | 821–823 | window-app, window-editor, built before |
| the opening texts of the window host, three specs of main | 821 | electron-hosts, electron-main, built before |
| `backend/paths.py`, `backend/exchange.py` | 821, 822 | backend, built before |
| about 90 files of `harness/`; `menu_commands_agree.ts` and `packaged_app_smoke.ts` by hand | 821–823 | harness |
| `scripts/` and its baselines; `check_shape.py` by hand | 821–823, 825 | app-scripts |
| `_reread.py`, `test_harness_driver_profiles.py`, `test_attachment_marks_452.py`, `test_envelope_kinds_generated_096.py`, `test_pty_routes_characterization.py`, `test_signals_generated.py`, `test_sync_kernel.py`; `test_server.py` | 821; 822 | app-tests |
| `WORKING_AGREEMENT.md`, `README.md`, the runbook, `docs/architecture/`, `AGENTS.md`, `CLAUDE.md`, `.githooks/README.md` | 821–823 | closing |
| substrate's `.githooks/pre-commit` | 824 | closing |

For the groups that follow:

- **`app-scripts`**. The generators write to `src/renderer/vocabulary/`. `check_shape.py` reads no file beside it after 825.
- **`harness`**. Its descriptions still tell the history of sprints; 821 changes their paths alone.
- **`app-tests-daemon`**. The trees that `test_build_breakdown.py`, `test_plan_waves.py`, `test_check_baseline_gates.py` and `test_check_dead_code.py` make up still hold a `web/`, as they may.
- **`closing`**. The `emit_site` notes of the locked vocabulary name files of `web/`, and no check reads them. The `AGENTS.md` above both repositories names `substrate-ui/web/vocabulary/`, which is true of the working copy it speaks of until the refactor is merged there.

## To report

1. **Opening texts that tell history.** `git grep -lE '^(//|/\*| \*).*([Ss]print|BLACKBOARD|PLAN-20|roadmap|Moved from)'` lists 173 files of `web/` at `c8944615`, 98 of them in this group. Rule 8 speaks against them. The decks of `window-app` and `window-editor` left theirs, because the plan names no such work for the window; `electron-main` mended its four. No card is written here. At two files a card it is about 50 cards for this group and more than the block holds; it needs the supervisor's word.
2. **`WORKING_AGREEMENT.md` still names homes of the past** after "was" and in "merged" in some 60 rows. 821 leaves those phrases as they are.

## For the close of the pass

The packed app, whose page 822 renames: `packaged_app_smoke`, and `two_installs`. The whole set `electron`, with the pixel gate. The flows `electron_menu` and `electron_deeplink`, and `new_window`. `health_nav_characterization`, which polls `/` and compares the page's policy. `npm run dup`, whose setting 821 changes and no card runs.

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist, the app's form, `CHUNKS.md`; the six decks the brief names; cards 691 to 696, 601 and 602; of the kit its documents at the top, `grammar/`, `foundations/`, `templates/`, `handoffs/`, `lib/sdd.py`, and `example/`, printed to one file and read there, with its `AGENTS.md` as the session loads it; `vite.config.ts`, the root `tsconfig.json`, `package.json`, `eslint.config.mjs`, `knip.jsonc`, `.dependency-cruiser.cjs`, `electron-builder.config.js`, `.pre-commit-config.yaml`, CI, `README.md`; `reveal.html`, `boot.ts`, `paths.py`, `exchange.py`, `handler.py`, `server.py`; `sync-kernel.sh`, `fetch-python-runtime.sh`, `packaged_app_smoke.ts`, `menu_commands_agree.ts`.

Read whole as printed by `cat` to a file and then read: the other `tsconfig.json` files, `.jscpd.json`, `.nycrc.json`, `stryker.config.json`, `setup.cfg`, the two ignore files, the hook and its README, `gen_signals.py`, `gen_kinds.py`, `check_vocabulary_parity.ts`, `smallest_test_set.ts`, `mutate_changed.sh`, `check_shape.py`, `check_dead_code.py`, `source_files.py`, the four checks beside it, `product_imports.json`, the two generated-file tests; substrate's hook, `check_status_literals.sh` and `format_staged.sh`. K4 asks for Read on those changed by hand; the text is the same, and the form is named here. Cards 681, 737, 760, 761 and 799 were printed whole.

Read whole with Read after the cards were written, and then against them: `signal_emitter.ts`, `test_harness_driver_profiles.py`, `test_server.py` and `test_sync_kernel.py`. Nothing in a card changed for it. K4 asks for that reading before the card is written.

Read in part, at the lines a card quotes or a search found: `test_attachment_marks_452.py`, `read_trace.py`, `names.json`, `eslint-suppressions.json`, the known violations, the runbook of 2026-12-18, `docs/architecture/session-and-substrate.md`, `wrap_comments.py`, `strip_comments.py`, the files of the harness and the window that a command alone changes; cards 403, 419, 609, 611 and 616, and the rest of the earlier cards that change a file changed by hand here, which were searched for the blocks these cards quote. `WORKING_AGREEMENT.md` was read in its rules and in every row that names a path under `web/`, some of them cut at 1,500 characters.

Probes, in the scratch folder `window-move/`, on files typed for them:

- A window of two components beside a main, with the two `tsconfig.json` files as the form has them: both type checks pass; ESLint's typed rule finds a promise nobody awaits in a file of `src/renderer/`; Vite builds into `web/dist` from a root beside it, under the input's key, with React's `jsx` calls; a spec run by `tsx` draws the component; knip finds the entry.
- Two dev servers, of a page `reveal.html` and a page `index.html`: the first answers `/reveal.html` alone, the second `/`, `/reveal.html` and `/index.html`.
- The three rules of dependency-cruiser as 821 and 823 write them: each refuses the import it names, and a spec of main may import the window's code.
- The two path commands of 821 on typed lines with each form they must take or leave.

The search patterns were run with `git grep`, which changes nothing. The first run of the two dev servers failed on a shell error and left them up; both were stopped by their own process ids.

After the review, the edits of 601, 602, 691, 692, 694 and 821–825 were followed in order on the text of the tracked files, held in memory, with the commit hook's wrapper of comments, prettier and ruff. Blocks of 601, 602 and 694 that only take lines out, or that quote what cards outside this list leave, were not followed; none is a block of 821–825. No other earlier card was in that text. On it:

- The searches of 821, 822, 823 and 825 were run as the shell hands them over, and each exits 0. The search of 821 for the folder as a word had failed on `_ROOT / "web" / "dist"`, the card's own line; it now lets that one form through, and it also finds `"web"` at the end of a line, which is how `daemon/paths.py` names the folder today.
- The count of the moved files, the bytes of the vocabulary, the folders that the duplicate check and the mutation tests name, the body of the entry and the counts of `check_shape.py` are as the cards say.
- Every relative import finds its file, but for one of `src/main/index.ts`, which 694 rewrites and this text did not hold. The path rules of `.dependency-cruiser.cjs` find no import that is not a known violation, and each known one is still found. The three planted imports are refused by the rules the cards name.
- 824's new line passes its search and `bash -n`, and the gate finds the planted literal. The gate was run on `web/`, as the folder stands today.

Not run, because each needs the files in their places: what the cards ask after `npm run build`, the two Python commands that ask the server for the page, the planted `fetch` that ESLint must refuse, and the commands under "Command exit codes".

No card was applied to any copy of the tree. The build is the first run of the new layout.

## The output of the searches

### S1

```
web/app/App.tsx:5:// change them; its `render` draws the window from the areas in web/app/. Moved from
web/app/App.tsx:6:// web/reveal_component.ts, the class dc-runtime evaluated from a string (F344) under `@ts-nocheck`
web/app/App.tsx:7:// (F327); this one is type-checked against the controllers' own types (web/controller/).
web/app/App.tsx:9:// The areas App does not draw from props read their stores (web/app/state/), which App writes after
web/app/__tests__/app_inputs.spec.ts:3:// What the window's React root draws from the pane snapshots (web/app/derive/app_inputs.ts,
web/app/derive/app_inputs.ts:4:// 2026-11-18-window-productionizing r1, W9). App (web/app/App.tsx) subscribes to the shell store
web/app/state/panes.ts:6:// web/window/PanesView.tsx draws them.
web/app/state/picker.ts:6:// built with web/window/run_initials/workspace_rows.ts and model_rows.ts.
web/app/state/picker.ts:7:// web/window/RunInitialsForm.tsx draws it.
web/app/state/shell.ts:6:// web/window/boot.ts writes here each pane controller's latest snapshot into the store. App
web/app/state/stream.ts:6:// The meta view's own state (lens, direction, level, selection) is web/views/meta_state.ts (sprint
web/controller/__tests__/client_error.spec.ts:3:// The pane's client reads the server's error shape (web/transport/pane_port_client.ts; sprint 336,
web/controller/__tests__/sdd_send_loss.spec.ts:3:// The window's send-loss path (web/instrumentation/signal_emitter.ts, sprint 354). In the app,
web/controller/binding/pane_registry.ts:3:// web/controller/binding/pane_registry.ts — the pane→controller map.
web/controller/index.ts:3:// web/controller/index.ts — barrel re-exports for the Presentation Model.
web/controller/run_controller.ts:3:// web/controller/run_controller.ts — the Presentation Model.
web/display_settings/tool_output_mode.ts:8:// Flipped by ⌘E (web/window/window_keys.ts, then App) and by /fold and /unfold (run_controller.ts);
web/display_settings/tool_view.ts:10:// cycles between the three in Settings. The transcript imports web/controller, never web/app, so
web/display_settings/tool_view.ts:11:// the setting lives here; web/surface/viewer_settings.ts owns the persisted pick and mirrors it
web/editor/Inspector.tsx:8:// author), INFO (the file's facts). Data from the record (web/views/file_history_view.ts) and the
web/editor/MarkdownView.tsx:5:// … Put it in a menu there"). The blocks are the transcript's parser's (`web/views/markdown.ts`,
web/editor/OpenAndActivityTabs.tsx:7:// (web/views/activity_view.ts); a click opens the file (EDITOR_FILE_OPENED how=activity when it
web/editor/__tests__/bytes_rows.spec.ts:3:// A file's bytes as rows (web/editor/bytes_rows.ts, sprint 463). The expected rows are what this
web/editor/__tests__/column_sizes.spec.ts:3:// The editor view's column sizes (web/editor/column_sizes.ts, sprint 414).
web/editor/__tests__/status_line_text.spec.ts:3:// The editor's status line (web/editor/status_line_text.ts, sprint 424).
web/editor/instrumentation/__tests__/pixel_anchor.spec.ts:3:// The editor view's pixel anchor (web/editor/instrumentation/pixel_anchor.ts, sprint 411)
web/instrumentation/signal_emitter.ts:4:// (web/vocabulary/signals.gen.ts, generated from current.json; sprint 363), so the compiler
web/instrumentation/signal_emitter.ts:10:// _deprecated/classic-tree/web/instrumentation/; the two share no runtime state (sprint 341, plan
web/instrumentation/signal_emitter.ts:11:// row F6, F348: this comment named a web/instrumentation/ that no longer exists).
web/instrumentation/vocabulary_loader.ts:4:// web/vocabulary/signals/versions/current.json and builds a typed dictionary keyed by tag name.
web/reveal.html:15:     (web/transport/window_link.ts), which the directive does not govern. Scripts, styles and images still load from the app's own
web/reveal.html:18:<!-- One module (sprint 329; plan PLAN-2026-11-04-shell-to-react-r5.md, E4): web/reveal.ts boots the
web/reveal.html:19:     pane registry and renders the window (web/app/App.tsx) into #root. The dc-runtime page it
web/surface/FindBar.tsx:5:// are the dc-runtime template's (`web/reveal.html` at `d4322e1`); the panes and meta views differ
web/surface/__tests__/store.spec.ts:3:// The store pattern (web/app/store.ts, sprint 201).
web/surface/__tests__/tiling.spec.ts:3:// The pane grid (web/surface/tiling.ts, sprint 318).
web/surface/control_notes.ts:5:// the kernel (web/vocabulary/controls.gen.ts); only these notes are the UI's own. Moved from
web/surface/find.ts:5:// (web/surface/FindBar.tsx) draws them; the stream lens dims the rows that do not match; App counts
web/surface/hover.css:5:/* (`web/reveal.html` at `d4322e1`), which dc-runtime drew as                                         */
web/surface/input/InputBar.tsx:6:// the prompt in every view). Styles are the dc-runtime template's (`web/partials/input-bar.html` at
web/surface/input/__tests__/slash.spec.ts:3:// The input bar's slash menu, hint and Tab completion (web/surface/input/slash_menu.ts, sprint
web/surface/menu_commands.ts:6:// web/window/boot.ts writes the menu's commands into the channel here. App subscribes to it.
web/surface/store.ts:6:// Each area's state lives in its own file under web/app/state/, made with createStore. Components
web/surface/viewer_settings.ts:9:// (web/window/Dialogs.tsx) calls `pickTheme` and `stepFont`.
web/transport/daemon_requests.ts:3:// everywhere under web/ (the window's CSP, `connect-src 'none'`, refuses both at run time).
web/transport/daemon_requests.ts:6:// (web/transport/window_link.ts) and returns a `Response` built from the host's answer; the 24 call
web/transport/pane_port_client.ts:3:// web/transport/pane_port_client.ts — the SubstrateClient over a pane's port to its window host
web/transport/pane_port_client.ts:25:// (web/transport/route_family.ts holds the table with its grounds). The deadline starts at the
web/transport/route_family.ts:3:// web/transport/route_family.ts — what a request to the daemon is called, how long it may take, and
web/transport/route_family.ts:7:// (web/transport/pane_port_client.ts for a pane's, web/transport/window_link.ts for the window's
web/transport/route_family.ts:24://                        (web/transport/substrate_client.ts: "default 30 s").
web/transport/substrate_client.ts:3:// web/transport/substrate_client.ts — the SubstrateClient port.
web/transport/substrate_client.ts:6:// `ElectronSubstrateClient` (web/transport/pane_port_client.ts); a test harness plugs in its own
web/transport/window_link.ts:3:// web/transport/window_link.ts — the page's end of its window's link to the window host (sprint
web/transport/window_link.ts:16:// (web/transport/pane_port_client.ts). The listener is installed when this module loads, which is
web/transport/window_link.ts:21:// Sprint 691: the window's event streams (`daemonEvents`, web/transport/daemon_requests.ts) run on
web/transport/window_link.ts:28:// Sprint 692: every request has a deadline, which starts at the call (web/transport/route_family.ts
web/views/InputOutputView.tsx:5:// in the dc-runtime template (`web/reveal.html` at `d4322e1`); the documents come from
web/views/InputOutputView.tsx:6:// web/views/input_output_view.ts.
web/views/LanguageView.tsx:6:// from web/views/language_view.ts; the stream, view and lane from web/views/language_view_state.ts;
web/views/LanguageView.tsx:7:// the language view from web/app/state/stream.ts; the selection from web/views/meta_state.ts.
web/views/LanguageView.tsx:8:// Styles and hooks are the language block's in the dc-runtime template (`web/reveal.html` at
web/views/MetaView.tsx:5:// and the gutter between the transcript and the machinery. Its state is web/views/meta_state.ts;
web/views/MetaView.tsx:10:// layout is a container query on its own box (web/views/structure.css).
web/views/SceneView.tsx:5:// scene block's in the dc-runtime template (`web/reveal.html` at `d4322e1`); the grid comes from
web/views/SceneView.tsx:6:// web/views/scene_view.ts.
web/views/SessionBarLine.tsx:6:// web/views/session_bar_line.ts). Styles are those of
web/views/SessionBarLine.tsx:7:// the dc-runtime template (`web/reveal.html` at `d4322e1`); the panes view and the meta view differ
web/views/StreamSideGraph.tsx:7:// graph scrolls. Sprint 724: the lanes come from `StreamIndex` (web/views/stream_index_view.ts),
web/views/StreamSideGraph.tsx:11:// in the dc-runtime template (`web/reveal.html` at `d4322e1`); the lanes come from
web/views/StreamSideGraph.tsx:12:// web/views/stream_lanes.ts, the record from web/app/state/stream.ts, the selection from
web/views/StreamSideGraph.tsx:13:// web/views/meta_state.ts.
web/views/StreamView.tsx:5:// the inspector. Styles are the stream block's in the dc-runtime template (`web/reveal.html` at
web/views/StreamView.tsx:6:// `d4322e1`). The rows come from web/views/stream_rows.ts;
web/views/StreamView.tsx:7:// the record from web/app/state/stream.ts, the view's state from web/views/meta_state.ts and find's
web/views/StreamView.tsx:8:// query from web/surface/find.ts.
web/views/StreamView.tsx:11:// (web/views/stream_index_view.ts), which reads the envelopes a frame appended and no others, and
web/views/StructureView.tsx:5:// Styles are the structure block's in the dc-runtime template (`web/reveal.html` at `d4322e1`)
web/views/StructureView.tsx:6:// and web/views/structure.css; the lists come
web/views/StructureView.tsx:7:// from web/views/structure_view.ts, the graph from web/app/state/stream.ts.
web/views/__tests__/activity_view.spec.ts:3:// The activity tab's files (web/views/activity_view.ts, sprint 440). Hand-written record
web/views/__tests__/ansi_terminal.spec.ts:3:// 256-colour and truecolor SGR in the login card's terminal (web/views/ansi_terminal.ts; sprint
web/views/__tests__/event_time.spec.ts:3:// Each event's time into its turn, from the record's own clock (web/views/event_time.ts).
web/views/__tests__/file_history_view.spec.ts:3:// The inspector's derivations (web/views/file_activity_view.ts, file_history_view.ts, line_diff.ts
web/views/__tests__/follow_view.spec.ts:3:// The session's edits the editor follows (web/views/follow_view.ts, sprint 431).
web/views/__tests__/input_output_and_scene_view.spec.ts:3:// Meta's i/o and scene lenses (web/views/input_output_view.ts, scene_view.ts; sprints 303, 
web/views/__tests__/language_keys.spec.ts:3:// Meta's language lens keys (web/views/language_keys.ts, sprint 308).
web/views/__tests__/language_view.spec.ts:3:// The language lens laid out from a hand-built language view (web/views/language_view.ts, UI
web/views/__tests__/meta_state.spec.ts:3:// The meta view's state (web/views/meta_state.ts, sprint 313).
web/views/__tests__/session_bar_line.spec.ts:7:// The bar line's settings tail (web/views/session_bar_line.ts, UI sprint 172).
web/views/__tests__/stream_index_view.spec.ts:3:// Sprint 724: the stream index (web/views/stream_index_view.ts) answers as the whole-record
web/views/__tests__/stream_lanes.spec.ts:3:// Meta's stream and its graph (web/views/stream_lanes.ts, sprint 288).
web/views/__tests__/structure_view.spec.ts:3:// Meta's structure lens (web/views/structure_view.ts, sprint 300).
web/views/activity_view.ts:8:// drivers' file edits in the shapes web/workspace/file_changes.ts reads, and Claude's Read
web/views/activity_view.ts:23:// the whole array (web/views/__tests__/record_folds.spec.ts checks it after every batch of a
web/views/event_time.ts:3:// web/views/event_time.ts — when each event happened, from the record's own clock.
web/views/file_history_view.ts:25:// (web/views/__tests__/record_folds.spec.ts).
web/views/follow_view.ts:32:// (web/views/__tests__/record_folds.spec.ts). It starts over when the controller replaces the
web/views/language_view_state.ts:5:// `langLane`; UI sprints 169, 174). The lens (web/views/LanguageView.tsx) and App's language keys
web/views/markdown.ts:5:// every regex copied character for character. Unit tests at `web/views/__tests__/markdown.spec.ts`
web/views/meta_state.ts:6:// meta view (web/views/MetaView.tsx) and its lenses read and write it; App reads it for the
web/views/record_index_view.ts:10:// (web/controller/run_controller.ts), only from where it stopped, and starts over when the
web/views/scroll_follow.ts:5:// (web/views/MetaView.tsx), whose rows do not register with useScrollAnchor. At the bottom (within
web/views/session_bar_line.ts:5:// web/views/SessionBarLine.tsx and App call it.
web/views/stream_index_view.ts:10:// (web/controller/run_controller.ts), only from where it stopped, and starts over when the
web/views/stream_index_view.ts:13://   - the rows, and each row's time (`TimeFold`, web/views/event_time.ts);
web/views/stream_index_view.ts:19:// No DOM, no state beyond the record. web/views/__tests__/stream_index_view.spec.ts checks every
web/views/structure.css:3:/* Meta's structure lens (web/views/StructureView.tsx; sprint 301, moved from reveal.html's helmet, UI   */
web/views/transcript/ModelReply.tsx:5:// Consumes `mdBlocks` + `renderBlock` from `web/views/markdown.ts`
web/views/transcript/__tests__/sent_attachments.spec.ts:3:// Which sent attachments are marked as sent by reference (web/views/transcript/sent_attachm
web/views/transcript/transcript_row_index.ts:10:// (web/controller/run_controller.ts), only from where it stopped, and starts over when the
web/vocabulary/signals.gen.ts:4:// web/vocabulary/signals/versions/current.json. Do not edit.
web/window/ContextMenu.tsx:4:// window, mounted once by App; its state and keys are web/surface/context_menu.ts. It opens at the
web/window/Dialogs.tsx:5:// (`web/reveal.html` at `d4322e1`); the styles are copied as written, so the
web/window/FirstRun.tsx:5:// in the dc-runtime template (`web/reveal.html` at `d4322e1`), and so is its text: the top bar's
web/window/Footer.tsx:5:// the dc-runtime template (`web/reveal.html` at `d4322e1`).
web/window/Footer.tsx:12:// with no session. The dc-runtime template (`web/reveal.html` at `d4322e1`) read `ended`, which
web/window/PanesView.tsx:6:// panes block of the dc-runtime template (`web/reveal.html` at `d4322e1`); App writes the view
web/window/PanesView.tsx:7:// (web/app/state/panes.ts).
web/window/RunInitialsForm.tsx:6:// hooks are copied from the picker block of the dc-runtime template (`web/reveal.html` at
web/window/RunInitialsForm.tsx:7:// `d4322e1`) and its `web/partials/choice-line.html`; App writes the view
web/window/RunInitialsForm.tsx:8:// (web/app/state/picker.ts).
web/window/TopBar.tsx:6:// the dc-runtime template (`web/reveal.html` at `d4322e1`). The data-*
web/window/__tests__/first_run.spec.ts:3:// First run's driver rows (web/window/first_run.ts, sprint 219).
web/window/__tests__/footer.spec.ts:3:// The footer's text (web/window/Footer.tsx, sprint 218).
web/window/__tests__/open_view.spec.ts:3:// The window's open view (web/window/open_view.ts, sprint 346): the transitions App's
web/window/__tests__/top_bar.spec.ts:3:// The top bar's workspace card (web/window/top_bar.ts, sprint 232).
web/window/__tests__/tree_keys.spec.ts:3:// The workspace tree's keys (web/window/tree_keys.ts, sprint 236).
web/window/__tests__/window_keys.spec.ts:3:// The window's keys (web/window/window_keys.ts, sprint 326).
web/window/boot.ts:3:// web/window/boot.ts — the window's one module (sprint 329; plan
web/window/boot.ts:7:// the window through web/app/state/shell.ts and the menu's commands through
web/window/boot.ts:8:// web/surface/menu_commands.ts, and renders the window (web/app/App.tsx) into #root. Before sprint
web/window/dialog_state.ts:7:// leaves alone while a dialog is up; web/window/Dialogs.tsx draws them and closes them.
web/window/first_run.ts:14:// PATH (`cliAgents` below); the dc-runtime template (`web/reveal.html` at `d4322e1`) read a `cli`
web/window/pages/AssayPage.tsx:3:// The assay page as the dc-runtime template (`web/reveal.html` at `d4322e1`) drew its assay block
web/window/pages/RecordsPage.tsx:5:// are the records block's in the dc-runtime template (`web/reveal.html` at `d4322e1`); its host div
web/window/pages/StudioPage.tsx:3:// Studio (sprint 334): "studio · author a topology", as the dc-runtime template (`web/reveal.html`
web/window/pages/StudioPage.tsx:8:// takes no pointer. Its state and actions are web/window/pages/studio_page.ts.
web/window/pages/__tests__/records_page.spec.ts:3:// The records page's rows (web/window/pages/records_page.ts, sprint 235).
web/window/run_initials/__tests__/model_rows.spec.ts:3:// A driver's label and the model column (web/window/run_initials/model_rows.ts, sprint 280).
web/window/run_initials/__tests__/workspace_rows.spec.ts:3:// The pane picker's workspace column and control lines (web/window/run_initials/workspace_
web/window/top_bar.ts:9:// call. The bar (web/window/TopBar.tsx) draws them.
web/window/top_bar.ts:13:// The card of the dc-runtime template (`web/reveal.html` at `d4322e1`) fell back to
```

### S2, lines in each file

```
.dependency-cruiser-known-violations.json:40
.dependency-cruiser.cjs:41
.githooks/README.md:3
.github/workflows/ci.yml:4
.gitignore:2
.jscpd.json:1
.nycrc.json:2
.pre-commit-config.yaml:4
.prettierignore:1
AGENTS.md:1
CLAUDE.md:1
README.md:3
RUNBOOK-2026-12-18-project-r13.md:10
WORKING_AGREEMENT.md:155
docs/architecture/session-and-substrate.md:1
electron-builder.config.js:2
electron/main/__tests__/invariants.spec.ts:1
electron/main/__tests__/invariants_t4.spec.ts:1
electron/main/__tests__/invariants_timing.spec.ts:1
electron/signals.gen.ts:1
electron/window_host/main.ts:5
electron/window_host/requests.ts:1
eslint-suppressions.json:196
eslint.config.mjs:8
harness/flows/attach_existing.ts:1
harness/flows/bundle_picked.ts:1
harness/flows/chat_one_turn.ts:1
harness/flows/cold_boot.ts:1
harness/flows/command_line_discovery.ts:1
harness/flows/node_substrate_client.ts:1
harness/flows/refused_open.ts:1
harness/flows/refused_turn.ts:1
harness/flows/tool_coverage_flow.ts:1
harness/gates/hosts/close_and_cancel_pane.ts:1
harness/gates/hosts/close_and_cancel_window.ts:2
harness/golden_master.ts:1
harness/library/daemon_client.ts:1
harness/library/product_imports.json:17
harness/library/request_tracker.ts:2
harness/library/streaming_sessions.ts:1
harness/library/transcript_reveal.ts:1
harness/measurements/baseline_long_record_open.ts:1
harness/measurements/baseline_quit_run.ts:1
harness/pixel/editor_anchor_reading.ts:2
harness/request_deadlines.ts:3
harness/request_deadlines_port_scenes.ts:4
harness/shakeout/activity_clock.ts:2
harness/shakeout/assay_page.ts:1
harness/shakeout/cli_login_signals.ts:1
harness/shakeout/close_and_cancel.ts:2
harness/shakeout/connection_budget.ts:1
harness/shakeout/controls_load.ts:2
harness/shakeout/controls_load_pages.ts:1
harness/shakeout/daemon_events_probe.ts:1
harness/shakeout/dialogs.ts:1
harness/shakeout/drawing_thread_free.ts:2
harness/shakeout/drawing_thread_free_rig.ts:1
harness/shakeout/editor_dots.ts:1
harness/shakeout/editor_dots_repositories.ts:1
harness/shakeout/editor_edit_any_file.ts:1
harness/shakeout/editor_folds.ts:1
harness/shakeout/editor_history.ts:2
harness/shakeout/editor_layout.ts:1
harness/shakeout/editor_markdown_links.ts:1
harness/shakeout/editor_quick_open.ts:1
harness/shakeout/editor_save.ts:1
harness/shakeout/editor_save_on_send.ts:1
harness/shakeout/editor_search.ts:1
harness/shakeout/editor_tree.ts:3
harness/shakeout/editor_tree_find.ts:1
harness/shakeout/editor_type_digits.ts:1
harness/shakeout/escape_order.ts:1
harness/shakeout/fan_out_timeline.ts:2
harness/shakeout/fanout_and_polls.ts:2
harness/shakeout/fanout_and_polls_scene.ts:1
harness/shakeout/first_run_footer.ts:1
harness/shakeout/fold_frame_profile.ts:1
harness/shakeout/four_windows_load.ts:2
harness/shakeout/four_windows_report.ts:1
harness/shakeout/health_nav_characterization.ts:2
harness/shakeout/language_bar_line.ts:1
harness/shakeout/language_lens_bars.ts:2
harness/shakeout/language_lens_turns.ts:4
harness/shakeout/language_lens_views.ts:3
harness/shakeout/language_load.ts:2
harness/shakeout/late_answer.ts:1
harness/shakeout/length_tone_rows.ts:1
harness/shakeout/long_session_open.ts:1
harness/shakeout/one_top_bar.ts:1
harness/shakeout/packaged_app_smoke.ts:1
harness/shakeout/pane_grid.ts:2
harness/shakeout/request_rows.ts:1
harness/shakeout/resume_ended_session.ts:1
harness/shakeout/session_action_signals.ts:1
harness/shakeout/session_hunks.ts:1
harness/shakeout/side_graph_scroll.ts:1
harness/shakeout/signin_load.ts:1
harness/shakeout/slash_router.ts:1
harness/shakeout/stream_panes.ts:1
harness/shakeout/stream_reconnect.ts:1
harness/shakeout/stream_resume_controller.ts:1
harness/shakeout/studio_page.ts:1
harness/shakeout/tasks_gate.ts:1
harness/shakeout/tool_delegate_many.ts:1
harness/shakeout/trace_inherit.ts:1
harness/shakeout/transcript_follow.ts:2
harness/shakeout/two_installs.ts:1
harness/shakeout/window_boot_measure.ts:1
harness/shakeout/window_trace_characterization.ts:2
harness/shakeout/workspace_card.ts:1
harness/shakeout/write_rate_report.ts:1
harness/shakeout/write_rate_setup.ts:1
harness/shakeout/ws_input_caret.ts:1
harness/vm_smoke.ts:2
knip.jsonc:17
package.json:3
scripts/add_spdx_headers.py:1
scripts/baselines/file_size.json:6
scripts/baselines/names.json:102
scripts/check_server_refs.py:1
scripts/check_shape.py:7
scripts/check_vocabulary_parity.ts:4
scripts/dead_code_baseline.json:13
scripts/gen_kinds.py:1
scripts/gen_signals.py:3
scripts/mutate_changed.sh:3
scripts/smallest_test_set.ts:1
scripts/sync-kernel.sh:1
setup.cfg:1
signals_gen.py:1
stryker.config.json:4
tests/_reread.py:1
tests/test_attachment_marks_452.py:1
tests/test_build_breakdown.py:6
tests/test_check_baseline_gates.py:3
tests/test_check_dead_code.py:9
tests/test_envelope_kinds_generated_096.py:5
tests/test_plan_waves.py:2
tests/test_pty_routes_characterization.py:1
tests/test_signals_generated.py:1
tests/test_sync_kernel.py:3
vite.config.ts:1
```

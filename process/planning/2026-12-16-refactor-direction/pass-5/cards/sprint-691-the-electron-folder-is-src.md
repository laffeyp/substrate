---
id: 691
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 691 — the folder `electron/` is `src/`

*Committed in substrate-ui.*

## scope

`electron/` becomes `src/main`, `src/preload`, `src/window_host`, `src/service_host` and `src/shared`, with `src/tsconfig.json`. Everything that names an old path follows in the same commit: imports, the entry points of the build, the paths a built app loads, the settings, the gates and their baselines, the scripts, the harness, the tests, the documents that are not history. The app builds and starts as before.

## prerequisites

- 601, 602 and every later card of the backend (change `package.json`, the settings and `WORKING_AGREEMENT.md`; 618 changes `invariants_server_pairing.spec.ts` at its old path)
- 404 (changes `build_commits.ts`)
- 651–681 (leave the two hosts' modules as they move)

The commands find whatever file stands, so 731–799 may be built before or after.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "The app" and "What a move takes with it"
- `electron/main.ts`, `electron/preload.ts`, `electron/tsconfig.json`
- `electron/main/install_identity.ts`, `electron/main/windows/create_window.ts`
- `package.json`, `tsconfig.json`, `knip.jsonc`, `eslint.config.mjs`, `.dependency-cruiser.cjs`, `electron-builder.config.js`, `.pre-commit-config.yaml`
- `scripts/gen_signals.py`, `scripts/smallest_test_set.ts`, `scripts/check_vocabulary_parity.ts`, `scripts/sync-kernel.sh`

## signal contract

### Emits

- none — behavior-preserving, but for one value: `WINDOW_FAULTED.where` of a preload script that fails is the base name of its file, `index.js` where it was `preload.js`

### Consumes

- the files under `context_files`

### Invariants

- The word "electron" stays where it is no path of this folder: the package `electron`, `node_modules/electron/`, `electron-builder`, the verb `npm run electron`, the folder `electron/` that a `SUBSTRATE_HOME` holds for logs and profile, `harness/gates/electron_main/`, the names of gates.
- The built files stay in `dist-main/`. The two hosts' entries stay `dist-main/window_host/main.js` and `dist-main/service_host/main.js`, and `search_worker.js` stays beside `search_worker_pool.js`.
- `distMain()` is still `dist-main/`: the modules of `main/` stand as deep in it as before.
- `web/` does not move.
- No rule of ESLint or dependency-cruiser loses a file it read or gains one, but for the new paths.
- `BLACKBOARD.md`, `KIT_DIARY.md`, the rows of `WORKING_AGREEMENT.md` that open with a date, `process/`, `runs/`, `captures/`, `_deprecated/`, `harness/fixtures/`, `gitleaks-baseline.json` and the locked vocabulary do not change.

## artifact contract

### Files created

- `src/`, by `git mv`

### Files modified

- every tracked file that names a path under `electron/`, by the commands
- by hand: `src/main/install_identity.ts`, `src/main/windows/create_window.ts`, `src/tsconfig.json`, `.dependency-cruiser.cjs`, `eslint.config.mjs`, `README.md`

### Edits

Run from the root of the repository, in one `bash` shell, in this order. Steps 3, 4 and 12 use the list that step 2 sets.

1. The move:

```
mkdir -p src/preload src/shared
git mv electron/main src/main
git mv electron/main.ts src/main/index.ts
git mv electron/identity.json src/main/identity.json
git mv electron/preload.ts src/preload/index.ts
git mv electron/menu_commands.ts electron/signals.gen.ts src/shared/
git mv electron/window_host src/window_host
git mv electron/service_host src/service_host
git mv electron/tsconfig.json src/tsconfig.json
test ! -d electron || find electron -type d -empty -delete
test ! -e electron
```

2. The files that are not history:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)web/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
```

3. The paths, in imports, strings, settings, baselines, comments and documents:

```
git grep -lzP '(?<![\w.@-])electron/(preload|menu_commands|signals\.gen|identity\.json|tsconfig|main|window_host|service_host)' -- "${LIVE[@]}" |
  xargs -0 perl -pi -e 'next if /^\| 20\d\d-/; s{(?<![\w.@-])electron/preload(\\*)\.ts\b}{src/preload/index$1.ts}g; s{(?<![\w.@-])electron/(menu_commands|signals\.gen)\b}{src/shared/$1}g; s{(?<![\w.@-])electron/identity\.json\b}{src/main/identity.json}g; s{(?<![\w.@-])electron/tsconfig\b}{src/tsconfig}g; s{(?<![\w.@-])electron/(main|window_host|service_host)(?=[/`])}{src/$1}g'
```

4. The texts that name `electron/main.ts`. Most tell of code that had left it for a module of its own, so each names that module. The first line is for a spec that names the module it loads by a path older still:

```
perl -pi -e 's{electron/build_commits\.js}{src/main/build_commits.ts}' src/main/__tests__/build_commits.spec.ts
perl -pi -e 's{electron/main\.ts}{src/main/trace/trace.ts}' scripts/read_trace.py harness/shakeout/trace_files.ts
perl -pi -e 's{electron/main\.ts:145-171}{src/main/trace/trace.ts}; s{ \(:339-354\)}{}' harness/shakeout/main_free.ts
perl -pi -e 's{electron/main\.ts:[^)]*}{src/main/trace/server_record_follower.ts}' harness/measurements/connection_baselines.ts
perl -pi -e 's{electron/main\.ts:791(, :826)?}{src/main/windows/renderer_recovery.ts}' harness/shakeout/close_and_cancel.ts harness/shakeout/four_windows_load.ts
perl -pi -e 's{electron/main\.ts}{src/main/windows/create_window.ts}' harness/shakeout/electron_security.ts harness/shakeout/four_windows_load.ts
perl -pi -e 's{electron/main\.ts pollHealth}{src/main/daemon_readiness.ts pollHealth}; s{electron/main\.ts and}{src/main/ and}; s{// main\.js reads by}{// main reads by}' harness/shakeout/health_nav_characterization.ts
perl -pi -e 's{electron/main\.ts}{src/main/login_path.ts}' harness/shakeout/signin_load.ts
perl -pi -e 's{electron/main\.ts,}{src/main/hosts/,}' harness/shakeout/window_host_isolation.ts
perl -pi -e 's{electron/main\.ts}{src/main/hosts/service_host.ts}' src/service_host/git.ts src/service_host/main.ts
perl -pi -e 's{electron/main\.ts}{src/main/windows/navigation_policy.ts}' web/editor/link_follow.ts
perl -pi -e 's{electron/main\.ts}{src/main/deep_links.ts}; s{ \(line 196\)}{}' scripts/relaunch.sh
perl -pi -e 's{electron/main\.ts}{src/main/install_identity.ts}' scripts/release.sh
perl -pi -e 's{electron/main\.ts}{src/main/daemon_process.ts}' scripts/fetch-python-runtime.sh
git grep -lzF 'electron/main.ts' -- "${LIVE[@]}" |
  xargs -0 perl -pi -e 's{(?<![\w.@-])electron/main\.ts}{src/main/index.ts}g unless /^\| 20\d\d-/'
```

5. The imports inside `src/`:

```
perl -pi -e 's{"\./main/application"}{"./application"}' src/main/index.ts
perl -pi -e 's{"\./menu_commands"}{"../shared/menu_commands"}' src/preload/index.ts
git ls-files -z 'src/*.ts' | xargs -0 perl -pi -e 's{"((?:\.\./)+)(signals\.gen|menu_commands)"}{"$1shared/$2"}'
```

6. The folder as a word:

```
perl -pi -e 's{"dist-main/main\.js"}{"dist-main/main/index.js"}' package.json
perl -pi -e 's{tsc -p electron\b}{tsc -p src}g unless /^\| 20\d\d-/' package.json .gitignore RUNBOOK-2026-12-18-project-r13.md WORKING_AGREEMENT.md
perl -pi -e 's{web electron harness}{web src harness}' package.json .pre-commit-config.yaml
perl -pi -e 's{web harness electron$}{web harness src}' .pre-commit-config.yaml
perl -pi -e 's{(?<![\w./@-])electron/(?=[\s,`)"*]|\.\s|$)}{src/}g unless /^\| 20\d\d-/' package.json .gitignore .pre-commit-config.yaml .github/workflows/ci.yml .dependency-cruiser.cjs eslint.config.mjs setup.cfg scripts/smallest_test_set.ts scripts/check_vocabulary_parity.ts RUNBOOK-2026-12-18-project-r13.md WORKING_AGREEMENT.md
perl -pi -e 's{"electron/\*_host/}{"src/*_host/}; s{"electron/\*\*/}{"src/**/}' knip.jsonc
perl -pi -e 's{"electron"}{"src"}' .jscpd.json scripts/smallest_test_set.ts scripts/sync-kernel.sh scripts/check_vocabulary_parity.ts harness/shakeout/packaged_app_smoke.ts
perl -pi -e 's{ROOT / "electron" / "signals\.gen\.ts"}{ROOT / "src" / "shared" / "signals.gen.ts"}' scripts/gen_signals.py
perl -pi -e 's{"electron" / "main"}{"src" / "main"}' tests/test_quit_clocks_519.py
perl -pi -e 's{ROOT / "electron": 20}{ROOT / "src": 20}' tests/orchestration/drivers/test_harness_driver_profiles.py
perl -pi -e 's{ electron/new\.ts }{ src/new.ts }' tests/test_sync_kernel.py
perl -pi -e 's{imports the guard, `preload\.ts` imports}{imports the guard, `src/preload/index.ts` imports}' WORKING_AGREEMENT.md
```

7. **`src/tsconfig.json`**. Old:

```json
  "include": ["*.ts", "main/**/*.ts", "window_host/*.ts", "service_host/*.ts"],
```

New:

```json
  "include": ["main/**/*.ts", "preload/*.ts", "window_host/*.ts", "service_host/*.ts", "shared/*.ts"],
```

8. The two paths main works out from its own place.

**`src/main/install_identity.ts`**, in `nameInstall`. Old:

```ts
    fs.readFileSync(path.join(distMain(), "..", "electron", "identity.json"), "utf8"),
```

New:

```ts
    fs.readFileSync(path.join(distMain(), "..", "src", "main", "identity.json"), "utf8"),
```

**`src/main/windows/create_window.ts`**, in `createWindow`. Old:

```ts
      preload: path.join(distMain(), "preload.js"),
```

New:

```ts
      preload: path.join(distMain(), "preload", "index.js"),
```

9. **`.dependency-cruiser.cjs`**, as steps 3, 4 and 6 leave it.

In `harness-imports-listed-product-only`. Old:

```js
      to: { path: "^(web|electron)/", pathNot: listedProductPaths },
```

New:

```js
      to: { path: "^(web|src)/", pathNot: listedProductPaths },
```

In `main-only-root-wires`. Old:

```js
      from: { path: "^src/main/", pathNot: "^src/main/application\\.ts$" },
```

New:

```js
      from: { path: "^src/main/", pathNot: "^src/main/(index|application)\\.ts$" },
```

In `main-no-host-internals`. Old:

```js
      to: { path: "^electron/(window_host|service_host)/" },
```

New:

```js
      to: { path: "^src/(window_host|service_host)/" },
```

10. **`eslint.config.mjs`**, as steps 3 and 6 leave it. The folders are named one by one, because the window's code comes to `src/renderer/` later and has rules of its own. Old:

```js
const electronFiles = ["src/**/*.ts"];
```

New:

```js
const electronFiles = ["src/{main,preload,window_host,service_host,shared}/**/*.ts"];
```

The entry stood outside the folder whose modules run nothing when they load, and stays outside that rule. Old:

```js
    ignores: ["src/main/**/__tests__/**"],
```

New:

```js
    ignores: ["src/main/**/__tests__/**", "src/main/index.ts"],
```

11. **`README.md`**, as step 4 leaves it. Old:

```
| `src/main/index.ts`, `main/menu.ts`, `menu_commands.ts`, `preload.ts` |
```

New:

```
| `src/main/index.ts`, `src/main/menu.ts`, `src/shared/menu_commands.ts`, `src/preload/index.ts` |
```

12. The format, as the commit hook gives it, and the new files known to git:

```
git add -A src
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
git diff HEAD --name-only -z --diff-filter=AMR -- '*.ts' '*.tsx' ':(exclude)*.gen.ts' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff HEAD --name-only -z --diff-filter=AMR -- '*.ts' '*.tsx' ':(exclude)*.gen.ts' | xargs -0 npx prettier --write --log-level warn
git add -A src
```

### Content assertions

- `test ! -e electron`
- `sh -c 'test "$(git ls-files src | wc -l)" -eq "$(git ls-tree -r --name-only HEAD electron | wc -l)"'`
- No live file names the old folder. The pattern passes over the package in `node_modules/`, its `electron/cli.js`, which `relaunch.sh` looks for among the processes, and the folder of a `SUBSTRATE_HOME` that holds the logs:

```
sh -c '! git grep -nP "(?<![\w@-])(?<!node_modules/)electron/(?!cli\.js|logs/)" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)handoffs" ":(exclude)harness/fixtures" ":(exclude)web/vocabulary/signals" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" ":(exclude)gitleaks-baseline.json" ":(exclude)package-lock.json" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'
```

- `sh -c '! git grep -nE "tsc -p electron|\"electron\" / \"(main|signals)|REPO_ROOT, \"electron\"" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)harness/fixtures" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`
- The packing takes the identity records from their new place:

```
node -e 'const built = require("./electron-builder.config.js"); if (!built.files.includes("src/main/identity.json") || built.files.some((entry) => entry.startsWith("electron/"))) process.exit(1); require("node:fs").accessSync("src/main/identity.json")'
```

- After `npm run build`, each file a running app loads by a path is where it is looked for:

```
sh -c 'for built in "$(node -p "require(\"./package.json\").main")" dist-main/preload/index.js dist-main/window_host/main.js dist-main/service_host/main.js dist-main/service_host/search_worker.js dist-main/shared/signals.gen.js; do test -s "$built" || { echo "$built"; exit 1; }; done'
```

- The rule that holds the harness to its list still refuses a module the list lacks. The command puts the file back, and exits 0 only when the check fails:

```
sh -c 'cp harness/pool_lanes.ts "$TMPDIR/pool_lanes.ts.kept"; printf "import \"../src/main/menu\";\n" >> harness/pool_lanes.ts; npm run --silent cycles >/dev/null 2>&1; code=$?; cp "$TMPDIR/pool_lanes.ts.kept" harness/pool_lanes.ts; test "$code" -ne 0'
```

### Command exit codes

- `npm run build` returns 0 (the type checks of the window, the harness and `src/`, mypy, ESLint, Vite)
- `npm run test:unit` returns 0 (the vocabulary check and every spec)
- `npm run --silent cycles` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "*.ts" "*.tsx" | xargs -0 npx prettier --check --log-level warn'` returns 0
- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/gen_signals.py --check` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_gate_index.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/sync-kernel.sh scripts/relaunch.sh scripts/release.sh scripts/fetch-python-runtime.sh` returns 0
- `uvx pre-commit@4.7.0 run eslint-directive-reasons --all-files` returns 0
- `uv run --project . python -m pytest tests/test_signals_generated.py tests/test_sync_kernel.py tests/test_quit_clocks_519.py tests/test_read_trace.py tests/test_shell_scripts_name_real_modules.py tests/test_harness_embedded_python.py tests/orchestration/drivers/test_harness_driver_profiles.py -k "not real_model" -q -p no:cacheprovider` returns 0
- `npx tsx harness/run_gates.ts --names main_import_clean,menu_commands_agree,window_host_requests,search_worker_pool` returns 0
- `npx tsx harness/run_gates.ts --names electron_security,main_signals` returns 0, after `npm run build`

## observation contract

`electron_security` and `main_signals` start the built app in hidden windows. Between them they show that `dist-main/main/index.js` is the entry, that the identity records are read, that the preload script loads with the window's four security settings, and that the menu's words, the dialogs and the quit leave their records. `search_worker_pool` starts the Worker by its path.

For the close of the pass, the packed app: `harness/shakeout/packaged_app_smoke.ts` reads `src/main/identity.json` from inside the package, and the gate `two_installs` reads the second record.

## rules

- The plan's layout for an Electron app: `src/main/index.ts`, `src/preload/index.ts`, with the two utility processes beside them and `shared/` for what more than one process reads.
- 12: every command, rule and generator stays; only the paths they are given change.

## done criteria

The Electron processes stand in `src/`, nothing outside history names `electron/` as a folder of this repository, and the app builds, starts and passes its specs.

## notes

A change that commands make whole is one card (direction 25).

Step 4 goes before the general command for `electron/main.ts`, which then finds the documents, `knip.jsonc` and `.dependency-cruiser.cjs`. The line numbers those texts gave were of a file of 1,727 lines that was cut in an earlier refactor; they go.

The base name of the preload script stands in one record, `WINDOW_FAULTED.where`, when the script fails to load. The form gives the file the name `index.ts`, so the value follows. The gate `fault_signals` raises the event itself with a path of its own, `/planted/path/preload.js`, and does not change.

The `emit_site` notes of the locked vocabulary name files of `electron/`. No check reads them, and the next version of the vocabulary can carry the new paths.

`packaged_app_smoke.ts` reads all of `src/` to say whether a package is stale. When `web/` comes to `src/renderer/`, that takes in the window's source too.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One folder moved, with what names it: one concept.

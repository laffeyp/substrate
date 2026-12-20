---
id: 821
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 821 — the folder `web/` is `src/renderer/`

*Committed in substrate-ui.*

## scope

`web/` becomes `src/renderer/`, with its modules, styles, page and vocabulary under the names they have. Everything that names an old path follows in the same commit: imports, the build, the generators and the files they write, the settings, the gates and their baselines, the scripts, the harness, the tests, the documents that are not history. The built page stays in `web/dist`. The app builds and starts as before.

## prerequisites

- 691–696 (put main, the preload script and the hosts in `src/`)
- 601 and every later card of the group `backend` (`backend/`, its settings)
- 403, 419, 602 (change `sync-kernel.sh`, its test, `check_shape.py`)
- 681, 731–763, 781–799 (leave the window's modules, their baselines and their rows as they move)
- 061, in substrate (puts `read_file` in `src/substrate_tools/file_tools.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "The app" and "What a move takes with it"
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `vite.config.ts`, `tsconfig.json`, `src/tsconfig.json`, `package.json`, `eslint.config.mjs`, `.dependency-cruiser.cjs`, `knip.jsonc`, `.pre-commit-config.yaml`
- `backend/paths.py`
- `scripts/check_vocabulary_parity.ts`, `scripts/sync-kernel.sh`, `scripts/smallest_test_set.ts`, `scripts/gen_signals.py`, `scripts/gen_kinds.py`
- `harness/gates/electron_main/menu_commands_agree.ts`, `harness/shakeout/packaged_app_smoke.ts`
- `tests/orchestration/drivers/test_harness_driver_profiles.py`, `tests/test_sync_kernel.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The built files stay in `web/dist/`, under the names they have: `reveal.html` and `assets/reveal-<hash>.js`. What is packed does not change.
- The server still answers `/` with the built page, and with the source page where there is no build.
- The locked vocabulary, its versions, its rationales and its proposals move and do not change by a byte.
- Each linter, gate and measure reads the files it read. No rule loses a file or gains one.
- Main and the hosts still cannot import the window's code. `tsc` refused it while that code stood outside `electron/`; a rule of dependency-cruiser refuses it now.
- The paths of files that went long ago stay as they are written: `web/reveal/…`, `web/partials/…`, `web/reveal_component.ts`, and `web/reveal.html` "at `d4322e1`".
- `BLACKBOARD.md`, `KIT_DIARY.md`, the rows of `WORKING_AGREEMENT.md` that open with a date, `process/`, `runs/`, `captures/`, `handoffs/`, `_deprecated/`, `harness/fixtures/` and `gitleaks-baseline.json` do not change. Nor do four tests whose `web/` is a made-up tree: `test_build_breakdown.py`, `test_plan_waves.py`, `test_check_baseline_gates.py`, `test_check_dead_code.py`.

## artifact contract

### Files created

- `src/renderer/`, by `git mv`

### Files modified

- every tracked file that names a path under `web/`, by the commands
- by hand: `vite.config.ts`, `backend/paths.py`, `.dependency-cruiser.cjs`, `scripts/check_vocabulary_parity.ts`, `harness/gates/electron_main/menu_commands_agree.ts`, `harness/shakeout/packaged_app_smoke.ts`, `test_harness_driver_profiles.py`, `src/renderer/instrumentation/signal_emitter.ts`, `src/renderer/views/workspace_calls.ts`

### Edits

Run from the root of the repository, in one `bash` shell, in this order. Steps 4 and 5 use the list that step 3 sets.

1. The move. `web/dist/` holds the last build and is ignored by git; it goes first, so that it does not move with the folder, and `npm run build` writes it again:

```
rm -rf web/dist
git mv web src/renderer
test ! -e web
```

2. Two opening texts, by hand.

**`src/renderer/views/workspace_calls.ts`**. Its description names a file of substrate that is gone. `read_file` stands in `src/substrate_tools/file_tools.py` since card 061. Old:

```ts
// when cut; substrate/topologies/tool_loop/tools.py `_read_file`): only a whole read is the file's
// text. The kernel's tool names come from the record itself; kinds come from envelope_kinds.gen.ts.
```

New:

```ts
// when cut; `read_file` in substrate's src/substrate_tools/file_tools.py): only a whole read is the
// file's text. The kernel's tool names come from the record itself; kinds come from
// envelope_kinds.gen.ts.
```

**`src/renderer/instrumentation/signal_emitter.ts`**. Its description tells of a comment that once stood there. Old:

```ts
// _deprecated/classic-tree/web/instrumentation/; the two share no runtime state (sprint 341, plan
// row F6, F348: this comment named a web/instrumentation/ that no longer exists).
```

New:

```ts
// _deprecated/classic-tree/web/instrumentation/; the two share no runtime state.
```

3. The files that are not history:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json' ':(exclude)tests/test_build_breakdown.py' ':(exclude)tests/test_plan_waves.py' ':(exclude)tests/test_check_baseline_gates.py' ':(exclude)tests/test_check_dead_code.py' ':(exclude)WORKING_AGREEMENT.md')
```

4. The paths, in imports, strings, settings, baselines, generated headers, comments and documents:

```
git grep -lzP '(?<![\w@-])(?<!classic-tree/)web/(?:app|controller|display_settings|editor|instrumentation|surface|transport|views|vocabulary|window|workspace)\b' -- "${LIVE[@]}" |
  xargs -0 perl -pi -e 's{(?<![\w@-])(?<!classic-tree/)web/(?=(?:app|controller|display_settings|editor|instrumentation|surface|transport|views|vocabulary|window|workspace)\b)}{src/renderer/}g'
```

5. The imports that cross between `src/renderer/` and the rest of `src/`:

```
perl -pi -e 's{"\.\./\.\./src/shared/}{"../../shared/}' src/renderer/window/boot.ts src/renderer/surface/menu_commands.ts
git ls-files -z 'src/main/__tests__/*.ts' | xargs -0 perl -pi -e 's{"\.\./\.\./\.\./src/renderer/}{"../../renderer/}'
```

6. The page, where it is named as it stands today:

```
perl -pi -e 's{\bweb/reveal\.html}{src/renderer/reveal.html}g' README.md RUNBOOK-2026-12-18-project-r13.md harness/library/daemon_client.ts harness/shakeout/health_nav_characterization.ts
```

7. The paths built from words:

```
perl -pi -e 's{"web", "vocabulary"}{"src", "renderer", "vocabulary"}g' harness/shakeout/pane_signals.ts harness/shakeout/trace_files.ts
perl -pi -e 's{join\(REPO_ROOT, "web", }{join(REPO_ROOT, "src", "renderer", }g' scripts/check_vocabulary_parity.ts
perl -pi -e 's{"web" / "(vocabulary|views)"}{"src" / "renderer" / "$1"}g' scripts/gen_kinds.py scripts/gen_signals.py scripts/read_trace.py tests/test_attachment_marks_452.py
perl -pi -e 's{"web/reveal"}{"src/renderer/reveal"}' scripts/check_shape.py
perl -pi -e 's{"web/(\.gitignore|__pycache__/|ignored\.ts )}{"src/renderer/$1}g' tests/test_sync_kernel.py
```

8. The settings that name the folder by a pattern:

```
perl -pi -e 's{\bweb/(?!dist)}{src/renderer/}g' .dependency-cruiser.cjs eslint.config.mjs knip.jsonc scripts/mutate_changed.sh
perl -pi -e 's{(?<=["!])web/(?=\*\*)}{src/renderer/}g' .nycrc.json stryker.config.json
perl -pi -e 's{"include": \["web"}{"include": ["src/renderer"}' tsconfig.json
perl -pi -e 's{for src/renderer/, harness/ and src/}{for src/, harness/ and scripts/}' eslint.config.mjs
perl -pi -e 's{"src/renderer/\*\*/\*\.\{ts,tsx\}", "src/\*\*/\*\.ts"}{"src/**/*.{ts,tsx}"}' knip.jsonc
```

9. The folder as a word of a list. `src` stands in each list already and takes the window's code in:

```
perl -ni -e 'print unless m{^\s*"?web/?"?,?\s*$}' .jscpd.json setup.cfg scripts/smallest_test_set.ts
perl -pi -e 's{"web", "src"}{"src"}' scripts/smallest_test_set.ts
perl -pi -e 's{"src", "web", }{"src", }; s{"web/dist", }{}' scripts/sync-kernel.sh
perl -pi -e 's{eslint web/ harness/ src/ scripts/}{eslint src/ harness/ scripts/}g; s{depcruise web src harness}{depcruise src harness}' package.json RUNBOOK-2026-12-18-project-r13.md
perl -pi -e 's{^(\s*# )web/ and harness/, gen_kinds}{$1src/, harness/ and scripts/, gen_kinds}; s{command_line scripts web\x27}{command_line scripts src/renderer\x27}; s{eslint \(web/, harness/ and src/\)}{eslint (src/, harness/ and scripts/)}; s{ web harness src$}{ harness src}; s{\^\(harness/fixtures/\|web/dist/\)}{^harness/fixtures/}; s{modules of web/, src/ and harness/}{modules of src/ and harness/}; s{depcruise-baseline web (?:electron|src) harness}{depcruise-baseline src harness}' .pre-commit-config.yaml
perl -pi -e 's{copied blocks in web/, src/, harness/}{copied blocks in src/, harness/}; s{file under (`?)web/}{file under $1src/renderer/}' .github/workflows/ci.yml
perl -pi -e 's{`scripts/`, `web/`}{`scripts/`, `src/renderer/`}; s{`eslint web/`}{`eslint src/ harness/ scripts/`}' .githooks/README.md
perl -pi -e 's{`web/`}{`src/renderer/`}g; s{command_line scripts web`}{command_line scripts src/renderer`}; s{eslint web/ --prune}{eslint src/renderer/ --prune}; s{covers `web/ harness/`}{covers `src/ harness/ scripts/`}' RUNBOOK-2026-12-18-project-r13.md
perl -pi -e 's{\bweb/(?=[ .)])}{src/renderer/}g' harness/shakeout/controls_load.ts harness/shakeout/controls_load_pages.ts harness/shakeout/drawing_thread_free.ts src/renderer/transport/daemon_requests.ts
```

10. **`WORKING_AGREEMENT.md`**. A row of the registry names the home a thing has and, after "was", the one it had. The command changes a path only where the file stands in `src/renderer/` now, and passes over the log, whose rows open with a date:

```
perl -pi -e 'next if /^\| 20\d\d-/; s{the host cannot import `web/` \(`src/tsconfig` `rootDir`\)}{the host cannot import the window\x27s code (dependency-cruiser `main-and-hosts-not-window`)}; s{(?<!was `)(?<!were `)(?<!components from `)(?<![\w@-])web/((?:app|controller|display_settings|editor|instrumentation|surface|transport|views|vocabulary|window|workspace)\b[\w/.-]*)}{my $path = $1; (my $found = $path) =~ s{[./]+$}{}; (-e "src/renderer/$found" || -e "src/renderer/$found.ts") ? "src/renderer/$path" : "web/$path"}ge; s{\bweb/reveal\.html}{src/renderer/reveal.html}g; s{`web/`, `src/`(,| or) `harness/`}{`src/`$1 `harness/`}g; s{`web/`}{`src/renderer/`}g; s{`web/\*\*/}{`src/renderer/**/}g; s{depcruise-baseline web (?:electron|src) harness}{depcruise-baseline src harness}' WORKING_AGREEMENT.md
```

11. **`vite.config.ts`**. The input keeps its key, `reveal`, which names the built files. Old:

```ts
  root: "web",
  build: {
    target: "es2020",
    outDir: "dist",
```

New:

```ts
  root: "src/renderer",
  build: {
    target: "es2020",
    outDir: resolve(__dirname, "web/dist"),
```

Old:

```ts
        reveal: resolve(__dirname, "web/reveal.html"),
```

New:

```ts
        reveal: resolve(__dirname, "src/renderer/reveal.html"),
```

12. **`backend/paths.py`**. Old:

```python
_WEB_SRC = Path(__file__).resolve().parent.parent / "web"
_WEB_DIST = _WEB_SRC / "dist"
```

New:

```python
_ROOT = Path(__file__).resolve().parent.parent
_WEB_SRC = _ROOT / "src" / "renderer"
_WEB_DIST = _ROOT / "web" / "dist"
```

13. **`.dependency-cruiser.cjs`**, as step 8 leaves it. In `harness-imports-listed-product-only`, the phrase `(under src/renderer/ or src/)` of the comment becomes `(under src/)`. Then, old:

```js
      to: { path: "^(web|src)/", pathNot: listedProductPaths },
```

New:

```js
      to: { path: "^src/", pathNot: listedProductPaths },
```

Directly before the rule `main-no-host-internals`, a new one:

```js
    {
      name: "main-and-hosts-not-window",
      comment:
        "Main, the preload script, the two hosts and what they share never import src/renderer/, the " +
        "page's own code. Their specs may.",
      severity: "error",
      from: {
        path: "^src/(main|preload|window_host|service_host|shared)/",
        pathNot: "/__tests__/",
      },
      to: { path: "^src/renderer/" },
    },
```

14. **`scripts/check_vocabulary_parity.ts`**, in `SCAN_PATHS`, as card 691 leaves the line. The window's folders are named above it one by one, and `src` whole would read them twice. Old:

```ts
  join(REPO_ROOT, "src"),
```

New:

```ts
  join(REPO_ROOT, "src", "main"),
  join(REPO_ROOT, "src", "preload"),
  join(REPO_ROOT, "src", "window_host"),
  join(REPO_ROOT, "src", "service_host"),
  join(REPO_ROOT, "src", "shared"),
```

15. **`harness/gates/electron_main/menu_commands_agree.ts`**, in `pageReads`. The gate read the built page with the source, and still does. Old:

```ts
  const found = spawnSync("grep", ["-rn", `"${word}"`, "web"], { cwd: ROOT, encoding: "utf8" });
```

New:

```ts
  const folders = ["src/renderer", "web/dist"];
  const found = spawnSync("grep", ["-rn", `"${word}"`, ...folders], {
    cwd: ROOT,
    encoding: "utf8",
  });
```

16. **`harness/shakeout/packaged_app_smoke.ts`**, as card 691 leaves the line. What Vite builds from is judged by `web/dist`, which the builder's `files` name; the sources listed here are those of `dist-main`. Old:

```ts
const BUILD_SOURCES = ["src", "scripts/fetch-python-runtime.sh"];
```

New:

```ts
const BUILD_SOURCES = [
  "src/main",
  "src/preload",
  "src/window_host",
  "src/service_host",
  "src/shared",
  "src/tsconfig.json",
  "scripts/fetch-python-runtime.sh",
];
```

17. **`tests/orchestration/drivers/test_harness_driver_profiles.py`**, in `_SCANNED`, as card 691 leaves it. Each folder is named, so that the many files of the window cannot stand in for main's. Old:

```python
    ROOT / "src": 20,
    ROOT / "web": 150,
```

New:

```python
    ROOT / "src" / "main": 20,
    ROOT / "src" / "preload": 1,
    ROOT / "src" / "window_host": 1,
    ROOT / "src" / "service_host": 1,
    ROOT / "src" / "shared": 1,
    ROOT / "src" / "renderer": 150,
```

18. The format, as the commit hook gives it:

```
git add -A src
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
git diff HEAD --name-only -z --diff-filter=AMR -- '*.ts' '*.tsx' ':(exclude)*.gen.ts' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff HEAD --name-only -z --diff-filter=AMR -- '*.ts' '*.tsx' ':(exclude)*.gen.ts' | xargs -0 npx prettier --write --log-level warn
git add -A src
```

### Content assertions

- `sh -c 'test -z "$(git ls-files web)"'`
- `sh -c 'test "$(git ls-files src/renderer | wc -l)" -eq "$(git ls-tree -r --name-only HEAD web | wc -l)"'`, before the commit
- The vocabulary moved and did not change, before the commit:

```
sh -c 'test "$(git ls-tree -r HEAD web/vocabulary/signals | awk "{print \$3}" | sort)" = "$(git ls-files -s src/renderer/vocabulary/signals | awk "{print \$2}" | sort)"'
```

- No live file names the old folder:

```
sh -c '! git grep -nP "(?<![\w@-])(?<!classic-tree/)web/(?:app|controller|display_settings|editor|instrumentation|surface|transport|views|vocabulary|window|workspace)\b" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)handoffs" ":(exclude)harness/fixtures" ":(exclude)src/renderer/vocabulary/signals" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" ":(exclude)gitleaks-baseline.json" ":(exclude)WORKING_AGREEMENT.md" ":(exclude)tests/test_build_breakdown.py" ":(exclude)tests/test_plan_waves.py" ":(exclude)tests/test_check_baseline_gates.py" ":(exclude)tests/test_check_dead_code.py"'
```

- No setting, script or test names the old folder as a word. `"web" / "dist"`, the built page's folder in `backend/paths.py`, is let through, and nothing else is:

```
sh -c '! git grep -nP "\"web\"( /(?! \"dist\")|, \"|,?$|\])|^ +web/$|eslint web/|depcruise(-baseline)? web|scripts web[^ ]|\"!?web/\*\*" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)handoffs" ":(exclude)harness/fixtures" ":(exclude)src/renderer/vocabulary" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" ":(exclude)gitleaks-baseline.json" ":(exclude)tests/fixtures" ":(exclude)tests/test_check_baseline_gates.py" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'
```

- The text of `workspace_calls.ts` names the file that holds `read_file`:

```
sh -c '! git grep -n "tool_loop/tools\.py" -- src && grep -q "src/substrate_tools/file_tools\.py" src/renderer/views/workspace_calls.ts && grep -q "^def read_file(" ../substrate/src/substrate_tools/file_tools.py'
```

- No row of the registry gives a home in the old folder: `sh -c '! grep -nE "^\| [^|]+ \| \`web/" WORKING_AGREEMENT.md | grep -vE "^[0-9]+:\| 20[0-9]{2}-"'`
- Every folder the duplicate check and the mutation tests name holds a file:

```
sh -c 'node -p "[...require(\"./.jscpd.json\").path, ...require(\"./stryker.config.json\").tap.testFiles].join(\"\n\")" | while read -r named; do test -n "$(git ls-files "$named")" || { echo "$named"; exit 1; }; done'
```

- After `npm run build`, the built page is where the server and the package look for it: `sh -c 'test -s web/dist/reveal.html && ls web/dist/assets/reveal-*.js >/dev/null && test ! -e src/renderer/dist'`
- The server takes the built page first, and the source where there is none:

```
uv run --project . python -c '
from backend import paths
assert paths.WEB == paths._WEB_DIST
assert (paths._WEB_DIST / "reveal.html").is_file() and (paths._WEB_SRC / "reveal.html").is_file()
'
```

- Main still cannot import the window's code, and the window still cannot call `fetch`. Each command puts the file back, and exits 0 only when the check fails:

```
sh -c 'cp src/main/menu.ts "$TMPDIR/menu.ts.kept"; printf "import \"../renderer/surface/tiling\";\n" >> src/main/menu.ts; npm run --silent cycles >"$TMPDIR/cycles.out" 2>&1; cp "$TMPDIR/menu.ts.kept" src/main/menu.ts; grep -q "main-and-hosts-not-window" "$TMPDIR/cycles.out"'
sh -c 'cp src/renderer/surface/tiling.ts "$TMPDIR/tiling.ts.kept"; printf "void fetch(\"/\");\n" >> src/renderer/surface/tiling.ts; npx eslint src/renderer/surface/tiling.ts >"$TMPDIR/eslint.out"; cp "$TMPDIR/tiling.ts.kept" src/renderer/surface/tiling.ts; grep -q "no-restricted-globals" "$TMPDIR/eslint.out"'
```

### Command exit codes

- `npm run build` returns 0 (the type checks of the window, the harness and `src/`, mypy, ESLint, Vite)
- `npm run test:unit:coverage` returns 0 (the vocabulary check, every spec, the floors of `.nycrc.json`)
- `grep -q "^SF:src/renderer/" coverage/lcov.info` returns 0
- `npm run --silent cycles` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "*.ts" "*.tsx" | xargs -0 npx prettier --check --log-level warn'` returns 0
- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/gen_signals.py --check` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_gate_index.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python scripts/check_shape.py --layer window-editor` returns 0
- `npx tsx scripts/smallest_test_set.ts` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/sync-kernel.sh scripts/mutate_changed.sh` returns 0
- `uvx pre-commit@4.7.0 run status-literals --all-files` returns 0
- `uvx pre-commit@4.7.0 run eslint-directive-reasons --all-files` returns 0
- `uv run --project . python -m pytest tests/test_signals_generated.py tests/test_envelope_kinds_generated_096.py tests/test_attachment_marks_452.py tests/test_sync_kernel.py tests/test_read_trace.py tests/test_server.py tests/test_handler_dispatch.py tests/test_check_server_refs.py tests/test_observation_tool.py tests/orchestration/drivers/test_harness_driver_profiles.py -k "not real_model" -q -p no:cacheprovider` returns 0
- `npx tsx harness/run_gates.ts --names menu_commands_agree,window_host_requests,request_deadlines` returns 0
- `npx tsx harness/run_gates.ts --names csp_holds,page_signals,pane_signals,trace_files` returns 0, after `npm run build`

## observation contract

`csp_holds`, `page_signals`, `pane_signals` and `trace_files` open the built app in hidden windows. Between them they show that the page loads from `web/dist` with its policy, its scripts and its styles, that the window and its pages draw, and that the window's records reach the trace under the vocabulary's version.

The dev server, `npm run dev`, serves the same page from its new root at `http://localhost:5173/reveal.html`.

For the close of the pass, the packed app: `harness/shakeout/packaged_app_smoke.ts`, which loads the page from `web/dist` inside the package; and the whole set `electron`, with the pixel gate.

## rules

- The plan's layout for an Electron app: `src/renderer/` beside `src/main/` and `src/preload/`.
- 12: every command, rule, generator and gate stays; only the paths they are given change. The new rule of dependency-cruiser takes the place of `rootDir`, which no longer stands between the two.

## done criteria

The window's code stands in `src/renderer/`, nothing outside history names `web/` but for `web/dist`, and the app builds, starts and passes its specs.

## notes

A change that commands make whole is one card (direction 25).

No `tsconfig.json` is needed in `src/renderer/`. `src/tsconfig.json` stands nearer to the window's files than the root one and does not take them in. A typed probe shows that ESLint's typed rules go on to the root file (TypeScript 5.9.3), that Vite 8.4.1 still writes React's `jsx` calls, and that a spec run by `tsx` draws a component.

If `check_file_size.py` names a file that the longer paths took over its limit, the file and the size the check prints go into `scripts/baselines/entries/window-move.json`, under `"file_size"`, as the other groups' entries do.

The `emit_site` notes of the locked vocabulary name files of `web/`. No check reads them, and the next version of the vocabulary can carry the new paths.

Substrate's commit hook reads the window's source by its path. It is in the other repository, so card 824 has it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One folder moved, with what names it: one concept.

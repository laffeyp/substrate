---
id: 1116
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1116 — a setting ignores only what is there

*Committed in substrate-ui.*

## scope

An ignore that nothing needs goes from the settings, and the one list that misses a folder of specs names it. Every check finds what it finds today.

## prerequisites

- 821 (the window's paths), 851, 852 (the scripts' places), 876 (the baselines are folded)
- 901, 902, 920 (the harness's files as they end), 858, 865 (write methods named `respond`), 1113 (changes `vulture_whitelist.py`)

## context_files

- `../standards/python-form.md`, rule 11
- `../sdd-kit-3/AGENTS.md`
- `knip.jsonc`, `.jscpd.json`, `.nycrc.json`, `stryker.config.json`, `eslint.config.mjs`, `harness/tsconfig.json`, `vulture_whitelist.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No check becomes stricter or looser: knip, jscpd, nyc, ESLint, vulture and the type check of the harness read the files they read and give the findings they give.
- No floor, threshold or baseline changes.

## artifact contract

### Files created

- none

### Files modified

- the seven settings under `context_files`

### Edits

Run from the root of the repository, in this order.

1. What the tools find before the change:

```
K="${TMPDIR:-/tmp}/settings-1116"; mkdir -p "$K"
npx knip --no-progress --no-config-hints --no-exit-code > "$K/knip"
npm run dup > "$K/dup.log"; node -p 'JSON.stringify(require("./.jscpd-report/jscpd-report.json").statistics)' > "$K/dup"
npx tsc -p harness --listFilesOnly | sort > "$K/harness"
```

2. **`knip.jsonc`**, `ignoreFiles`, with the comment above it. Old, its first and last lines; everything between them goes too:

```jsonc
  // Unused files (29): harness scripts that no package.json script runs. Each is run by hand with
```

```jsonc
    "harness/fixtures/code/bytes.ts"
  ],
```

New:

```jsonc
  // The probes, which a person runs with `npx tsx <file>`, and a sample the colours gate reads by its path.
  "ignoreFiles": [
    "harness/probes/choose_folder_live.ts",
    "harness/probes/edit_menu.ts",
    "harness/probes/editor_vim_mode.ts",
    "harness/fixtures/code/bytes.ts"
  ],
```

3. **`.jscpd.json`**. Old:

```json
  "ignore": [
    "**/harness/fixtures/**",
    "**/node_modules/**",
    "**/web/dist/**",
    "**/dist-main/**",
    "**/_deprecated/**"
  ],
```

New:

```json
  "ignore": ["**/harness/fixtures/**"],
```

4. **`.nycrc.json`**. Old:

```json
  "exclude": ["**/__tests__/**", "web/dist/**", "**/*.gen.ts", "**/*.d.ts"],
```

New:

```json
  "exclude": ["**/__tests__/**", "**/*.gen.ts"],
```

5. **`stryker.config.json`**, in `testFiles`, after the last entry, `"src/renderer/controller/__tests__/*.spec.ts"`, one more: `"src/renderer/workspace/__tests__/*.spec.ts"`. In `ignorePatterns`, `"/screenshots", ` and `"/worktrees", ` go.

6. **`eslint.config.mjs`**, the last `ignores`. Its last entry, `, "app/**"`, goes.

7. **`harness/tsconfig.json`**. The line goes, with the comma before it:

```json
  "exclude": ["_deprecated", "node_modules"]
```

8. **`vulture_whitelist.py`**. The line `_.deterministic` goes, with the empty line under it.

### Content assertions

- The tools find what they found:

```
bash -c '
set -eu
K="${TMPDIR:-/tmp}/settings-1116"
npx knip --no-progress --no-config-hints --no-exit-code | diff "$K/knip" -
npx tsc -p harness --listFilesOnly | sort | diff "$K/harness" -
npm run dup > "$K/dup-after.log"
node -p "JSON.stringify(require(\"./.jscpd-report/jscpd-report.json\").statistics)" | diff <(sed -E "s/\"detectionDate\":\"[^\"]*\"//" "$K/dup") <(sed -E "s/\"detectionDate\":\"[^\"]*\"//" /dev/stdin)
'
```

- knip calls no entry of `ignoreFiles` spare: `sh -c '! npx knip --no-progress --no-exit-code 2>&1 | grep "ignoreFiles"'`
- Every file `knip.jsonc` passes over is there, and `stryker.config.json` runs the specs of each folder of the window that has some:

```
node -e '
const fs = require("node:fs");
const { execSync } = require("node:child_process");
const bare = fs.readFileSync("knip.jsonc", "utf8").split("\n").filter((line) => !/^\s*\/\//.test(line)).join("\n");
for (const file of JSON.parse(bare).ignoreFiles) fs.accessSync(file);
const listed = require("./stryker.config.json").tap.testFiles.map((glob) => glob.replace("/*.spec.ts", "")).sort();
const there = execSync("git ls-files \"src/renderer/*.spec.ts\"", { encoding: "utf8" }).trim().split("\n").map((file) => file.replace(/\/[^/]+$/, ""));
const folders = [...new Set(there)].sort();
if (JSON.stringify(listed) !== JSON.stringify(folders)) throw new Error(folders.filter((folder) => !listed.includes(folder)).join());
'
```

### Command exit codes

- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `npm run test:unit:coverage` returns 0
- `npm run --silent lint` returns 0
- `npm run --silent typecheck` returns 0
- `npx tsc -p harness` returns 0

## observation contract

None; the checks are run on the same tree before and after.

## rules

- 11: a line nobody uses is deleted.

## done criteria

Each ignore of these settings names something that would be reported without it.

## notes

**What was tried on 2026-12-20, at `c8944615`, with settings in a scratch folder:**

- knip without `ignoreFiles` reports five unused files: the three probes, `bytes.ts`, and `harness/library/gate_runner.ts`, which the baseline holds today. Of the 29 names in the list it calls the other 25 spare, because the entry globs `harness/*.ts`, `harness/shakeout/*.ts` and `harness/measurements/*.ts` reach them. One of the 29, `harness/shakeout/editor_large_text.ts`, is in no folder any more. `scripts/generate/render_design_frames.ts` stands outside what knip reads.
- jscpd without four of its five ignores gives the same 895 files, 614 copies and 4.67 per cent. It reads the folders it is told to, and none of them holds those four.
- vulture without each whitelisted name in turn: `deterministic` and `respond` were needed by nothing. `respond` stays, because cards 858 and 865 give the scripts a model with that method.

`.nycrc.json` takes in `src/renderer/` alone, so the built files in `web/dist/` are never in question, and the window has no `.d.ts`.

**Read and left as they are:** the other ignores of `eslint.config.mjs` and `.prettierignore`, which hold for a run over the whole repository, such as `npx eslint .`; `.dependency-cruiser.cjs`, `.coveragerc`, `tsconfig.json`, `src/tsconfig.json`, `mypy.ini`, `pytest.ini`, `ruff.toml`, `vite.config.ts`, `electron-builder.config.js` and `.importlinter`, whose names are all there; and `.gitignore`, where a pattern that no tool writes to any more keeps old files on a person's disk out of the way. `eslint-suppressions.json` needs no card: ESLint fails on an entry that no finding uses, and `npm run lint` runs it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One kind of change, lines of settings that nothing needs: one concept (C3).

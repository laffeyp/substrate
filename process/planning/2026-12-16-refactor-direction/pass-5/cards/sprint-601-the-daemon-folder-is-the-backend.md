---
id: 601
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 601 — the folder `daemon/` is `backend/`

*Committed in substrate-ui.*

## scope

`daemon/` becomes `backend/`, with its modules and folders under the names they have. Everything that names the folder follows in the same commit: imports, Python held in strings, paths in comments, the settings, the gates and their baselines, the documents that are not history.

## prerequisites

- 1143–1145, 402–583 (every earlier card that changes a file of `daemon/`, a setting or a test named here)
- The cards 651–681 may be built before or after: the commands find whatever file stands.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "The Python", "Layers" and "What a move takes with it"
- `daemon/__init__.py`, `daemon/paths.py`, `daemon/trace.py`
- `.importlinter`, `.pre-commit-config.yaml`, `package.json`, `electron-builder.config.js`, `.jscpd.json`, `setup.cfg`
- `scripts/check_complexity.py`, `check_dead_code.py`, `check_server_refs.py`, `check_vocabulary_parity.ts`, `smallest_test_set.ts`, `sync-kernel.sh`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The word "daemon" stays where it is no path: `daemon.sock`, `daemon.app`, the verb `daemon`, `[daemon]` in the user's `config.toml`, `slash_source="daemon"`, `SUBSTRATE_DAEMON_*`, `DaemonError`, `command_line/daemon.py`, `electron/main/daemon_process.ts`, the ids of the contracts.
- `server.py` keeps its name and its place.
- The two files a path is worked out from, `paths.py` and `trace.py`, stand as deep as before, so neither changes.
- No contract of `.importlinter` loses a source, a layer or a forbidden module but for its name.
- `BLACKBOARD.md`, `KIT_DIARY.md`, the log in `WORKING_AGREEMENT.md` whose rows open with a date, `process/`, `runs/`, `captures/`, `_deprecated/`, `harness/fixtures/` and the locked vocabulary do not change.

## artifact contract

### Files created

- `backend/`, by `git mv`

### Files modified

- every `.py` and `.ts` file that imports `daemon`, every tracked file that names a path under `daemon/`, and the settings, by the commands
- `.importlinter`, by a command

### Edits

Run from the root of the repository, in one `bash` shell, in this order. Steps 3 and 4 use the list that step 2 sets.

1. The move. What git does not track under `daemon/` is bytecode, and goes, so that no folder `daemon` is left for Python to import:

```
git mv daemon backend
find daemon -name __pycache__ -type d -prune -exec rm -r {} +
find daemon -type d -empty -delete
test ! -e daemon
```

2. The files that are not history:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)harness/fixtures' ':(exclude)web/vocabulary' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md')
```

3. The imports, and the Python that `harness/file_service_parity.ts` holds in strings:

```
git grep -lzP '^\s*"?(from|import) daemon\b' -- "${LIVE[@]}" |
  xargs -0 perl -pi -e 's/^(\s*"?from )daemon(?=\.[a-z_.]+ import | import )/$1backend/; s/^(\s*import )daemon(?=\.[a-z_]+ as )/$1backend/'
```

4. The paths, in comments, settings, baselines and documents. The log of `WORKING_AGREEMENT.md` is passed over:

```
git grep -lzP '(?<![\w.-])daemon/' -- "${LIVE[@]}" |
  xargs -0 perl -pi -e 'next if /^\| 20\d\d-/; s{(?:(?<![\w./-])|(?<=substrate-ui/))daemon/(?=(?:app_state|application_services|drivers|exceptions|exchange|handler|listeners|paths|process|runs|sessions|text_forms|trace|waits|workspace)\b|["`*,. )]|$)}{backend/}g'
```

5. The folder as a word of a list:

```
perl -pi -e 's/"daemon"/"backend"/g' .jscpd.json scripts/check_complexity.py scripts/check_dead_code.py scripts/check_vocabulary_parity.ts scripts/sync-kernel.sh tests/test_check_complexity.py tests/test_check_dead_code.py tests/test_check_server_refs.py tests/test_observation_tool.py tests/test_session_patch_fields_parity_162.py tests/orchestration/test_modules_import_alone.py tests/orchestration/drivers/test_harness_driver_profiles.py
perl -pi -e 's/\bdaemon topologies\b/backend topologies/g' package.json .pre-commit-config.yaml RUNBOOK-2026-12-18-project-r13.md
perl -pi -e 's#\bserver\.py daemon web/#server.py backend web/#' WORKING_AGREEMENT.md
perl -pi -e 's# daemon/new\.py # backend/new.py #' tests/test_sync_kernel.py
perl -pi -e 's/^(\s+)daemon(?=$|\.)/$1backend/; s/^name = daemon: /name = backend: /' .importlinter
```

6. **`backend/__init__.py`**. The comment has been carried out: the folder is named for what it is, and the form says where it stands beside the Electron app. These lines go, with the blank lines above them:

```python
# NOTE: Same thing here, it's not clear why there's a daemon in here, from the naming, or what the
# daemon does. I think the organization of files isn't clear what makes it clear what Substrate UI
# really is, rather. Again, it is an electron project. At the end of the day, it's an electron app.
# Is this the standard way to organize this?...
```

7. The format, over the Python that changed, and the new files known to git, for the gates that list tracked files:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
git add -A backend
```

### Content assertions

- `test ! -e daemon`
- `sh -c 'test "$(git ls-files backend | wc -l)" -eq "$(git ls-tree -r --name-only HEAD daemon | wc -l)"'`
- No import of the old name is left:

```
sh -c '! git grep -nP "^\s*\"?(from|import) daemon\b" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)harness/fixtures"'
```

- No live file names the old folder. `tests/test_build_breakdown.py` is passed over: its `daemon/http/` is a made-up path of a test card:

```
sh -c '! git grep -nP "(?<![\w./-])daemon/|substrate-ui/daemon/" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)harness/fixtures" ":(exclude)web/vocabulary" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" ":(exclude)tests/test_build_breakdown.py" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'
```

- `sh -c '! grep -nE "^[[:space:]]+daemon(\.|$)" .importlinter'`
- `node -e 'const built = require("./electron-builder.config.js"); for (const list of [built.asarUnpack, built.files]) if (!list.includes("backend/**") || list.includes("daemon/**")) process.exit(1)'`
- The contract of the layers still refuses a layer that imports the one above it. The command puts the file back, and exits 0 only when `lint-imports` exits 1:

```
sh -c 'cp backend/waits.py "$TMPDIR/waits.py.kept"; printf "from backend import handler\n" >> backend/waits.py; uv run --project . lint-imports >/dev/null; code=$?; cp "$TMPDIR/waits.py.kept" backend/waits.py; test "$code" -eq 1'
```

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . mypy server.py backend topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `npm run --silent signals` returns 0
- `npm run --silent typecheck` returns 0
- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "*.ts" "*.tsx" | xargs -0 npx prettier --check --log-level warn'` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/sync-kernel.sh` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest tests/test_harness_embedded_python.py tests/test_server_sigterm_109.py tests/test_second_daemon_refused.py tests/test_server.py -k "not real_model" -q -p no:cacheprovider'` returns 0

## observation contract

`test_observation_tool.py` starts `server.py` from a copy of the checkout that holds `backend/` and no `daemon/`, and plays a session against it; `test_server_sigterm_109.py` starts and stops the server as a process. `test_harness_embedded_python.py` reads the Python that the gates hold in strings. The packaged app is built at the close of the pass.

## rules

- 1 and 17: the package is named for what it is, the app's backend (comment 21).
- 9: the contracts read the package where it is.

## done criteria

The app's server is in `backend/`, nothing outside history names `daemon/`, and the server starts.

## notes

A change that commands make whole is one card (direction 25).

The user's `config.toml`, Electron, the scripts and the harness start the server by the path of `server.py`, and none names the folder, so an installed app is not touched.

The `emit_site` notes of the locked vocabulary name files of `daemon/`. No check reads them. The next version of the vocabulary can carry the new paths.

The `"daemon"` strings left in the app are the verb, the section of the configuration, a source of a turn and folders that tests make for themselves.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One folder moved, with what names it: one concept.

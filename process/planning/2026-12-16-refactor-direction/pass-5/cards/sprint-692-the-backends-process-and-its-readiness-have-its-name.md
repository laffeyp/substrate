---
id: 692
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 692 — the backend's process and its readiness have its name

*Committed in substrate-ui.*

## scope

`src/main/daemon_process.ts` becomes `src/main/backend_process.ts`, and `src/main/daemon_readiness.ts` becomes `src/main/backend_readiness.ts`. Everything that names either file, as source or as built, follows in the same commit.

## prerequisites

- 691 (puts the two files in `src/main/`)

## context_files

- `../standards/python-form.md`, rule 17
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "The app"
- `src/main/daemon_process.ts`, `src/main/daemon_readiness.ts`
- `harness/shakeout/health_nav_characterization.ts`
- `.dependency-cruiser.cjs`, the rule `main-trace-is-a-leaf`
- `tests/test_quit_clocks_519.py`, lines 29–37

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The names inside the two modules stay: `spawnDaemon`, `daemonPort`, `stopDaemonGroup`, `waitForPortReadback` and the rest.
- The 45 s of grace before the kill, the 5 s for the port and the 15 s for the health answer stay.
- The rows of `WORKING_AGREEMENT.md` that open with a date and the other records do not change.

## artifact contract

### Files created

- `src/main/backend_process.ts`, `src/main/backend_readiness.ts`, by `git mv`

### Files modified

- by command: the eight modules of `src/main/` that import either file, `.dependency-cruiser.cjs`, `harness/shakeout/health_nav_characterization.ts`, `scripts/fetch-python-runtime.sh`, `tests/test_quit_clocks_519.py`, `RUNBOOK-2026-12-18-project-r13.md`, `WORKING_AGREEMENT.md`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The move:

```
git mv src/main/daemon_process.ts src/main/backend_process.ts
git mv src/main/daemon_readiness.ts src/main/backend_readiness.ts
```

2. The names of the files. The pattern asks for the ending, the closing quote of an import, or the bar of a pattern after the name, so the Python name `daemon_process` in `tests/test_daemon_open_file_limit.py` stays:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)web/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json')
git grep -lzP '\bdaemon_(process|readiness)(?=\.(?:ts|js)\b|"|\|)' -- "${LIVE[@]}" |
  xargs -0 perl -pi -e 's{\bdaemon_(process|readiness)(?=\.(?:ts|js)\b|"|\|)}{backend_$1}g unless /^\| 20\d\d-/'
```

3. The two rows of the registry:

```
perl -pi -e 's{^\| Electron main: the daemon process \|}{| Electron main: the backend\x27s process |}; s{^\| Electron main: the daemon\x27s readiness \|}{| Electron main: the backend\x27s readiness |}' WORKING_AGREEMENT.md
```

4. The format:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.ts' | xargs -0 npx prettier --write --log-level warn
```

### Content assertions

- `sh -c 'test -s src/main/backend_process.ts && test -s src/main/backend_readiness.ts && test ! -e src/main/daemon_process.ts && test ! -e src/main/daemon_readiness.ts'`
- No live file names either old file:

```
sh -c '! git grep -nP "\bdaemon_(process|readiness)(?=\.(?:ts|js)\b|\"|\|)" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)handoffs" ":(exclude)harness/fixtures" ":(exclude)web/vocabulary/signals" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" ":(exclude)gitleaks-baseline.json" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'
```

- `sh -c 'test "$(grep -c "^| Electron main: the backend.s " WORKING_AGREEMENT.md)" -eq 2'`
- After `npm run build`, each planted fault of the gate finds the one line it edits:

```
sh -c 'test "$(grep -cF "function isOutsideApp(url) {" dist-main/main/backend_process.js)" -eq 1 && test "$(grep -cF "if (res.statusCode === 200)" dist-main/main/backend_readiness.js)" -eq 1'
```

### Command exit codes

- `npm run build` returns 0
- `npm run --silent cycles` returns 0
- `npx prettier --check src/main harness/shakeout/health_nav_characterization.ts` returns 0
- `uv run --project . ruff check tests/test_quit_clocks_519.py` returns 0
- `uv run --project . ruff format --check tests/test_quit_clocks_519.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/fetch-python-runtime.sh` returns 0
- `uv run --project . python -m pytest tests/test_quit_clocks_519.py tests/test_daemon_open_file_limit.py -q -p no:cacheprovider` returns 0
- `npx tsx harness/run_gates.ts --names main_import_clean,electron_security` returns 0, after `npm run build`

## observation contract

`electron_security` starts the built app, which spawns the backend, reads its port and waits for its health answer through the two modules. `health_nav_characterization`, whose planted faults edit the two built files, opens windows and runs at the close of the pass.

## rules

- 17: one thing has one word in the names of files. The folder of the server is `backend/`, and the two modules that start it and wait for it say so.

## done criteria

The two modules are named for the backend, and nothing live names the old files.

## notes

The form renames the files and says nothing of the names inside them, so those stay, as card 601 keeps the word "daemon" where it is no path.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept; the rest is what names them.

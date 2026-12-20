---
id: 694
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 694 — the entry starts the app

*Committed in substrate-ui.*

## scope

`src/main/application.ts` is folded into `src/main/index.ts`: the entry of the main process holds the order of the start, in named steps, and starts the app itself (comment 23). The two gates and the two rules that name `application.ts` follow.

## prerequisites

- 693 (leaves `application.ts` with the order of the start alone)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "The app"
- `src/main/index.ts`, `src/main/application.ts`
- `src/main/hosts/host_supervisor.ts`
- `harness/gates/electron_main/main_import_clean.ts`
- `harness/shakeout/window_host_isolation.ts`, lines 43–47 and 152–174
- `harness/library/planted_host.ts`
- `eslint.config.mjs`, `.dependency-cruiser.cjs`

## signal contract

### Emits

- none new. At the start, as before: `APP_BOOTED`, `TRACE_OPENED`, `SERVICE_HOST_STARTED`, `SERVER_SPAWNED`, `SERVER_BOUND`, `WINDOW_OPENED`; `MENU_COMMAND_SENT` for each command of the menu; `APP_QUIT_REQUESTED` with `startup_failed` when the backend does not come up

### Consumes

- the files under `context_files`

### Invariants

- The order of the start is the one it has: the test dialogs, the trace, the faults, the channels, the install's name, the state folder, the probe of the PATH, the links and the single-instance lock, the quit; then, once Electron is ready and the lock is held, the log file, the trace's files, the PATH, the service host, the backend, the first window, the menu, `activate`.
- A second instance of an install still stops at the lock and opens nothing.
- A start that fails still logs, shows its box, stops the backend and quits, in that order, and opens no window.
- Every other module of `src/main/` still runs nothing when it loads, and nothing imports the entry.

## artifact contract

### Files created

- none

### Files modified

- `src/main/index.ts`; `src/main/application.ts` goes
- `harness/gates/electron_main/main_import_clean.ts`, `harness/shakeout/window_host_isolation.ts`
- `eslint.config.mjs`, `.dependency-cruiser.cjs`, `scripts/baselines/names.json`, `WORKING_AGREEMENT.md`

### Edits

1. `git rm src/main/application.ts`

2. **`src/main/index.ts`**, the whole file. The comment it held asks why the entry does nothing; it has been carried out and goes:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The entry of the app's main process. It names the install, starts the trace, the service host and
// the backend, and opens the first window once the backend answers.

import { app, BrowserWindow } from "electron";
import {
  AppQuitRequestedCause,
  ServiceHostStartedReason,
  Signal,
  WindowOpenedCause,
} from "../shared/signals.gen";
import {
  daemonPort,
  daemonPortDeadline,
  markDaemonUp,
  spawnDaemon,
  stopDaemonGroup,
} from "./backend_process";
import { HEALTH_TIMEOUT_MS, pollHealth, waitForPortReadback } from "./backend_readiness";
import { registerNativeChannels } from "./channels/native_channels";
import { registerDeepLinks } from "./deep_links";
import { configureTestDialogs, showStartupFailed } from "./dialogs";
import { serviceHostWiring, type HostSurroundings } from "./hosts/host_supervisor";
import { forkServiceHost } from "./hosts/service_host";
import { noteServiceReport } from "./hosts/service_reports";
import { keepStateUnderHome, nameInstall } from "./install_identity";
import { log, setupLogFile } from "./log_file";
import { probeShellPath, restoreShellPath, type ShellPathProbe } from "./login_path";
import { installMenu } from "./menu";
import {
  onBackendDied,
  quitNoted,
  quitWithCause,
  registerQuit,
  waitingForDaemonExit,
} from "./quit";
import { watchFaults } from "./trace/faults";
import { openTrace, startTrace, traceEmit } from "./trace/trace";
import { createWindow, GATE_ISOLATED } from "./windows/create_window";
import { currentWindow, windowOf } from "./windows/window_table";

function startApplication() {
  if (GATE_ISOLATED) configureTestDialogs();
  startTrace();
  watchFaults();
  registerNativeChannels();
  const { identity, storeEnvironment } = nameInstall();
  keepStateUnderHome();
  const shellPathProbe = probeShellPath();
  const surroundings: HostSurroundings = {
    storeEnvironment,
    windowOf,
    quitting: quitNoted,
    onServiceReport: noteServiceReport,
  };
  const singleInstanceLock = registerDeepLinks(identity.scheme, GATE_ISOLATED);
  void app.whenReady().then(async () => {
    if (singleInstanceLock) await bringUp(surroundings, shellPathProbe);
  });
  registerQuit();
}

async function bringUp(surroundings: HostSurroundings, shellPathProbe: ShellPathProbe) {
  const logPath = setupLogFile();
  openTrace(GATE_ISOLATED);
  log(await restoreShellPath(shellPathProbe));
  forkServiceHost(ServiceHostStartedReason.BOOT, serviceHostWiring(surroundings));
  spawnDaemon(surroundings.storeEnvironment, waitingForDaemonExit, (code, signal) => {
    void onBackendDied(code, signal, logPath);
  });
  try {
    await waitForBackend();
  } catch (failure) {
    giveUpStart(failure as Error, logPath);
    return;
  }
  openFirstWindow(surroundings);
}

async function waitForBackend() {
  const port = await waitForPortReadback(daemonPort, daemonPortDeadline);
  log("server bound port=" + port);
  await pollHealth(port, Date.now() + HEALTH_TIMEOUT_MS);
  log("server up on http://127.0.0.1:" + port);
  markDaemonUp();
}

function giveUpStart(failure: Error, logPath: string | null) {
  log("startup failed: " + failure.message);
  showStartupFailed(failure, logPath);
  stopDaemonGroup();
  quitWithCause(AppQuitRequestedCause.STARTUP_FAILED);
}

function openFirstWindow(surroundings: HostSurroundings) {
  const openWindow = (cause: WindowOpenedCause) => createWindow(cause, surroundings);
  openWindow(WindowOpenedCause.BOOT);
  installMenu(
    currentWindow,
    () => openWindow(WindowOpenedCause.MENU),
    (command, win) => traceEmit(Signal.MENU_COMMAND_SENT, { command }, win.id),
  );
  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) openWindow(WindowOpenedCause.ACTIVATE);
  });
}

startApplication();
```

3. **`eslint.config.mjs`**, two edits. The entry comes under the rule of its folder, which allows one statement, the call that starts the app. Old:

```js
    selector: "Program > ExpressionStatement",
```

New:

```js
    selector: "Program > ExpressionStatement[expression.callee.name!='startApplication']",
```

Old, as card 691 leaves it:

```js
    ignores: ["src/main/**/__tests__/**", "src/main/index.ts"],
```

New:

```js
    ignores: ["src/main/**/__tests__/**"],
```

4. **`.dependency-cruiser.cjs`**, two edits. In `main-trace-is-a-leaf`. Old:

```js
        path: "^src/main/(hosts|ports|windows|channels|quit|deep_links|dialogs|backend_process|application)",
```

New:

```js
        path: "^src/main/(hosts|ports|windows|channels|quit|deep_links|dialogs|backend_process|index)",
```

The rule `main-only-root-wires`, as cards 691 and 692 leave it. Old:

```js
      comment: "Only src/main/index.ts and src/main/application.ts import src/main/application.ts.",
      severity: "error",
      from: { path: "^src/main/", pathNot: "^src/main/(index|application)\\.ts$" },
      to: { path: "^src/main/application\\.ts$" },
```

New:

```js
      comment: "src/main/index.ts starts the app when it loads, so no module of src/main/ imports it.",
      severity: "error",
      from: { path: "^src/main/" },
      to: { path: "^src/main/index\\.ts$" },
```

5. **`scripts/baselines/names.json`**. The one abbreviated name was `STORE_ENV`, so the line goes:

```
perl -ni -e 'print unless m{"substrate-ui/src/main/application\.ts"}' scripts/baselines/names.json
```

6. **`harness/gates/electron_main/main_import_clean.ts`**. The gate loads main's modules under a stand-in for Electron and checks that loading does nothing. The entry starts the app when it loads, so the gate loads what the entry requires, and reads that the entry starts the app once.

The imports. Old:

```ts
import { existsSync } from "node:fs";
import { join, resolve } from "node:path";
```

New:

```ts
import { existsSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
```

The file. Old:

```ts
const APPLICATION = join(ROOT, "dist-main", "main", "application.js");
```

New:

```ts
const ENTRY = join(ROOT, "dist-main", "main", "index.js");
const OWN_MODULE = /require\("(\.{1,2}\/[^"]+)"\)/g;
const START = /^startApplication\(\);$/gm;
```

In `load`, three edits. Old:

```ts
function load(): { failure: string | null; exported: unknown; log: LoadLog } {
```

New:

```ts
function load(modules: string[]): { failure: string | null; log: LoadLog } {
```

Old:

```ts
  let exported: unknown = null;
  let failure: string | null = null;
  try {
    exported = loader(APPLICATION);
  } catch (error) {
```

New:

```ts
  let failure: string | null = null;
  try {
    for (const path of modules) loader(path);
  } catch (error) {
```

Old:

```ts
  return { failure, exported, log };
```

New:

```ts
  return { failure, log };
```

In `report`. Old:

```ts
function report(failure: string | null, exported: unknown, log: LoadLog): void {
  const strayReads = log.reads.filter((target) => !log.loaded.has(target));
  check("application.js loads under a stub electron", failure === null, failure ?? "");
  const startable = (exported as { startApplication?: unknown } | null)?.startApplication;
  check("it exports startApplication", typeof startable === "function");
```

New:

```ts
function report(failure: string | null, log: LoadLog): void {
  const strayReads = log.reads.filter((target) => !log.loaded.has(target));
  check("the entry's modules load under a stub electron", failure === null, failure ?? "");
```

In `main`. Old:

```ts
  if (!existsSync(APPLICATION)) {
    console.error(`main_import_clean: ${APPLICATION} is missing; run npm run build first`);
    return 2;
  }
  const { failure, exported, log } = load();
  report(failure, exported, log);
```

New:

```ts
  if (!existsSync(ENTRY)) {
    console.error(`main_import_clean: ${ENTRY} is missing; run npm run build first`);
    return 2;
  }
  const source = readFileSync(ENTRY, "utf8");
  const modules = [...source.matchAll(OWN_MODULE)].map((own) => join(dirname(ENTRY), own[1]));
  check("the entry starts the app once", [...source.matchAll(START)].length === 1);
  check("the entry requires its modules", modules.length > 0);
  const { failure, log } = load(modules);
  report(failure, log);
```

7. **`harness/shakeout/window_host_isolation.ts`**. The planted fault edits the built line that restarts a window's host. That line left `application.js` for `host_supervisor.js` in an earlier refactor and took a fourth argument, so the plant has found nothing since. Three edits. Old:

```ts
const RESTART_SITE = /restartWindowHost\(win, panes, hadWindowLink\);/g;
const KILL_ALL = `restartWindowHost(win, panes, hadWindowLink);
```

New:

```ts
const RESTART_SITE = /restartWindowHost\(win, panes, hadWindowLink, around\);/g;
const KILL_ALL = `restartWindowHost(win, panes, hadWindowLink, around);
```

Old:

```ts
    file: "main/application.js",
```

New:

```ts
    file: "main/hosts/host_supervisor.js",
```

Old:

```ts
          "plant: the window-host restart is not in dist-main/main/application.js exactly once; the plant needs its edit point updated",
```

New:

```ts
          "plant: the window-host restart is not in dist-main/main/hosts/host_supervisor.js exactly once; the plant needs its edit point updated",
```

8. **`WORKING_AGREEMENT.md`**. The two rows of the entry and the composition root become one. Old, as cards 691 and 693 leave them:

```
| Electron main: the entry | `src/main/index.ts` | The one statement that runs at import: it calls `startApplication()`. Owns no state. |
| Electron main: the composition root | `src/main/application.ts` | The order of boot and everything main registers or runs at start. |
```

New:

```
| Electron main: the entry | `src/main/index.ts` | The order of the start and everything main registers or runs then, in the steps `startApplication` names. The call of `startApplication()` at its end is the one statement of `src/main/` that runs at import. Owns no state. |
```

The rows of the two hosts name it as what forks them:

```
perl -pi -e 's{src/main/application\.ts}{src/main/index.ts}g unless /^\| 20\d\d-/' WORKING_AGREEMENT.md
```

9. `npx prettier --write --log-level warn src/main/index.ts harness/gates/electron_main/main_import_clean.ts harness/shakeout/window_host_isolation.ts`

### Content assertions

- `test ! -e src/main/application.ts`
- `sh -c 'test "$(tail -n 1 src/main/index.ts)" = "startApplication();"'`
- `sh -c '! grep -nE "NOTE|^let |STORE_ENV" src/main/index.ts'`
- `sh -c '! git grep -nP "main/application\b|application\.(js|ts)" -- src harness scripts web tests WORKING_AGREEMENT.md README.md RUNBOOK-2026-12-18-project-r13.md .dependency-cruiser.cjs eslint.config.mjs eslint-suppressions.json ":(exclude)harness/fixtures" ":(exclude)web/vocabulary" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`
- A module of `src/main/` that runs a statement when it loads still fails ESLint. The command puts the file back, and exits 0 only when ESLint exits 1:

```
sh -c 'cp src/main/menu.ts "$TMPDIR/menu.ts.kept"; printf "installMenu(() => null, () => undefined, () => undefined);\n" >> src/main/menu.ts; npx eslint src/main/menu.ts >/dev/null; code=$?; cp "$TMPDIR/menu.ts.kept" src/main/menu.ts; test "$code" -eq 1'
```

- A module that imports the entry still fails dependency-cruiser. The command puts the file back:

```
sh -c 'cp src/main/menu.ts "$TMPDIR/menu.ts.kept"; printf "import \"./index\";\n" >> src/main/menu.ts; npm run --silent cycles >/dev/null 2>&1; code=$?; cp "$TMPDIR/menu.ts.kept" src/main/menu.ts; test "$code" -ne 0'
```

- After `npm run build`, the planted fault finds the one line it edits:

```
sh -c 'test "$(grep -cF "restartWindowHost(win, panes, hadWindowLink, around);" dist-main/main/hosts/host_supervisor.js)" -eq 1'
```

### Command exit codes

- `npm run build` returns 0
- `npm run --silent signals` returns 0
- `npm run --silent cycles` returns 0
- `npx prettier --check src/main/index.ts harness/gates/electron_main/main_import_clean.ts harness/shakeout/window_host_isolation.ts` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check src/main/index.ts` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `npx tsx harness/run_gates.ts --names main_import_clean,electron_security,main_signals` returns 0, after `npm run build`

## observation contract

`main_signals` drives the built app in a hidden window and reads `main.jsonl` from the first record to `APP_QUIT_COMPLETED`, the menu's commands among them. `electron_security` reads the settings of the live window.

For the close of the pass: `lifecycle_gates` and `health_nav_characterization`, which hold the start that fails; `new_window`, which holds the second window; the flow `electron_deeplink`, which holds the link that arrives before the first window; `window_host_isolation`, and the same gate with `HOST_PLANT=restart-all`, which exits 1 when it finds the planted fault; the packed app.

## rules

- 11 and 14: the entry says the order of the start, and each step has a name: `bringUp`, `waitForBackend`, `giveUpStart`, `openFirstWindow`.
- 18: the store's variables and the probe of the PATH were two variables of the module, set during the start. They are values now, handed to the step that needs them.
- 19: the failure of the backend is caught around the one call that waits for it.

## done criteria

The app's entry holds its start, no module stands between the two, and the gate that checks main's imports reads the entry's own list.

## notes

C12: the assertion "it exports `startApplication`" goes, because nothing exports it. Two take its place: the entry calls it once, and the entry requires modules to load. The others are asked of the same modules as before, for `index.ts` imports what `application.ts` did.

`HostSurroundings` was made anew for each call, so that it read the variable `STORE_ENV` late. The variable was set before the first call and never again, so one object serves.

`markDaemonUp` and the first window were in one turn of the event loop and still are: what stands between them is the end of an `await` on a settled promise, and no event of the backend can come in there.

The fault planted by `HOST_PLANT=restart-all` cannot be planted today: with it set, the gate stops at `plantedHost`, because the pattern is not in `application.js`. The path goes with this card, so the plant is given the place of the line it edits. In `host_supervisor.js`, `windowId`, `restart`, `window_hosts_1` and `service_host_1`, which the planted text reads, are in scope; a build of today's main into a scratch folder shows it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module folded into another: one concept; the rest is what names it.

---
id: 920
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 920 — the gates share one copy of each helper

*Committed in substrate-ui. It runs after 937 and before 940.*

## scope

Each function that two or more files of the harness hold alike stands once, and every file that held a copy imports it. The gates that find the folder of the last boot in lines of their own call `latestBoot`. Every gate keeps its questions, its words, its time limits and its exit codes.

It is one change, repeated (direction 25), so the two files of C3 do not bound it.

## prerequisites

- 618, 672–676, 694 (change `fault_signals.ts`, the tests of the hosts and `main_import_clean.ts`)
- 691, 821, 822, 851 (put `HostPort` at `src/window_host/host_port.ts` and the checks in `scripts/checks/`, and change paths in files this card changes)
- 876 (the last card that commits a new revision of the baselines)
- 901, 902 (cut `file_service_parity.ts` and `gate_index.ts` into modules)
- 921, 924 (rewrite the descriptions of `daemon_client.ts` and `scratch_folders.ts`)
- 925–937 (leave the library and the gates as this card finds them)

## context_files

- `../standards/python-form.md`, rules 7, 12, 15 and 17
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments", and the rows of `harness/library/`
- the eleven modules of step 1
- `harness/file_service_parity/report.ts`, as card 901 writes it
- the four gates of step 3
- `harness/tsconfig.json`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A copy goes only when the program finds its text the same as the others' of its group, and, but for those that the first paragraph of step 1 names, the same as the library's. Types and the names of parameters and locals are not compared.
- A check that fails still fails its gate: the count or the list of failures has moved into an object, and the gate reads it there.
- No gate asks, waits, prints or returns anything else than before.

## artifact contract

### Files created

- `harness/library/json_text.ts`, `digests.ts`, `host_ports.ts`, `step_verdicts.spec.ts`

### Files modified

- the eleven modules of step 1
- the files listed under "The files", by the program, and four of them first by hand
- `eslint-suppressions.json`, by ESLint's own command
- `WORKING_AGREEMENT.md`, three new rows and one note

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

**0. The gates that open no window, as they are.** One after another, because some of their checks read a clock, with nothing running beside them:

```
set -eu
kept=$(mktemp -d)
npm run build
labels() { sed -E 's/ (—|-) .*//; s/[0-9]+/N/g' | grep -E '^(PASS|FAIL)  '; }
GATES="pool_lanes request_deadlines search_worker_pool search_worker_stall window_host_requests window_host_connection_reuse window_host_parsing_and_paths gates/electron_main/main_import_clean gates/electron_main/menu_commands_agree"
for gate in $GATES; do npx tsx "harness/$gate.ts" > "$kept/out"; labels < "$kept/out" > "$kept/$(basename "$gate").before"; done
```

The same shell runs the comparison under "Command exit codes".

**1. The functions.** These do what their copies do in other words, so the program compares the copies with each other and not with the library:

- `stateAfterKey` and `takeTurn` are handed the expression that their copies read from a constant of the file;
- `stateAfterKey`, `sendSettled`, `takeTurn`, `takeEditorTurn` and `digestOfFile` call the functions beside them;
- `unlockFolder` takes the module's own import of `chmodSync`, where the copies read it from `fs`;
- `hexColour` is in its module already;
- `CheckCount`, `CheckList` and `StepReader` hold what their copies kept in a variable of the file.

**`harness/library/json_text.ts`**, new, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// A value as JSON text: compared with another, written with its keys in order, or sent as a body.

export const isSameJson = (one: unknown, other: unknown): boolean =>
  JSON.stringify(one) === JSON.stringify(other);

export const jsonWithSortedKeys = (value: unknown): string =>
  JSON.stringify(value, (_key, item: unknown) =>
    item && typeof item === "object" && !Array.isArray(item)
      ? Object.fromEntries(Object.entries(item).sort(([left], [right]) => (left < right ? -1 : 1)))
      : item,
  );

export const bodyText = (body: unknown): string =>
  typeof body === "string" ? body : JSON.stringify(body);
```

**`harness/library/digests.ts`**, new, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The SHA-256 of some bytes or of a file, in hexadecimal.

import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";

export const digestOf = (bytes: Buffer): string => createHash("sha256").update(bytes).digest("hex");

export const digestOfFile = (path: string): string => digestOf(readFileSync(path));
```

**`harness/library/host_ports.ts`**, new, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// A port of Node's worker_threads as the end a host's link speaks to, which names its events as a
// port of Electron does.

import type { MessagePort } from "node:worker_threads";
import type { HostPort } from "../../src/window_host/host_port";

export function hostEnd(port: MessagePort): HostPort {
  const end: HostPort = {
    on(event: "message" | "close", listener: ((ev: { data: unknown }) => void) & (() => void)) {
      if (event === "message")
        port.on("message", (data: unknown) => {
          listener({ data });
        });
      else
        port.on("close", () => {
          listener();
        });
      return end;
    },
    postMessage: (message: unknown) => {
      port.postMessage(message);
    },
    start: () => {
      port.start();
    },
    close: () => {
      port.close();
    },
  };
  return end;
}
```

**`harness/library/step_verdicts.ts`**, at its end:

```ts

export class CheckCount {
  private failed = 0;
  constructor(private readonly dash = "—") {}

  get failures(): number {
    return this.failed;
  }

  check(label: string, held: boolean, detail = ""): void {
    if (!held) this.failed += 1;
    console.log(`${held ? "PASS" : "FAIL"}  ${label}${detail ? ` ${this.dash} ${detail}` : ""}`);
  }
}

export class CheckList {
  readonly failures: string[] = [];

  check(held: boolean, what: string): void {
    if (!held) this.failures.push(what);
    console.log(`${held ? "ok  " : "FAIL"} ${what}`);
  }
}
```

**`harness/library/step_verdicts.spec.ts`**, new, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey

import { strict as assert } from "node:assert";
import { test } from "node:test";
import { CheckCount, CheckList } from "./step_verdicts";

function linesOf(act: () => void): string[] {
  const lines: string[] = [];
  const log = console.log;
  console.log = (line: string) => {
    lines.push(line);
  };
  try {
    act();
  } finally {
    console.log = log;
  }
  return lines;
}

void test("CheckCount prints each check and counts the ones that failed", () => {
  const checks = new CheckCount();
  const lines = linesOf(() => {
    checks.check("the socket opens", true);
    checks.check("the answer comes", false, "none in 5 ms");
  });
  assert.deepEqual(lines, ["PASS  the socket opens", "FAIL  the answer comes — none in 5 ms"]);
  assert.equal(checks.failures, 1);
});

void test("CheckCount puts the dash it was given before the detail", () => {
  const checks = new CheckCount("-");
  assert.deepEqual(
    linesOf(() => checks.check("the menu agrees", true, "12 items")),
    ["PASS  the menu agrees - 12 items"],
  );
});

void test("CheckList prints each check and keeps the words of the ones that failed", () => {
  const checks = new CheckList();
  const lines = linesOf(() => {
    checks.check(true, "the pane opens");
    checks.check(false, "the pane closes");
  });
  assert.deepEqual(lines, ["ok   the pane opens", "FAIL the pane closes"]);
  assert.deepEqual(checks.failures, ["the pane closes"]);
});
```

**`harness/library/window_reading.ts`**. The imports. Old:

```ts
import type { Page } from "playwright";
import type { EmittedRecord } from "../flows/flow";
```

New:

```ts
import type { Locator, Page } from "playwright";
import type { EmittedRecord } from "../flows/flow";
import type { RecordEnvelope } from "./record_reading";
```

At its end:

```ts

export const firstVisible = (win: Page, selector: string): Locator =>
  win.locator(selector).filter({ visible: true }).first();

export const isSettingsOpen = (win: Page): Promise<boolean> =>
  win.getByText("SETTINGS · ⌘,", { exact: true }).isVisible();

export const isAnyDrawn = (win: Page, selector: string): Promise<boolean> =>
  win.evaluate(
    (query) =>
      Array.from(document.querySelectorAll(query)).some(
        (element) => (element as HTMLElement).offsetParent !== null,
      ),
    selector,
  );

export const numberInPage = (win: Page, expression: string): Promise<number> =>
  win.evaluate<number>(expression);

export interface WindowSignal {
  name: string;
  payload?: Record<string, unknown>;
}

export const windowSignals = (win: Page): Promise<WindowSignal[]> =>
  win.evaluate(() => (window as unknown as { __vmSignals?: WindowSignal[] }).__vmSignals ?? []);

export interface TranscriptRow {
  seq: number;
  role: string;
  text: string;
}

interface FirstPane<Snapshot> {
  __vm: { get(pane: number): { snapshot(): Snapshot } };
}

export const transcriptRows = (win: Page): Promise<TranscriptRow[]> =>
  win.evaluate(() =>
    (window as unknown as FirstPane<{ transcript: TranscriptRow[] }>).__vm
      .get(1)
      .snapshot()
      .transcript.map((row) => ({ seq: row.seq, role: row.role, text: row.text })),
  );

export const countModelRows = (win: Page): Promise<number> =>
  win.evaluate(
    () =>
      (window as unknown as FirstPane<{ transcript: TranscriptRow[] }>).__vm
        .get(1)
        .snapshot()
        .transcript.filter((row) => row.role === "model").length,
  );

export const paneEnvelopes = (win: Page): Promise<RecordEnvelope[]> =>
  win.evaluate(
    () =>
      (window as unknown as FirstPane<{ rawEnvelopes?: RecordEnvelope[] }>).__vm.get(1).snapshot()
        .rawEnvelopes ?? [],
  );

export const countReturned = (win: Page): Promise<number> =>
  win.evaluate(
    () =>
      (
        (window as unknown as FirstPane<{ rawEnvelopes?: RecordEnvelope[] }>).__vm.get(1).snapshot()
          .rawEnvelopes ?? []
      ).filter((envelope) => envelope.kind === "Returned").length,
  );
```

**`harness/library/pane_driving.ts`**. The imports. Old:

```ts
import type { Page } from "playwright";
import { settled, waitForExpression } from "./window_reading";
```

New:

```ts
import type { Locator, Page } from "playwright";
import {
  countModelRows,
  countReturned,
  isAnyDrawn,
  settled,
  untilSettled,
  waitForExpression,
} from "./window_reading";
```

`editorShown` asks what `isAnyDrawn` asks, of one selector, so it goes and `setEditor` calls `isAnyDrawn`. Old:

```ts
const editorShown = (win: Page) =>
  win.evaluate<boolean>(
    "Array.from(document.querySelectorAll('[data-editor-view]')).some(function (e) { return e.offsetParent !== null; })",
  );

export async function setEditor(win: Page, on: boolean, bound: number): Promise<void> {
  if ((await editorShown(win)) === on) return;
```

New:

```ts
export async function setEditor(win: Page, on: boolean, bound: number): Promise<void> {
  if ((await isAnyDrawn(win, "[data-editor-view]")) === on) return;
```

Old: `    () => editorShown(win),` New: `    () => isAnyDrawn(win, "[data-editor-view]"),`

At its end:

```ts

export async function clickText(win: Page, text: string): Promise<void> {
  await win
    .locator("span")
    .filter({ hasText: new RegExp(`^${text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}$`) })
    .filter({ visible: true })
    .first()
    .click();
  await settled(win);
}

export const clickInPage = (target: Locator): Promise<void> =>
  target.evaluate((element) => {
    (element as HTMLElement).click();
  });

export async function pressTimes(win: Page, key: string, times = 1): Promise<void> {
  for (let press = 0; press < times; press++) await win.keyboard.press(key);
}

export async function pressSettled(win: Page, key: string): Promise<void> {
  await win.keyboard.press(key);
  await settled(win);
}

export async function stateAfterKey<State>(
  win: Page,
  key: string,
  expression: string,
): Promise<State> {
  await pressSettled(win, key);
  return win.evaluate<State>(expression);
}

export async function sendMessage(win: Page, text: string): Promise<void> {
  const bar = win.locator('[data-pane="1"] [data-input-bar]').first();
  await bar.click();
  await bar.fill(text);
  await win.keyboard.press("Enter");
}

export async function sendSettled(win: Page, text: string): Promise<void> {
  await sendMessage(win, text);
  await settled(win);
}

export async function takeTurn(
  win: Page,
  text: string,
  barExpression: string,
  send = sendMessage,
): Promise<void> {
  const before = await countModelRows(win);
  await send(win, text);
  await waitForExpression(
    win,
    `window.__vm.get(1).snapshot().transcript.filter((r) => r.role === "model").length > ${before} && /returned/.test(${barExpression})`,
    { timeout: 20_000 },
  );
}

export async function takeEditorTurn(win: Page, text: string): Promise<void> {
  const before = await countReturned(win);
  const box = win.locator('[data-editor-area="bottom"] textarea[data-input-bar]').first();
  await box.click();
  await box.fill(text);
  await win.keyboard.press("Enter");
  await untilSettled(
    win,
    "the turn's Returned",
    () => countReturned(win),
    (returned) => returned > before,
    300_000,
  );
  await settled(win);
}
```

**`harness/library/main_process_driving.ts`**. The imports. Old:

```ts
import { sleep, type Steps } from "./step_verdicts";
```

New:

```ts
import { sleep, type Steps } from "./step_verdicts";
import { settled } from "./window_reading";
```

At its end:

```ts

export async function clickMenuItemIfThere(app: ElectronApplication, id: string): Promise<void> {
  await app.evaluate(({ Menu }, itemId) => {
    Menu.getApplicationMenu()?.getMenuItemById(itemId)?.click();
  }, id);
}

export async function sizeWindow(
  app: ElectronApplication,
  win: Page,
  width: number,
  height: number,
): Promise<void> {
  await setContentSize(app, width, height);
  await win.waitForFunction((wanted) => window.innerWidth === wanted, width, { timeout: 10_000 });
  await settled(win);
}
```

**`harness/library/editor_reading.ts`**, at its end:

```ts
export const bytesRowText = (win: Page, path: string, row: number) =>
  win.evaluate<string | null>(
    `(function () { var e = document.querySelector('[data-bytes-view="${path}"] [data-bytes-row="${row}"]'); return e ? e.textContent : null; })()`,
  );
```

**`harness/library/scratch_repository.ts`**. Old: `import { execFileSync } from "node:child_process";` New: `import { execFileSync, spawnSync } from "node:child_process";`. At its end:

```ts

export const gitOutput = (...args: string[]): string =>
  (spawnSync("git", args, { encoding: "utf8" }).stdout || "").trim();
```

**`harness/library/scratch_folders.ts`**. Old: `import { mkdirSync, mkdtempSync, rmSync } from "node:fs";` New: `import { chmodSync, mkdirSync, mkdtempSync, rmSync } from "node:fs";`. At its end:

```ts

export function unlockFolder(fixture: { ws: string }): void {
  chmodSync(join(fixture.ws, "locked"), 0o700);
}
```

**`harness/library/daemon_client.ts`**, at its end:

```ts

export async function callDaemon(
  win: Page,
  method: string,
  url: string,
  body?: unknown,
  // eslint-disable-next-line @typescript-eslint/no-explicit-any -- each endpoint's body has its own fields; callers coerce the one they read
): Promise<{ status: number; data: any }> {
  const got = await daemonOf(win).call(method, url, body);
  return { status: got.status, data: got.data };
}
```

**`harness/library/trace_reading.ts`**, as card 925 leaves it. Old:

```ts
export function traceRecords<T>(state: string, file: string): T[] {
  return readFileSync(join(latestBoot(state), file), "utf8")
    .split("\n")
    .filter(Boolean)
    .map((line) => JSON.parse(line) as T);
}
```

New:

```ts
export function readJsonl<T>(path: string): T[] {
  return readFileSync(path, "utf8")
    .split("\n")
    .filter(Boolean)
    .map((line) => JSON.parse(line) as T);
}

export function traceRecords<T>(state: string, file: string): T[] {
  return readJsonl<T>(join(latestBoot(state), file));
}
```

**`harness/pixel/screenshot_colours.ts`** holds the type `Rgb` and the function `hexColour` already, which is what `rgb` and `hex` of four files do. Below `hexColour`:

```ts

export const colourDistance = (one: Rgb, other: Rgb): number =>
  Math.hypot(one[0] - other[0], one[1] - other[1], one[2] - other[2]);
```

**`harness/shakeout/multiple_pane_steps.ts`** holds the type `Step` and the function `read` that the four copies call. Below `read`:

```ts

export class StepReader {
  private label = "start";

  get at(): string {
    return this.label;
  }

  read(win: Page, label: string, pane: number, shots: string): Promise<Step> {
    this.label = label;
    return read(win, label, pane, shots);
  }
}
```

**2. `harness/file_service_parity/report.ts`**, in `failRowsThatDiffer`. The line it prints is the one `check` prints. Old:

```ts
    if (daemon !== service) {
      failures += 1;
      console.log(`FAIL  hashes differ: ${route} ${name}`);
    }
```

New:

```ts
    if (daemon !== service) check(`hashes differ: ${route} ${name}`, false);
```

**3. Four gates whose lines on the last boot stand apart from each other.** The program finds the other 28.

**`harness/shakeout/editor_edit_any_file.ts`**. In the import from `"../library/trace_reading"`, `fileServiceRecords,` becomes `fileServiceRecords,` and `latestBoot,`. Old:

```ts
  const traces = join(launch.state, "electron", "logs", "traces");
  const serverRecs = () => {
    const boot = readdirSync(traces).sort().pop()!;
    return {
      boot,
      recs: readFileSync(join(traces, boot, "server.jsonl"), "utf8")
```

New:

```ts
  const serverRecs = () => {
    const boot = latestBoot(launch.state);
    return {
      boot,
      recs: readFileSync(join(boot, "server.jsonl"), "utf8")
```

Old: `    const mainRecs = readFileSync(join(traces, boot, "main.jsonl"), "utf8")` New:

```ts
    const mainRecs = readFileSync(join(boot, "main.jsonl"), "utf8")
```

**`harness/shakeout/editor_open_speed.ts`**. Old: `import { bootedPayload, buildKind, windowRecords } from "../library/trace_reading";` New:

```ts
import { bootedPayload, buildKind, latestBoot, windowRecords } from "../library/trace_reading";
```

Old:

```ts
    const boot = readdirSync(traces).sort().pop()!;
    const server = ["server.jsonl", "main.jsonl"]
      .flatMap((file) =>
        readFileSync(join(traces, boot, file), "utf8")
```

New:

```ts
    const boot = latestBoot(launch.state);
    const server = ["server.jsonl", "main.jsonl"]
      .flatMap((file) =>
        readFileSync(join(boot, file), "utf8")
```

**`harness/shakeout/transcript_follow.ts`**. Old:

```ts
import { launchArgs } from "../library/launch";
import { waitForExpression } from "../library/window_reading";
```

New:

```ts
import { launchArgs } from "../library/launch";
import { latestBoot } from "../library/trace_reading";
import { waitForExpression } from "../library/window_reading";
```

Old: `let traces = "";` New: `let state = "";`

Old: `  traces = join(args.state, "electron", "logs", "traces");` New: `  state = args.state;`

Old:

```ts
  const boot = readdirSync(traces).sort().pop()!;
  return readFileSync(join(traces, boot, "window-1.jsonl"), "utf8")
```

New:

```ts
  return readFileSync(join(latestBoot(state), "window-1.jsonl"), "utf8")
```

**`harness/shakeout/turn_ack_after_attach.ts`**. Old: `import { readdirSync, readFileSync } from "node:fs";` New: `import { readFileSync } from "node:fs";`

Old:

```ts
import { launchArgs } from "../library/launch";
import { settled, waitForApp, waitForExpression } from "../library/window_reading";
```

New:

```ts
import { launchArgs } from "../library/launch";
import { latestBoot } from "../library/trace_reading";
import { settled, waitForApp, waitForExpression } from "../library/window_reading";
```

Old:

```ts
    const boot = join(
      launch.state,
      "electron",
      "logs",
      "traces",
      readdirSync(join(launch.state, "electron", "logs", "traces"))
        .sort()
        .pop()!,
    );
```

New:

```ts
    const boot = latestBoot(launch.state);
```

**4. The program.** It is run once and not kept. It reads the harness through TypeScript's checker, so a use is one of the copy and not of another thing of the same name. It finds each copy, compares it, deletes it, gives every use the library's name, mends the imports, and takes out a type of the file that nothing uses any more. It writes nothing until every file is worked out, and stops with the place when a copy is not there, is not alike, is used in a way it does not know, or is left over:

```
cat > "$kept/join.cjs" <<'JS'
const fs = require("node:fs");
const path = require("node:path");
const ts = require(path.join(process.cwd(), "node_modules/typescript"));

const LIBRARY = "harness/library";
const COLOURS = "harness/pixel/screenshot_colours";
const gates = (text) =>
  text
    .trim()
    .split(/\s+/)
    .map((name) => `harness/shakeout/${name}.ts`);
const PARITY = "harness/file_service_parity";

const FUNCTIONS = [
  {
    home: `${LIBRARY}/json_text`,
    to: "jsonWithSortedKeys",
    copies: {
      canonical: [
        "harness/golden_master.ts",
        "harness/window_host_requests.ts",
        ...gates("window_trace_characterization"),
      ],
    },
  },
  {
    home: `${LIBRARY}/json_text`,
    to: "isSameJson",
    copies: {
      same: gates(
        "editor_chips editor_left_tabs editor_quick_open editor_save_on_send editor_search_query_scene editor_tree_find",
      ),
    },
  },
  {
    home: `${LIBRARY}/json_text`,
    to: "bodyText",
    copies: { bodyText: [`${PARITY}/search_cases.ts`], asText: [`${PARITY}/write_cases.ts`] },
  },
  {
    home: `${LIBRARY}/digests`,
    to: "digestOf",
    copies: { sha: gates("editor_edit_any_file editor_type_digits") },
  },
  {
    home: `${LIBRARY}/digests`,
    to: "digestOfFile",
    differs: true,
    copies: { sha: gates("editor_editing editor_undo") },
  },
  {
    home: `${LIBRARY}/host_ports`,
    to: "hostEnd",
    copies: { hostEnd: ["harness/service_host_thread.ts", `${PARITY}/service_links.ts`] },
  },
  {
    home: `${LIBRARY}/scratch_folders`,
    to: "unlockFolder",
    copies: {
      unlockListing: [`${PARITY}/listing_workspaces.ts`],
      unlockSearch: [`${PARITY}/search_workspaces.ts`],
    },
    differs: true,
  },
  {
    home: `${LIBRARY}/scratch_repository`,
    to: "gitOutput",
    copies: { git: ["harness/measurements/connection_baselines.ts", ...gates("main_free")] },
  },
  {
    home: `${LIBRARY}/daemon_client`,
    to: "callDaemon",
    copies: {
      call: gates("editor_inspector_caret_scene turn_attachments_signals workspace_files_signals"),
    },
  },
  {
    home: `${LIBRARY}/trace_reading`,
    to: "readJsonl",
    of: "Rec",
    copies: { read: gates("main_signals"), readJsonl: gates("trace_files") },
  },
  {
    home: `${LIBRARY}/editor_reading`,
    to: "bytesRowText",
    copies: { row: gates("editor_any_size editor_bytes editor_type_digits") },
  },
  {
    home: `${LIBRARY}/main_process_driving`,
    to: "clickMenuItemIfThere",
    copies: { clickMenu: gates("pane_grid transcript_root_kept"), menu: gates("view_signals") },
  },
  {
    home: `${LIBRARY}/main_process_driving`,
    to: "sizeWindow",
    copies: { size: gates("editor_tree editor_view") },
  },
  {
    home: `${LIBRARY}/window_reading`,
    to: "countReturned",
    copies: {
      returned: [
        "harness/measurements/editor_open_frames.ts",
        ...gates(
          "editor_any_size editor_bytes editor_changes_unsaved editor_chips editor_context_menu editor_drag_chips editor_edit_any_file editor_encodings editor_follow editor_highlight editor_highlight_seen editor_left_tabs editor_open_speed editor_save_on_send editor_selection_chips editor_type_digits message_refused_order narrow_text sent_message_chips transcript_spacing type_metrics",
        ),
      ],
    },
  },
  {
    home: `${LIBRARY}/window_reading`,
    to: "firstVisible",
    copies: {
      visible: [
        "harness/pixel/screen_capture.ts",
        ...gates(
          "action_signals cli_login_signals dialogs editor_view escape_order first_run_footer invariant_signals key_signals lens_signals menu_commands meta_inspector_io_scene record_open_signals session_action_signals trace_reader view_signals",
        ),
      ],
    },
  },
  {
    home: `${LIBRARY}/window_reading`,
    to: "isSettingsOpen",
    copies: { settingsOpen: gates("dialogs escape_order") },
  },
  {
    home: `${LIBRARY}/window_reading`,
    to: "isAnyDrawn",
    copies: { shown: gates("editor_keys editor_view") },
  },
  {
    home: `${LIBRARY}/window_reading`,
    to: "numberInPage",
    copies: { num: gates("reveal_keys reveal_timing") },
  },
  {
    home: `${LIBRARY}/window_reading`,
    to: "windowSignals",
    copies: { signals: gates("first_run_footer menu_commands") },
  },
  {
    home: `${LIBRARY}/window_reading`,
    to: "transcriptRows",
    copies: { transcript: gates("editor_save_on_send image_chip_claude message_refused_order") },
  },
  {
    home: `${LIBRARY}/window_reading`,
    to: "countModelRows",
    copies: {
      modelRows: gates("new_window"),
      replies: gates("session_prompt_once_across_restart"),
    },
  },
  {
    home: `${LIBRARY}/window_reading`,
    to: "paneEnvelopes",
    copies: { envs: gates("editor_context_menu_escape editor_escape_interrupt image_chip_claude") },
  },
  {
    home: `${LIBRARY}/pane_driving`,
    to: "clickText",
    copies: {
      clickText: ["harness/pixel/screen_capture.ts"],
      chip: gates("meta_inspector_io_scene"),
    },
  },
  {
    home: `${LIBRARY}/pane_driving`,
    to: "clickInPage",
    copies: { domClick: gates("request_rows signin_card") },
  },
  {
    home: `${LIBRARY}/pane_driving`,
    to: "pressTimes",
    copies: { press: gates("editor_context_menu editor_selection_chips") },
  },
  {
    home: `${LIBRARY}/pane_driving`,
    to: "pressSettled",
    copies: { press: gates("escape_order key_signals reveal_keys") },
  },
  {
    home: `${LIBRARY}/pane_driving`,
    to: "stateAfterKey",
    of: "S",
    added: "STATE",
    differs: true,
    copies: {
      press: gates("left_folds_parent left_folds_workspace records_keys slash_choice_keys"),
    },
  },
  {
    home: `${LIBRARY}/pane_driving`,
    to: "sendMessage",
    copies: {
      type: gates("controls_mid_session language_lens_bars language_lens_views think_level"),
    },
  },
  {
    home: `${LIBRARY}/pane_driving`,
    to: "takeTurn",
    added: "BAR",
    differs: true,
    copies: { turn: gates("controls_mid_session language_lens_bars language_lens_views") },
  },
  {
    home: `${LIBRARY}/pane_driving`,
    to: "takeTurn",
    added: "BAR, sendSettled",
    differs: true,
    copies: { turn: gates("language_rule_ellipsis") },
  },
  {
    home: `${LIBRARY}/pane_driving`,
    to: "sendSettled",
    differs: true,
    copies: { type: gates("language_bar_line language_rule_ellipsis") },
  },
  {
    home: `${LIBRARY}/pane_driving`,
    to: "takeEditorTurn",
    differs: true,
    copies: { turn: gates("editor_follow editor_left_tabs") },
  },
  {
    home: COLOURS,
    to: "hexColour",
    differs: true,
    copies: { rgb: ["harness/measurements/editor_colours_seen.ts", ...gates("reply_code_blocks")] },
  },
  {
    home: COLOURS,
    to: "hexColour",
    differs: true,
    copies: { hex: gates("editor_ground editor_highlight_seen") },
  },
  {
    home: COLOURS,
    to: "colourDistance",
    copies: { dist: gates("editor_ground editor_highlight_seen") },
  },
];

const COUNTS = `${LIBRARY}/step_verdicts`;
const OBJECTS = [
  {
    home: COUNTS,
    type: "CheckCount",
    given: "",
    object: "checks",
    copy: "check",
    state: "failures",
    field: "failures",
    files: [
      "harness/daemon_requests_rig.ts",
      `${PARITY}/report.ts`,
      "harness/pool_lanes.ts",
      "harness/request_deadlines_port_scenes.ts",
      ...gates("daemon_events_probe daemon_fetch_probe"),
    ],
  },
  {
    home: COUNTS,
    type: "CheckCount",
    given: "",
    object: "checks",
    copy: "check",
    state: "failures",
    field: "failures",
    files: ["harness/search_worker_pool.ts", "harness/search_worker_stall.ts"],
  },
  {
    home: COUNTS,
    type: "CheckCount",
    given: '"-"',
    object: "checks",
    copy: "check",
    state: "failures",
    field: "failures",
    files: [
      "harness/gates/electron_main/main_import_clean.ts",
      "harness/gates/electron_main/menu_commands_agree.ts",
    ],
  },
  {
    home: COUNTS,
    type: "CheckList",
    given: "",
    object: "checks",
    copy: "check",
    state: "failures",
    field: "failures",
    files: gates("action_signals fault_signals"),
  },
  {
    home: COUNTS,
    type: "CheckList",
    given: "",
    object: "checks",
    copy: "check",
    state: "fails",
    field: "failures",
    files: gates("lifecycle_gates tasks_gate transcript_follow"),
  },
  {
    home: "harness/shakeout/multiple_pane_steps",
    type: "StepReader",
    given: "",
    object: "reader",
    copy: "read",
    state: "at",
    field: "at",
    files: gates(
      "editor_find_and_close editor_follow_per_pane editor_one_session_two_panes editor_unsaved_per_pane",
    ),
  },
];

const LAST_BOOT = [
  "harness/flows/electron_deeplink.ts",
  ...gates(
    "attachments_by_reference_live editor_any_size editor_base_colours editor_bytes editor_centre editor_chips editor_dots editor_encodings editor_inspector editor_markdown_links editor_save editor_save_on_send editor_search editor_tree editor_tree_find editor_undo editor_view four_windows_report image_chip_claude message_refused_order narrow_text request_rows sent_message_chips session_hunks transcript_spacing turn_attachments_signals workspace_files_signals",
  ),
];

const STAYS = new Map([["harness/shakeout/reveal_keys.ts", "flag"]]);

function stop(message) {
  throw new Error(message);
}

const parsed = (name, text) => ts.createSourceFile(name, text, ts.ScriptTarget.Latest, true);
const isMember = (node) => ts.isPropertyAccessExpression(node.parent) && node.parent.name === node;

function declared(source, name) {
  for (const statement of source.statements) {
    if (ts.isFunctionDeclaration(statement) && statement.name?.text === name)
      return { statement, word: statement.name, value: statement };
    if (!ts.isVariableStatement(statement)) continue;
    const found = statement.declarationList.declarations.find((one) => one.name.getText() === name);
    if (!found) continue;
    if (statement.declarationList.declarations.length > 1)
      stop(`${source.fileName}: ${name} shares its statement`);
    return { statement, word: found.name, value: found.initializer };
  }
  return null;
}

const isPublic = (statement) =>
  (ts.getModifiers(statement) ?? []).some((one) => one.kind === ts.SyntaxKind.ExportKeyword);

const IGNORED = new Set([";", ",", "(", ")", "{", "}", "=>", "async", "const", "return"]);

function shape(value) {
  const locals = new Map();
  const collect = (node) => {
    if (ts.isTypeNode(node)) return;
    const holds =
      ts.isParameter(node) || ts.isVariableDeclaration(node) || ts.isBindingElement(node);
    if (holds && ts.isIdentifier(node.name) && !locals.has(node.name.text))
      locals.set(node.name.text, `$${locals.size}`);
    node.forEachChild(collect);
  };
  collect(value);
  const words = [];
  const read = (node) => {
    if (ts.isTypeNode(node)) return;
    if (
      ts.isAsExpression(node) ||
      ts.isNonNullExpression(node) ||
      ts.isParenthesizedExpression(node)
    )
      return read(node.expression);
    if (ts.isCallExpression(node) && node.typeArguments)
      return [node.expression, ...node.arguments].forEach(read);
    if ((ts.isParameter(node) || ts.isVariableDeclaration(node)) && node.type)
      return [node.name, node.initializer].filter(Boolean).forEach(read);
    if (node.getChildCount() > 0) return node.getChildren().forEach(read);
    const word = node.getText();
    if (ts.isIdentifier(node) && !isMember(node)) words.push(locals.get(word) ?? word);
    else if (!IGNORED.has(word)) words.push(word);
  };
  value.parameters.forEach(read);
  read(value.body);
  return words.join(" ");
}

const settings = ts.readConfigFile("harness/tsconfig.json", ts.sys.readFile).config;
const config = ts.parseJsonConfigFileContent(settings, ts.sys, "harness");
const program = ts.createProgram(config.fileNames, config.options);
const checker = program.getTypeChecker();
const sources = new Map();
for (const source of program.getSourceFiles()) {
  const name = path.relative(process.cwd(), source.fileName);
  if (name.startsWith("harness/")) sources.set(name, source);
}

function meant(node) {
  const symbol = ts.isShorthandPropertyAssignment(node.parent)
    ? checker.getShorthandAssignmentValueSymbol(node.parent)
    : checker.getSymbolAtLocation(node);
  return symbol && symbol.flags & ts.SymbolFlags.Alias ? checker.getAliasedSymbol(symbol) : symbol;
}

const uses = new Map();
for (const [name, source] of sources) {
  const note = (node) => {
    const symbol = ts.isIdentifier(node) ? meant(node) : undefined;
    if (symbol) uses.set(symbol, [...(uses.get(symbol) ?? []), { name, node }]);
    node.forEachChild(note);
  };
  source.forEachChild(note);
}

const edits = new Map();
const needs = new Map();
const dropped = new Map();
const gone = [];
const left = new Set();

function edit(name, start, end, text) {
  edits.set(name, [...(edits.get(name) ?? []), { start, end, text }]);
}

function need(name, module, word) {
  needs.set(name, [...(needs.get(name) ?? []), { module, word }]);
}

function drop({ name, node }) {
  dropped.set(name, new Set([...(dropped.get(name) ?? []), node.parent.name.text]));
}

function between(name, module) {
  const way = path.relative(path.dirname(name), module);
  return way.startsWith(".") ? way : `./${way}`;
}

function findCopy(name, copy) {
  const source = sources.get(name) ?? stop(`${name} is not there`);
  const found = declared(source, copy) ?? stop(`${name} declares no ${copy}`);
  gone.push({ name, start: found.statement.getStart(), end: found.statement.getEnd() });
  return found;
}

const isGone = ({ name, node }) =>
  gone.some((one) => one.name === name && node.getStart() >= one.start && node.getEnd() <= one.end);

function outside(found) {
  return (uses.get(meant(found.word)) ?? []).filter((use) => !isGone(use));
}

function replaceUse({ name, node }, text) {
  if (ts.isShorthandPropertyAssignment(node.parent)) stop(`${name}: ${text} in a shorthand`);
  edit(name, node.getStart(), node.getEnd(), text);
}

function addArguments({ name, node }, text) {
  const call = node.parent;
  if (!ts.isCallExpression(call) || call.expression !== node)
    stop(`${name}: ${text} is not called`);
  const end = call.arguments[call.arguments.length - 1].getEnd();
  edit(name, end, end, `, ${text}`);
}

function alike(shapes, what) {
  if (new Set(shapes).size !== 1) stop(`${what}: the copies are not alike`);
  left.add(shapes[0]);
}

const functions = FUNCTIONS.map((one) => ({
  ...one,
  found: Object.entries(one.copies).flatMap(([copy, names]) =>
    names.map((name) => ({ name, ...findCopy(name, copy) })),
  ),
}));
const objects = OBJECTS.map((one) => ({
  ...one,
  found: one.files.map((name) => ({
    name,
    ...findCopy(name, one.copy),
    state: findCopy(name, one.state),
  })),
}));
for (const { home, to, found, differs } of functions) {
  const kept = declared(sources.get(`${home}.ts`) ?? stop(`${home}.ts is not there`), to);
  if (!kept) stop(`${home}.ts declares no ${to}`);
  alike([...found.map((one) => shape(one.value)), ...(differs ? [] : [shape(kept.value)])], to);
}
for (const { files, copy, found } of objects)
  alike(
    found.map((one) => shape(one.value)),
    `${copy} of ${files[0]}`,
  );

for (const { home, to, of, added, found } of functions)
  for (const one of found) {
    edit(one.name, one.statement.getStart(), one.statement.getEnd(), "");
    for (const use of outside(one)) {
      if (ts.isImportSpecifier(use.node.parent)) {
        drop(use);
        continue;
      }
      replaceUse(use, of ? `${to}<${of}>` : to);
      need(use.name, home, to);
      if (!added) continue;
      addArguments(use, added);
      if (added.includes("sendSettled")) need(use.name, home, "sendSettled");
    }
  }

for (const { home, type, given, object, copy, field, found } of objects)
  for (const one of found) {
    const front = isPublic(one.statement) ? "export " : "";
    const { statement } = one.state;
    edit(
      one.name,
      statement.getStart(),
      statement.getEnd(),
      `${front}const ${object} = new ${type}(${given});`,
    );
    edit(one.name, one.statement.getStart(), one.statement.getEnd(), "");
    need(one.name, home, type);
    for (const [from, member] of [
      [one, copy],
      [one.state, field],
    ])
      for (const use of outside(from)) {
        if (ts.isImportSpecifier(use.node.parent)) {
          drop(use);
          continue;
        }
        replaceUse(use, `${object}.${member}`);
        if (use.name !== one.name) need(use.name, one.name.replace(/\.ts$/, ""), object);
      }
  }

const isCallOf = (node, name) => ts.isCallExpression(node) && node.expression.getText() === name;

for (const name of LAST_BOOT) {
  const source = sources.get(name) ?? stop(`${name} is not there`);
  const pairs = [];
  const look = (node) => {
    if (ts.isBlock(node) || ts.isSourceFile(node))
      node.statements.forEach((statement, at) => {
        const next = node.statements[at + 1];
        const first = /^const traces = join\((.+), "electron", "logs", "traces"\);$/.exec(
          statement.getText(),
        );
        const second = /^const boot = readdirSync\(traces\)\.sort\(\)\.pop\(\)(!| as string);$/;
        if (first && next && second.test(next.getText()))
          pairs.push({ statement, next, state: first[1] });
      });
    node.forEachChild(look);
  };
  look(source);
  if (pairs.length !== 1) stop(`${name} finds the last boot ${pairs.length} times`);
  const [{ statement, next, state }] = pairs;
  edit(name, statement.getStart(), next.getEnd(), `const boot = latestBoot(${state});`);
  need(name, `${LIBRARY}/trace_reading`, "latestBoot");
  const variable = (one) => meant(one.declarationList.declarations[0].name);
  const within = (use) =>
    use.node.getStart() >= statement.getStart() && use.node.getEnd() <= next.getEnd();
  const boots = uses.get(variable(next)).filter((use) => !within(use));
  for (const use of uses.get(variable(statement)).filter((one) => !within(one))) {
    const call = use.node.parent;
    const [one, other, third] = call.arguments ?? [];
    if (!isCallOf(call, "join") || one !== use.node || other?.getText() !== "boot")
      stop(`${name} uses its traces folder in another way`);
    boots.splice(
      boots.findIndex((found) => found.node === other),
      1,
    );
    if (third) edit(name, one.getStart(), third.getStart(), "boot, ");
    else edit(name, call.getStart(), call.getEnd(), "boot");
  }
  if (boots.length > 0) stop(`${name} uses its boot in another way`);
}

const touched = [...new Set([...edits.keys(), ...needs.keys(), ...dropped.keys()])].sort();

function wordsOf(source) {
  const words = new Map();
  const count = (node) => {
    if (ts.isImportDeclaration(node)) return;
    const own = ts.isTypeAliasDeclaration(node.parent ?? node) && node.parent.name === node;
    const face = ts.isInterfaceDeclaration(node.parent ?? node) && node.parent.name === node;
    const key = ts.isPropertyAssignment(node.parent ?? node) && node.parent.name === node;
    if (ts.isIdentifier(node) && !own && !face && !key && !(node.parent && isMember(node)))
      words.set(node.text, (words.get(node.text) ?? 0) + 1);
    node.forEachChild(count);
  };
  source.forEachChild(count);
  return words;
}

function withoutUnusedTypes(name, text) {
  const source = parsed(name, text);
  const words = wordsOf(source);
  const unused = source.statements.find(
    (one) =>
      (ts.isTypeAliasDeclaration(one) || ts.isInterfaceDeclaration(one)) &&
      !isPublic(one) &&
      !words.has(one.name.text),
  );
  if (!unused) return text;
  return withoutUnusedTypes(name, text.slice(0, unused.getStart()) + text.slice(unused.getEnd()));
}

function importText(clause, named, from) {
  const type = clause.isTypeOnly ? "type " : "";
  const list = named.length > 0 ? `{ ${named.join(", ")} }` : "";
  return `import ${type}${[clause.name?.text, list].filter(Boolean).join(", ")} from ${from};`;
}

function withImports(name, text) {
  const source = parsed(name, text);
  const words = wordsOf(source);
  const wanted = new Map();
  for (const { module, word } of needs.get(name) ?? [])
    if (module !== name.replace(/\.ts$/, ""))
      wanted.set(
        between(name, module),
        new Set([...(wanted.get(between(name, module)) ?? []), word]),
      );
  const changes = [];
  let last = null;
  for (const one of source.statements.filter(ts.isImportDeclaration)) {
    last = one;
    const clause = one.importClause;
    if (!clause) continue;
    const bindings = clause.namedBindings;
    if (bindings && ts.isNamespaceImport(bindings)) {
      if (!words.has(bindings.name.text)) changes.push([one.getStart(), one.getEnd(), ""]);
      continue;
    }
    const named = (bindings?.elements ?? []).filter(
      (part) => words.has(part.name.text) && !dropped.get(name)?.has(part.name.text),
    );
    const asked = clause.isTypeOnly ? undefined : wanted.get(one.moduleSpecifier.text);
    const held = new Set(named.map((part) => part.name.text));
    const added = [...(asked ?? [])].filter((word) => !held.has(word));
    if (asked) wanted.delete(one.moduleSpecifier.text);
    if (added.length === 0 && named.length === (bindings?.elements.length ?? 0)) continue;
    const parts = [...named.map((part) => part.getText()), ...added];
    const empty = parts.length === 0 && !clause.name;
    changes.push([
      one.getStart(),
      one.getEnd(),
      empty ? "" : importText(clause, parts, one.moduleSpecifier.getText()),
    ]);
  }
  const fresh = [...wanted].map(
    ([from, names]) => `import { ${[...names].join(", ")} } from "${from}";`,
  );
  const place = last ? last.getEnd() : source.statements[0].getStart();
  if (fresh.length > 0)
    changes.push([place, place, last ? `\n${fresh.join("\n")}` : `${fresh.join("\n")}\n\n`]);
  return applied(text, changes);
}

function applied(text, changes) {
  const ordered = [...changes].sort((one, other) => other[0] - one[0] || other[1] - one[1]);
  ordered.forEach(([, end], at) => {
    if (at > 0 && end > ordered[at - 1][0])
      stop(`two changes meet: ${text.slice(ordered[at - 1][0], end)}`);
  });
  return ordered.reduce(
    (now, [start, end, put]) => now.slice(0, start) + put + now.slice(end),
    text,
  );
}

const written = new Map();
for (const name of touched) {
  const changes = (edits.get(name) ?? []).map(({ start, end, text }) => [start, end, text]);
  const cut = applied(sources.get(name).text, changes);
  const text = withImports(name, withoutUnusedTypes(name, cut));
  const source = parsed(name, text);
  if (source.parseDiagnostics.length > 0) stop(`${name} does not parse`);
  const names = new Set((needs.get(name) ?? []).map(({ word }) => word));
  const look = (node) => {
    const holds =
      ts.isVariableDeclaration(node) || ts.isParameter(node) || ts.isFunctionDeclaration(node);
    const own = OBJECTS.some(
      ({ object, files }) => node.name?.text === object && files.includes(name),
    );
    if (holds && names.has(node.name?.text) && !own)
      stop(`${name} has a ${node.name.text} of its own`);
    node.forEachChild(look);
  };
  look(source);
  written.set(name, text);
}

const homes = new Set([...functions, ...objects].map(({ home }) => `${home}.ts`));
for (const name of [...sources.keys()].filter((one) => !homes.has(one))) {
  const source = parsed(name, written.get(name) ?? sources.get(name).text);
  for (const statement of source.statements) {
    const [first, ...others] = ts.isVariableStatement(statement)
      ? statement.declarationList.declarations
      : [statement];
    const value = ts.isFunctionDeclaration(first) ? first : first.initializer;
    if (others.length > 0 || !value?.parameters || !left.has(shape(value))) continue;
    const word = first.name.getText();
    if (STAYS.get(name) !== word) stop(`${name} still holds a copy: ${word}`);
  }
}

for (const [name, text] of written) fs.writeFileSync(name, text);
console.log(touched.join("\n"));
JS
node "$kept/join.cjs" > "$kept/touched"
```

**5. The layout and the held counts**, which fall:

```
git add -N harness
git diff --name-only -z -- 'harness/*.ts' | xargs -0 npx prettier --write --log-level warn
git diff --name-only -z -- 'harness/*.ts' | xargs -0 npx eslint --prune-suppressions
```

**6. `WORKING_AGREEMENT.md`**, below the row of `harness/library/editor_reading.ts`, three rows:

```
| A value as JSON text: compared with another, written with its keys in order, or sent as a body (`isSameJson`, `jsonWithSortedKeys`, `bodyText`). Noun: JSON text | `harness/library/json_text.ts` | Owns no state; imports nothing. |
| The SHA-256 of some bytes or of a file (`digestOf`, `digestOfFile`). Noun: Digest | `harness/library/digests.ts` | Owns no state. |
| A `worker_threads` port as the end a host's link speaks to (`hostEnd`). Noun: Port (of a host) | `harness/library/host_ports.ts` | Owns no state; takes the type `HostPort` from `src/window_host/host_port.ts`. |
```

In the row of `harness/library/step_verdicts.ts`, the registry names the two new classes, which own state. Old: `` `Steps` owns the list of verdicts a gate collects. | `` New: `` `Steps` owns the list of verdicts a gate collects, `CheckCount` the number of its checks that failed, and `CheckList` their words. | ``

### The files

The program changes these, and no other. `transcript_follow.ts`, `editor_edit_any_file.ts` and `editor_open_speed.ts` were changed by hand first.

```
cat > "$kept/expected" <<'FILES'
harness/daemon_requests_rig.ts
harness/file_service_parity/diff_git_failures.ts
harness/file_service_parity/diffs.ts
harness/file_service_parity/listing_workspaces.ts
harness/file_service_parity/listings.ts
harness/file_service_parity/read_checks.ts
harness/file_service_parity/read_refusals.ts
harness/file_service_parity/read_world.ts
harness/file_service_parity/reads.ts
harness/file_service_parity/report.ts
harness/file_service_parity/search_cases.ts
harness/file_service_parity/search_large_bodies.ts
harness/file_service_parity/search_patterns.ts
harness/file_service_parity/search_workspaces.ts
harness/file_service_parity/searches.ts
harness/file_service_parity/service_links.ts
harness/file_service_parity/watch_cases.ts
harness/file_service_parity/watch_changes.ts
harness/file_service_parity/watch_streams.ts
harness/file_service_parity/write_cases.ts
harness/file_service_parity/write_checks.ts
harness/file_service_parity/write_failures.ts
harness/file_service_parity/write_worlds.ts
harness/file_service_parity/writes.ts
harness/flows/electron_deeplink.ts
harness/gates/electron_main/main_import_clean.ts
harness/gates/electron_main/menu_commands_agree.ts
harness/golden_master.ts
harness/measurements/connection_baselines.ts
harness/measurements/editor_colours_seen.ts
harness/measurements/editor_open_frames.ts
harness/pixel/screen_capture.ts
harness/pool_lanes.ts
harness/request_deadlines.ts
harness/request_deadlines_port_scenes.ts
harness/search_worker_pool.ts
harness/search_worker_stall.ts
harness/service_host_thread.ts
harness/shakeout/action_signals.ts
harness/shakeout/attachments_by_reference_live.ts
harness/shakeout/cli_login_signals.ts
harness/shakeout/controls_load_bars.ts
harness/shakeout/controls_mid_session.ts
harness/shakeout/daemon_events_probe.ts
harness/shakeout/daemon_fetch_probe.ts
harness/shakeout/dialogs.ts
harness/shakeout/editor_any_size.ts
harness/shakeout/editor_base_colours.ts
harness/shakeout/editor_bytes.ts
harness/shakeout/editor_centre.ts
harness/shakeout/editor_changes_unsaved.ts
harness/shakeout/editor_chips.ts
harness/shakeout/editor_context_menu.ts
harness/shakeout/editor_context_menu_escape.ts
harness/shakeout/editor_dots.ts
harness/shakeout/editor_drag_chips.ts
harness/shakeout/editor_edit_any_file.ts
harness/shakeout/editor_editing.ts
harness/shakeout/editor_encodings.ts
harness/shakeout/editor_escape_interrupt.ts
harness/shakeout/editor_find_and_close.ts
harness/shakeout/editor_follow.ts
harness/shakeout/editor_follow_per_pane.ts
harness/shakeout/editor_ground.ts
harness/shakeout/editor_highlight.ts
harness/shakeout/editor_highlight_seen.ts
harness/shakeout/editor_inspector.ts
harness/shakeout/editor_inspector_caret_scene.ts
harness/shakeout/editor_keys.ts
harness/shakeout/editor_left_tabs.ts
harness/shakeout/editor_markdown_links.ts
harness/shakeout/editor_one_session_two_panes.ts
harness/shakeout/editor_open_speed.ts
harness/shakeout/editor_quick_open.ts
harness/shakeout/editor_save.ts
harness/shakeout/editor_save_on_send.ts
harness/shakeout/editor_search.ts
harness/shakeout/editor_search_query_scene.ts
harness/shakeout/editor_selection_chips.ts
harness/shakeout/editor_tree.ts
harness/shakeout/editor_tree_find.ts
harness/shakeout/editor_type_digits.ts
harness/shakeout/editor_undo.ts
harness/shakeout/editor_unsaved_per_pane.ts
harness/shakeout/editor_view.ts
harness/shakeout/escape_order.ts
harness/shakeout/fault_signals.ts
harness/shakeout/first_run_footer.ts
harness/shakeout/four_windows_report.ts
harness/shakeout/image_chip_claude.ts
harness/shakeout/invariant_signals.ts
harness/shakeout/key_signals.ts
harness/shakeout/language_bar_line.ts
harness/shakeout/language_lens_bars.ts
harness/shakeout/language_lens_views.ts
harness/shakeout/language_rule_ellipsis.ts
harness/shakeout/left_folds_parent.ts
harness/shakeout/left_folds_workspace.ts
harness/shakeout/lens_signals.ts
harness/shakeout/lifecycle_gates.ts
harness/shakeout/main_free.ts
harness/shakeout/main_signals.ts
harness/shakeout/menu_commands.ts
harness/shakeout/message_refused_order.ts
harness/shakeout/meta_inspector_io_scene.ts
harness/shakeout/narrow_text.ts
harness/shakeout/new_window.ts
harness/shakeout/pane_grid.ts
harness/shakeout/record_open_signals.ts
harness/shakeout/records_keys.ts
harness/shakeout/reply_code_blocks.ts
harness/shakeout/request_rows.ts
harness/shakeout/reveal_keys.ts
harness/shakeout/reveal_timing.ts
harness/shakeout/sent_message_chips.ts
harness/shakeout/session_action_signals.ts
harness/shakeout/session_hunks.ts
harness/shakeout/session_prompt_once_across_restart.ts
harness/shakeout/signin_card.ts
harness/shakeout/signin_load_scene.ts
harness/shakeout/slash_choice_keys.ts
harness/shakeout/tasks_gate.ts
harness/shakeout/think_level.ts
harness/shakeout/trace_files.ts
harness/shakeout/trace_reader.ts
harness/shakeout/transcript_follow.ts
harness/shakeout/transcript_root_kept.ts
harness/shakeout/transcript_spacing.ts
harness/shakeout/turn_attachments_signals.ts
harness/shakeout/type_metrics.ts
harness/shakeout/view_signals.ts
harness/shakeout/window_trace_characterization.ts
harness/shakeout/workspace_files_signals.ts
harness/window_host_connection_reuse.ts
harness/window_host_parsing_and_paths.ts
harness/window_host_requests.ts
FILES
```

### Content assertions

- The program changed the files of the list and no other, and the card changed besides them only the files it names by hand. After step 6, in the same shell:

```
diff <(LC_ALL=C sort "$kept/touched") <(LC_ALL=C sort "$kept/expected")
cat > "$kept/by_hand" <<'FILES'
WORKING_AGREEMENT.md
eslint-suppressions.json
harness/library/daemon_client.ts
harness/library/digests.ts
harness/library/editor_reading.ts
harness/library/host_ports.ts
harness/library/json_text.ts
harness/library/main_process_driving.ts
harness/library/pane_driving.ts
harness/library/scratch_folders.ts
harness/library/scratch_repository.ts
harness/library/step_verdicts.spec.ts
harness/library/step_verdicts.ts
harness/library/trace_reading.ts
harness/library/window_reading.ts
harness/pixel/screenshot_colours.ts
harness/shakeout/multiple_pane_steps.ts
harness/shakeout/turn_ack_after_attach.ts
FILES
diff <(git diff --name-only HEAD | LC_ALL=C sort) <(cat "$kept/expected" "$kept/by_hand" | LC_ALL=C sort -u)
```

- No copy is left. The program stops before it writes when one is; run again, it must stop at the first file, which has no copy to find:

```
sh -c '! node "$1" > /dev/null 2> "$2" && grep -q "harness/golden_master.ts declares no canonical" "$2"' sh "$kept/join.cjs" "$kept/again"
```

- The last boot is found by the library, but for the gates named under "What stays":

```
diff <(git grep -lE '"electron", "logs", "traces"' -- harness/shakeout harness/flows harness/measurements harness/gates harness/pixel) - <<'FILES'
harness/measurements/quit_key_latency.ts
harness/measurements/replay_memory.ts
harness/shakeout/damaged_record.ts
harness/shakeout/editor_open_speed.ts
harness/shakeout/fault_signals.ts
harness/shakeout/invariant_signals.ts
harness/shakeout/late_answer.ts
harness/shakeout/lifecycle_gates.ts
harness/shakeout/long_session_open.ts
FILES
```

### Command exit codes

The gates that open no window ask what they asked, in their order, and pass. In the shell of step 0, one after another, with nothing running beside them, and each command returns 0:

```
npm run build
for gate in $GATES; do npx tsx "harness/$gate.ts" > "$kept/out"; labels < "$kept/out" > "$kept/after"; test -s "$kept/after"; diff "$kept/$(basename "$gate").before" "$kept/after"; done
```

Each of these returns 0:

- `npm run test:harness-library`
- `npm run typecheck`
- `npx tsc -p harness`
- `sh -c 'git diff --name-only -z HEAD -- "harness/*.ts" | xargs -0 npx eslint'`
- `sh -c 'git diff --name-only -z HEAD -- "harness/*.ts" eslint-suppressions.json | xargs -0 npx prettier --check --log-level warn'`
- `sh -c 'git diff --name-only -z HEAD -- "harness/*.ts" | xargs -0 uv run --project . python ../substrate/scripts/strip_comments.py --check'`
- `npm run --silent cycles`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_file_size.py`
- `uv run --project . python scripts/checks/check_private_imports.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`
- `UV_PYTHON=3.14.4 UV_PROJECT_ENVIRONMENT=/tmp/python314 npx tsx harness/run_gates.ts --names file_service_parity`, after the gates above and with nothing running beside it

## observation contract

For the close of the pass, old and new printing the same lines and verdicts:

- the set `electron`, with the pixel gate, which takes in most of the files;
- by name, because they are in no set: `image_chip_claude` (Claude Code logged in), `message_refused_order`, `narrow_text`, `sent_message_chips`, `session_hunks`, `attachments_by_reference_live` (a live model), `connection_baselines` and the flow `electron_deeplink`;
- with the packaged app, `lifecycle_gates`; on the visible desktop, `new_window`.

## rules

- 7: a helper stands in the module that holds its subject. `json_text.ts`, `digests.ts` and `host_ports.ts` are new because no module of the library held theirs.
- 12: `hexColour` exists, and is used; `setEditor` uses `isAnyDrawn`, and `digestOfFile` uses `digestOf`.
- 15: a count of failures and the check that raises it are one class, and so are a step's name and its reading. No gate writes to what they hold.
- 17: the names say what is done or read: `countReturned` for `returned`, `firstVisible` for `visible`. A yes or no reads as one: `isSameJson`.

## done criteria

Every helper that two gates need stands once, and no gate asks, prints or returns anything else than before.

## notes

### Where three of them stand

`hexColour` and `colourDistance` stand in `harness/pixel/screenshot_colours.ts`, and `StepReader` in `harness/shakeout/multiple_pane_steps.ts`. Those modules hold the subject, its type and its function already. A second home in `harness/library/` would hold the same thing twice, or import from a gate.

### What stays

Because the import is about as long as the function:

- `out` of `measure_window.ts` and `quit_key_latency.ts`, one line of 59 characters;
- `waitingLines` of `fanout_and_polls_scene.ts`, `signin_load_scene.ts` and `write_rate_setup.ts`, one line of 86 characters. Each also reads the `net` of its own file, which a shared one would have to be handed at every use.

Because it differs in what it does:

- `flag` of `reveal_keys.ts`, which reads a yes, a no or nothing, where `num` reads a number. Only their types tell them apart, and the program compares without types, so `STAYS` names it;
- `canonicalJson` of `golden_master.ts`, which joins the text by hand for the checksum of a record's frame. The shared function is `jsonWithSortedKeys` beside it;
- `hostEnd` of `request_deadlines_port_scenes.ts`, which also remembers that it was closed;
- `until` of `image_chip_claude.ts`, which cuts its text; `menu` of `narrow_text.ts`, which fails in other words; `paneCount` of `menu_commands.ts`, `findOpen` of `escape_order.ts`, `labelInCode` of `editor_markdown_links.ts`, `connectionsTo` of `drawing_thread_free_pool.ts`, `median` of `search_worker_pool.ts`, and `git` of `topologies_live.ts`.

Of the 41 files that named the traces folder, 28 follow by the program, four by hand, and `renderer_crash_recovery.ts` by card 929. Eight stay, and `editor_open_speed.ts` keeps the folder for one of its two questions:

- `quit_key_latency.ts`, `replay_memory.ts`, `fault_signals.ts`, `late_answer.ts` and `long_session_open.ts` read every boot, or look for a new one;
- `invariant_signals.ts`, `lifecycle_gates.ts` and the first question of `editor_open_speed.ts` answer with nothing where there is no boot yet, and `latestBoot` fails there;
- `damaged_record.ts` reads on without a boot, and fails in other words.

`main_signals.ts`, `pane_signals.ts`, `trace_files.ts` and `two_installs.ts` ask the app for its log folder, or look among folders only, and stay.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] One concept, repeated; direction 25 governs its size.

---
id: 662
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 662 — the watches have their module

## scope

In substrate-ui, what watches workspaces leaves `electron/service_host/files.ts` for the new `electron/service_host/watch.ts`: class `Watcher`, and a new class `Watchers` that takes from `FileService` the table of watches, their settings, their counts and the life of a subscriber. `FileService` holds one `Watchers` and asks it. `files.ts` exports `PING_FRAME` and `WatchFn` again for `harness/file_service_parity.ts`, until card 678.

## prerequisites

- 661 (creates `snapshot.ts` and changes `files.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/files.ts`
- `electron/service_host/snapshot.ts`
- `harness/file_service_parity.ts`, lines 295–360 and 830–1045, which read `stats()` and plant a watch

## signal contract

### Emits

- none — behavior-preserving. `FILES_WATCH_OPENED` and `FILES_WATCH_CLOSED` are reported as before, with the same payloads

### Consumes

- the files under `context_files`

### Invariants

- One `fs.watch` serves every subscriber of a workspace; the last to leave closes it; a link that closes ends its watches.
- `FileService.stats()` returns the same five numbers, and `FileServiceOptions` takes the same eight settings.
- `watch.ts` does not import `files.ts`.

## artifact contract

### Files created

- `electron/service_host/watch.ts`
- `scripts/baselines/entries/electron-hosts-662.json`

### Files modified

- `electron/service_host/files.ts`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/service_host/watch.ts`**, new, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The watches of workspaces: one `fs.watch` for each, shared by everyone who watches it, and the
// text of the event stream each subscriber is sent.
//
// The text is the daemon's, so a page cannot tell the two apart: `ready` once, with the count of
// files in the first walk and whether it stopped at its cap; then the changes, sorted by path, each
// time there are some; and a ping after a silence.
//
// An `fs.watch` event gives a name and not what happened to it, so it only says that a walk is due.
// The walk follows `SETTLE_MS` after the first event of a burst, and every `WATCH_FLOOR_MS` whether
// or not an event came. What a subscriber is sent is the difference between its last walk and the
// new one. A name the walk leaves out starts none.

import * as fs from "node:fs";
import * as path from "node:path";
import { Signal, type SignalPayloads } from "../signals.gen";
import { WRITE_TEMP_PREFIX } from "./daemon_forms";
import {
  WATCH_MAX_FILES,
  snapshotChanges,
  takeSnapshot,
  type Change,
  type Snapshot,
} from "./snapshot";

const WATCH_PING_MS = 15_000;
const WATCH_FLOOR_MS = 500;
const SETTLE_MS = 50;

export const WATCH_HEAD: ReadonlyArray<readonly [string, string]> = [
  ["content-type", "text/event-stream"],
  ["cache-control", "no-cache"],
  ["x-accel-buffering", "no"],
];

export const readyFrame = (files: number, truncated: boolean): string =>
  `event: ready\ndata: ${JSON.stringify({ files, truncated })}\n\n`;
const changesFrame = (changes: Change[]): string => `data: ${JSON.stringify({ changes })}\n\n`;
export const PING_FRAME = ": ping\n\n";

export type WatchReport =
  | { name: Signal.FILES_WATCH_OPENED; payload: SignalPayloads[Signal.FILES_WATCH_OPENED] }
  | { name: Signal.FILES_WATCH_CLOSED; payload: SignalPayloads[Signal.FILES_WATCH_CLOSED] };

export type WatchFn = (
  root: string,
  options: { recursive: true; persistent: false },
  listener: (event: string, name: string | null) => void,
) => fs.FSWatcher;

function ignoredEvent(name: string | null): boolean {
  if (name === null) return false;
  const parts = name.split(path.sep).filter((part) => part !== "");
  if (parts.slice(0, -1).includes(".git")) return true;
  const last = parts[parts.length - 1] ?? "";
  return last.startsWith(WRITE_TEMP_PREFIX);
}

export interface WatchOptions {
  watch?: WatchFn;
  pingMs?: number;
  settleMs?: number;
  floorMs?: number;
  maxFiles?: number;
}

export interface WatchStats {
  watchers: number;
  subscribers: number;
  fsWatchOpened: number;
  fsWatchClosed: number;
  walks: number;
}

export interface Subscriber {
  readonly watcher: Watcher;
  readonly session: string;
  readonly window: number;
  end(why: string): void;
  before: Snapshot;
  sent: number;
  send(text: string): void;
  lastWrite: number;
  ping: NodeJS.Timeout | null;
  closed: boolean;
}

interface WatchSettings {
  watch: WatchFn;
  settleMs: number;
  floorMs: number;
  maxFiles: number;
}

export class Watcher {
  readonly subscribers = new Set<Subscriber>();
  snapshot: Snapshot = new Map();
  truncated = false;
  private fsw: fs.FSWatcher | null = null;
  private timer: NodeJS.Timeout | null = null;
  private floor: NodeJS.Timeout | null = null;
  private walking = false;
  private dirty = false;
  private dead = false;

  constructor(
    readonly root: string,
    private readonly settings: WatchSettings,
    private readonly owner: Watchers,
  ) {}

  async open(): Promise<void> {
    this.fsw = this.settings.watch(
      this.root,
      { recursive: true, persistent: false },
      (_event, name) => {
        if (ignoredEvent(name)) return;
        this.dirty = true;
        this.schedule();
      },
    );
    this.owner.noteOpened();
    this.fsw.on("error", () => this.die("the watch failed"));
    this.walking = true;
    this.dirty = false;
    const first = await takeSnapshot(this.root, this.settings.maxFiles);
    this.owner.noteWalk();
    this.snapshot = first.files;
    this.truncated = first.truncated;
    this.walking = false;
    if (this.dirty) this.schedule();
    if (!this.dead)
      this.floor = setInterval(() => {
        this.dirty = true;
        this.schedule();
      }, this.settings.floorMs);
  }

  private schedule(): void {
    if (this.timer || this.walking || this.dead) return;
    this.timer = setTimeout(() => {
      this.timer = null;
      void this.walk();
    }, this.settings.settleMs);
  }

  private async walk(): Promise<void> {
    if (this.dead || this.walking) return;
    this.walking = true;
    this.dirty = false;
    let next: { files: Snapshot; truncated: boolean };
    try {
      next = await takeSnapshot(this.root, this.settings.maxFiles);
    } catch {
      this.walking = false;
      this.die("the walk failed");
      return;
    }
    this.owner.noteWalk();
    this.walking = false;
    if (this.dead) return;
    this.snapshot = next.files;
    this.truncated = next.truncated;
    for (const sub of [...this.subscribers]) {
      const changes = snapshotChanges(sub.before, next.files);
      sub.before = next.files;
      if (changes.length === 0) continue;
      sub.sent += 1;
      sub.send(changesFrame(changes));
    }
    if (this.dirty) this.schedule();
  }

  private die(why: string): void {
    if (this.dead) return;
    for (const sub of [...this.subscribers]) this.owner.endSubscriber(sub, why);
    this.release();
  }

  release(): void {
    this.dead = true;
    if (this.timer) clearTimeout(this.timer);
    this.timer = null;
    if (this.floor) clearInterval(this.floor);
    this.floor = null;
    if (this.fsw) {
      this.fsw.close();
      this.owner.noteClosed();
    }
    this.fsw = null;
    this.owner.drop(this);
  }
}

export class Watchers {
  private readonly settings: WatchSettings;
  private readonly pingMs: number;
  private readonly watchers = new Map<string, Watcher>();
  private readonly opening = new Map<string, Promise<Watcher>>();
  private fsWatchOpened = 0;
  private fsWatchClosed = 0;
  private walks = 0;

  constructor(
    options: WatchOptions,
    private readonly report: (message: { window: number } & WatchReport) => void,
  ) {
    this.settings = {
      watch: options.watch ?? ((root, opts, listener) => fs.watch(root, opts, listener)),
      settleMs: options.settleMs ?? SETTLE_MS,
      floorMs: options.floorMs ?? WATCH_FLOOR_MS,
      maxFiles: options.maxFiles ?? WATCH_MAX_FILES,
    };
    this.pingMs = options.pingMs ?? WATCH_PING_MS;
  }

  stats(): WatchStats {
    let subscribers = 0;
    for (const watcher of this.watchers.values()) subscribers += watcher.subscribers.size;
    return {
      watchers: this.watchers.size,
      subscribers,
      fsWatchOpened: this.fsWatchOpened,
      fsWatchClosed: this.fsWatchClosed,
      walks: this.walks,
    };
  }

  noteOpened(): void {
    this.fsWatchOpened += 1;
  }

  noteClosed(): void {
    this.fsWatchClosed += 1;
  }

  noteWalk(): void {
    this.walks += 1;
  }

  drop(watcher: Watcher): void {
    if (this.watchers.get(watcher.root) === watcher) this.watchers.delete(watcher.root);
  }

  async watcherFor(real: string): Promise<Watcher> {
    const held = this.watchers.get(real);
    if (held) return held;
    const pending = this.opening.get(real);
    if (pending) return pending;
    const made = (async () => {
      const watcher = new Watcher(real, this.settings, this);
      await watcher.open();
      this.watchers.set(real, watcher);
      return watcher;
    })();
    this.opening.set(real, made);
    try {
      return await made;
    } finally {
      this.opening.delete(real);
    }
  }

  arm(sub: Subscriber): void {
    if (sub.ping) clearTimeout(sub.ping);
    if (sub.closed) return;
    sub.ping = setTimeout(() => {
      sub.ping = null;
      if (sub.closed) return;
      sub.send(PING_FRAME);
    }, this.pingMs);
  }

  endSubscriber(sub: Subscriber, why: string): void {
    sub.end(why);
    this.closeSubscriber(sub);
  }

  closeSubscriber(sub: Subscriber): void {
    if (sub.closed) return;
    sub.closed = true;
    if (sub.ping) clearTimeout(sub.ping);
    sub.ping = null;
    const watcher = sub.watcher;
    watcher.subscribers.delete(sub);
    this.report({
      window: sub.window,
      name: Signal.FILES_WATCH_CLOSED,
      payload: { session_id: sub.session, change_events: sub.sent },
    });
    if (watcher.subscribers.size === 0) watcher.release();
  }
}
```

Where each part comes from: 112–114, 137–141 and 219–223 (the constants and frames); 706–830 (`WatchFn` to `Watcher`); 843–849 (`FileServiceStats`, now `WatchStats`); 927, 929–932 and 937–947 (the settings and `stats`); 959–976 (`watcherFor`); 1169–1197 (`arm`, `endSubscriber`, `closeSubscriber`). What is new is the four methods through which a `Watcher` tells its owner of an open, a close, a walk and its end, where it wrote `FileService`'s fields.

**`electron/service_host/files.ts`**, eleven edits, from the top.

1. The opening text, lines 4–38, from `// Sprint 712 (connection refactor, stage 5): the file service in the service host. The first route` to the `//` before `// Sprint 713: the read group.`, becomes:

```ts
// The service host's file service: what a window host asks for over its link, and its answer.
//
```

2. In the import of `./daemon_forms`, the line `  WRITE_TEMP_PREFIX,` goes.

3. The imports at the end of the block. Old:

```ts
import {
  WATCH_MAX_FILES,
  snapshotChanges,
  takeSnapshot,
  type Change,
  type Snapshot,
} from "./snapshot";
import { daemonAppender, writeInWorkspace, type RecordAppender, type WriteReport } from "./write";

export const WATCH_PING_MS = 15_000;
export const WATCH_FLOOR_MS = 500;
export const SETTLE_MS = 50;
```

New:

```ts
import {
  WATCH_HEAD,
  Watchers,
  readyFrame,
  type Subscriber,
  type WatchOptions,
  type WatchReport,
  type WatchStats,
  type Watcher,
} from "./watch";
import { daemonAppender, writeInWorkspace, type RecordAppender, type WriteReport } from "./write";

export { PING_FRAME, type WatchFn } from "./watch";
```

4. Lines 124–141. Old:

```ts
export type TraceReport =
  | {
      window: number;
      name: Signal.FILES_WATCH_OPENED;
      payload: SignalPayloads[Signal.FILES_WATCH_OPENED];
    }
  | {
      window: number;
      name: Signal.FILES_WATCH_CLOSED;
      payload: SignalPayloads[Signal.FILES_WATCH_CLOSED];
    }
  | ({ window: number } & ReadReport);

export const WATCH_HEAD: ReadonlyArray<readonly [string, string]> = [
  ["content-type", "text/event-stream"],
  ["cache-control", "no-cache"],
  ["x-accel-buffering", "no"],
];
```

New:

```ts
export type TraceReport = { window: number } & (WatchReport | ReadReport);
```

5. Lines 219–224, `readyFrame`, `changesFrame`, `PING_FRAME` and the empty line after them, go.

6. Lines 706–831, from `export type WatchFn = (` to the empty line after class `Watcher`, go.

7. Lines 832–850. Old:

```ts
export interface FileServiceOptions {
  watch?: WatchFn;
  report?: (message: TraceReport) => void;
  pingMs?: number;
  settleMs?: number;
  floorMs?: number;
  maxFiles?: number;
  searchRunner?: SearchRunner;
  appender?: RecordAppender;
}

export interface FileServiceStats {
  watchers: number;
  subscribers: number;
  fsWatchOpened: number;
  fsWatchClosed: number;
  walks: number;
}
```

New:

```ts
export interface FileServiceOptions extends WatchOptions {
  report?: (message: TraceReport) => void;
  searchRunner?: SearchRunner;
  appender?: RecordAppender;
}
```

8. Lines 910–947, the head of the class to the end of `stats`. Old:

```ts
export class FileService {
  readonly watchFn: WatchFn;
  readonly settleMs: number;
  readonly floorMs: number;
  readonly maxFiles: number;
  readonly watchers = new Map<string, Watcher>();
  fsWatchOpened = 0;
  fsWatchClosed = 0;
  walks = 0;
  readonly lineIndexes = new LineIndexes();
  private readonly report: (message: TraceReport) => void;
  private readonly pingMs: number;
  private readonly searchRunner: SearchRunner;
  private readonly appender: RecordAppender;
  private readonly opening = new Map<string, Promise<Watcher>>();

  constructor(options: FileServiceOptions = {}) {
    this.watchFn = options.watch ?? ((root, opts, listener) => fs.watch(root, opts, listener));
    this.report = options.report ?? (() => undefined);
    this.pingMs = options.pingMs ?? WATCH_PING_MS;
    this.floorMs = options.floorMs ?? WATCH_FLOOR_MS;
    this.settleMs = options.settleMs ?? SETTLE_MS;
    this.maxFiles = options.maxFiles ?? WATCH_MAX_FILES;
    this.searchRunner = options.searchRunner ?? searchWorkers.run;
    this.appender = options.appender ?? daemonAppender();
  }

  stats(): FileServiceStats {
    let subscribers = 0;
    for (const watcher of this.watchers.values()) subscribers += watcher.subscribers.size;
    return {
      watchers: this.watchers.size,
      subscribers,
      fsWatchOpened: this.fsWatchOpened,
      fsWatchClosed: this.fsWatchClosed,
      walks: this.walks,
    };
  }
```

New:

```ts
export class FileService {
  readonly lineIndexes = new LineIndexes();
  private readonly report: (message: TraceReport) => void;
  private readonly watchers: Watchers;
  private readonly searchRunner: SearchRunner;
  private readonly appender: RecordAppender;

  constructor(options: FileServiceOptions = {}) {
    this.report = options.report ?? (() => undefined);
    this.watchers = new Watchers(options, this.report);
    this.searchRunner = options.searchRunner ?? searchWorkers.run;
    this.appender = options.appender ?? daemonAppender();
  }

  stats(): WatchStats {
    return this.watchers.stats();
  }
```

9. Lines 959–977, `watcherFor` and the empty line after it, go. `folder` (949–957) and `read` (978) then stand one empty line apart.

10. In `attachHostLink`, three calls. Line 1066, old and new:

```ts
      if (held && held !== "opening") this.closeSubscriber(held);
```

```ts
      if (held && held !== "opening") this.watchers.closeSubscriber(held);
```

Line 1096, old and new:

```ts
        watcher = await this.watcherFor(real);
```

```ts
        watcher = await this.watchers.watcherFor(real);
```

Line 1118, old and new:

```ts
          this.arm(sub);
```

```ts
          this.watchers.arm(sub);
```

11. Lines 1168–1197 go: the empty line after `attachHostLink`, `arm`, `endSubscriber` and `closeSubscriber`. The `}` of `attachHostLink` (1167) is then followed by the `}` of the class.

**`scripts/baselines/entries/electron-hosts-662.json`**, new. `files.ts` is about 854 lines, and the abbreviated name `WatchFn` moves:

```json
{
  "file_size": {
    "substrate-ui/electron/service_host/files.ts": 880
  },
  "names": {
    "substrate-ui/electron/service_host/files.ts": 1,
    "substrate-ui/electron/service_host/watch.ts": 1
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `sh -c '! grep -nE "class Watcher|fs\.watch\(|fsWatch|settleMs|PING_MS|interface Subscriber" electron/service_host/files.ts'`
- `sh -c '! grep -nE "from \"\./files\"" electron/service_host/watch.ts'`
- `sh -c 'test "$(git grep -hE "fs\.watch\(root" -- electron | wc -l)" -eq 1'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/service_host/watch.ts electron/service_host/files.ts` returns 0
- `npx prettier --check electron/service_host/watch.ts electron/service_host/files.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names search_worker_stall` returns 0
- `UV_PROJECT_ENVIRONMENT=/tmp/python314-app uv sync --locked --project ../substrate --python 3.14.4 --extra examples --extra openai-compat` returns 0
- `UV_PYTHON=3.14.4 UV_NO_SYNC=1 UV_PROJECT_ENVIRONMENT=/tmp/python314-app npx tsx harness/run_gates.ts --names file_service_parity` returns 0, in about 90 seconds

## observation contract

None; the card changes no behavior.

## rules

- 11: how a workspace is watched is one decision, and `FileService` calls four methods of it: `watcherFor`, `arm`, `closeSubscriber` and `stats`.
- 15: `Watchers` joins the table, the counts and the settings with the code that keeps them true. A `Watcher` no longer writes another class's fields.
- 20: each timer and each `fs.watch` belongs to a `Watcher`, which ends them in `release`.

## done criteria

Every word about watching stands in `watch.ts`, and the whole parity gate passes, its shared watch, its closed links and its planted deaf watch included.

## notes

The module takes the route's name, as `write.ts` and `listing.ts` do. `Watchers` beside `Watcher` follows `LineIndexes` beside `LineIndex` in the same file.

`Watcher` and `Watchers` name each other, so they stand in one module. That is why this is *Extract Class* and not a plain move: `Watcher` alone in a module would import `files.ts`, which imports it.

An error that comes while the first walk runs ends the watcher before it is in the table, and `watcherFor` then puts it there, as today. The card keeps that.

Five names lose `export` because nothing outside imports them: `WATCH_PING_MS`, `WATCH_FLOOR_MS`, `SETTLE_MS`, `ignoredEvent` and `changesFrame`. `Watcher.die` is private, because only `Watcher` calls it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the entry file follows them.

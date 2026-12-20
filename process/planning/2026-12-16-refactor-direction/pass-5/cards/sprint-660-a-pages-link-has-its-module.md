---
id: 660
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 660 — a page's link has its module

## scope

In substrate-ui, `serveLink`, which answers one port of the window's page, moves from `electron/window_host/main.ts` to the new `electron/window_host/page_link.ts`, with what it holds: the requests a link has in flight, and `heldAtStop`, which ends them all. `main.ts` is left the entry: the port to main, the two tables of links, and what each message of main's does.

## prerequisites

- 652 (creates `operation.ts`)
- 659 (creates `page_messages.ts` and changes `main.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/window_host/main.ts`
- `electron/window_host/page_messages.ts`
- `harness/shakeout/close_and_cancel.ts`, lines 157–177
- `harness/library/planted_host.ts`, which says how a planted fault finds its file
- `eslint-suppressions.json`, the entry of `electron/window_host/main.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Lines 787–991, the body of `serveLink` up to its `close` handler, are the same, byte for byte.
- A link that closes still drops itself from its table, cancels what its close cancels, and tells main of it only when something was cancelled.
- `page_link.ts` does not know the port to main: it hands what it cancelled to its caller.

## artifact contract

### Files created

- `electron/window_host/page_link.ts`

### Files modified

- `electron/window_host/main.ts`
- `harness/shakeout/close_and_cancel.ts`, which names the compiled file of the moved code
- `eslint-suppressions.json`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/window_host/page_link.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// One link of the window's page: the requests and streams the page asks for over a port, carried to
// the daemon, and their answers posted back. A pane has a link, and the window has one of its own.
//
// What the page posts, each with an `id` the answers carry:
//   fetch        one request: `method`, `path`, `headers`, `body`, `timeoutMs` (none for a held
//                request), `raw`, `family` (its route family) and `survives`. Answered by
//                `response`, with `text`, or with `headers` and `bytes` when `raw`; or by `failed`,
//                whose `failure` is `network` or `timeout`.
//   stream       a session's record stream from `since`; `stream_path` is a record's by its folder.
//                Answered by `open`, `envelopes` (those of one read of the socket, in order), then
//                `close` or `error`.
//   events       an event stream by its path, as an `EventSource` opens it, one connection for each
//                post: `open`, `events`, `retry`, `id`, then `ended`. `fatal` is an answer an
//                `EventSource` does not reconnect after.
//   cancel       ends the request or stream of that `id`. Nothing is posted for it.
//   close        the pane is closing: answered by `closed`, with what was cancelled.
//   ping         answered by `pong`.
//
// A request that `survives` can change the daemon's state, so a pane's close leaves it running: a
// pane posts its session's end and closes in one tick, and the daemon must get the end. The close
// of the window's own link, and the host's stop, cancel everything.

import { RequestTimedOutRouteFamily } from "../signals.gen";
import type { HostPort } from "./host_port";
import { Cancelled } from "./operation";
import {
  decodeBody,
  endEvent,
  eventsEnd,
  eventsMessage,
  exactBytes,
  fetchMessage,
  headerPairs,
  requestTarget,
  type EventsMessage,
  type FetchMessage,
} from "./page_messages";
import {
  recordEventsPath,
  sessionEventsPath,
  type DaemonLike,
  type StreamHandle,
} from "./requests";

export const NO_DEADLINE_MS = 2 ** 31 - 1;

const STREAM_OPEN_DEADLINE_MS = 30_000;

export interface HeldRequest {
  id: string;
  family: string;
}
const linkStoppers = new Set<() => HeldRequest[]>();
export function heldAtStop(): HeldRequest[] {
  return [...linkStoppers].flatMap((stop) => stop());
}

interface HeldFetch {
  abort: AbortController;
  family: string;
  survives: boolean;
}

const NETWORK_DETAIL = "Failed to fetch";
```

Then one empty line and `serveLink`, lines 786–999 of `main.ts`, with two changes.

- Its first line, 786. Old:

```ts
function serveLink(port: HostPort, daemon: DaemonLike, onClosed: () => void, isWindow = false) {
```

New:

```ts
export function serveLink(
  port: HostPort,
  daemon: DaemonLike,
  onClosed: (unheard: HeldRequest[]) => void,
  isWindow = false,
) {
```

- Its `close` handler, 992–997. Old:

```ts
  port.on("close", () => {
    onClosed();
    linkStoppers.delete(stopper);
    const items = cancelHeld(isWindow, isWindow ? "the window closed" : "the pane's port closed");
    if (items.length > 0) tellMain({ type: "held_unheard", items });
  });
```

New:

```ts
  port.on("close", () => {
    linkStoppers.delete(stopper);
    onClosed(cancelHeld(isWindow, isWindow ? "the window closed" : "the pane's port closed"));
  });
```

Lines 787–991 between them, and 998–999 after them (`  port.start();` and `}`), do not change:

```
git show d2914853:electron/window_host/main.ts | sed -n '787,991p'
```

**`electron/window_host/main.ts`**. `NO_DEADLINE_MS`, `STREAM_OPEN_DEADLINE_MS`, `HeldRequest`, `linkStoppers`, `heldAtStop`, `HeldFetch`, `NETWORK_DETAIL` and `serveLink` go. `tellUnheard` is new, and the two callbacks take what the link cancelled. The opening text says what the entry is. Nothing else changes. The whole file then reads:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The window host's entry: a utility process, one for each window, that carries the window's
// requests and streams to the daemon and to the service host.
//
// Main forks it when it creates the window and posts it ports on `process.parentPort`: `{ type:
// "pane", pane }` with a pane's, `{ type: "window", window }` with the window's own and `{ type:
// "service_link" }` with the one to the service host. The host posts `ready` when it starts. When a
// port closes with no page left to hear what that cancelled, it posts `held_unheard`. Main posts
// `release` as it ends the host; the host cancels everything it holds and answers `held_at_stop`.

import type { HostPort } from "./host_port";
import { heldAtStop, serveLink, type HeldRequest } from "./page_link";
import { DaemonRequests, type DaemonLike } from "./requests";
import { routedDaemon } from "./routed_daemon";
import { ServiceLink } from "./service_link";

export { movedRequest } from "./moved_routes";
export { NO_DEADLINE_MS } from "./page_link";
export { ServiceLink, routedDaemon, type DaemonLike, type HostPort };

interface ParentPortLike {
  on(event: "message", listener: (ev: { data: unknown; ports: HostPort[] }) => void): unknown;
  postMessage(message: unknown): void;
}

const parentPort = (process as unknown as { parentPort?: ParentPortLike }).parentPort;

const defaultDaemon = new DaemonRequests();
export const serviceLink = new ServiceLink();
const routed: DaemonLike = routedDaemon(defaultDaemon, serviceLink);

const paneLinks = new Map<number, HostPort>();
let windowLink: HostPort | null = null;

function tellMain(message: { type: "held_unheard" | "held_at_stop"; items: HeldRequest[] }): void {
  try {
    parentPort?.postMessage(message);
  } catch {}
}

function tellUnheard(items: HeldRequest[]): void {
  if (items.length > 0) tellMain({ type: "held_unheard", items });
}

export function attachPane(pane: number, port: HostPort, daemon: DaemonLike = routed) {
  const old = paneLinks.get(pane);
  if (old && old !== port) {
    try {
      old.close();
    } catch {}
  }
  paneLinks.set(pane, port);
  serveLink(port, daemon, (unheard) => {
    if (paneLinks.get(pane) === port) paneLinks.delete(pane);
    tellUnheard(unheard);
  });
}

export function attachWindow(port: HostPort, daemon: DaemonLike = routed) {
  const old = windowLink;
  if (old && old !== port) {
    try {
      old.close();
    } catch {}
  }
  windowLink = port;
  serveLink(
    port,
    daemon,
    (unheard) => {
      if (windowLink === port) windowLink = null;
      tellUnheard(unheard);
    },
    true,
  );
}

function onParentMessage(ev: { data: unknown; ports: HostPort[] }): void {
  const m = ev.data as { type?: string; pane?: number; window?: number } | null;
  if (!m) return;
  if (m.type === "release") {
    tellMain({ type: "held_at_stop", items: heldAtStop() });
    return;
  }
  const port = ev.ports[0] as HostPort | undefined;
  if (port === undefined) return;
  if (m.type === "pane" && typeof m.pane === "number") attachPane(m.pane, port);
  else if (m.type === "window" && typeof m.window === "number") attachWindow(port);
  else if (m.type === "service_link") serviceLink.attach(port);
}

if (parentPort) {
  parentPort.on("message", onParentMessage);
  parentPort.postMessage({ type: "ready", pid: process.pid });
}
```

**`harness/shakeout/close_and_cancel.ts`**, two edits in `plantedHost`. Its planted fault edits the compiled file of the moved code.

Line 161. Old:

```ts
    file: "window_host/main.js",
```

New:

```ts
    file: "window_host/page_link.js",
```

Line 167. Old:

```ts
          "plant: the host's cancel of a held request and of a stream are not in dist-main/window_host/main.js exactly once each; the plant needs its edit points updated",
```

New:

```ts
          "plant: the host's cancel of a held request and of a stream are not in dist-main/window_host/page_link.js exactly once each; the plant needs its edit points updated",
```

**`eslint-suppressions.json`**. The last complexity finding moves (the message handler, 23) and two of the three short names (805 and 908, `m`); 1094 stays. The entry of `electron/window_host/main.ts` becomes, with the new entry after it:

```json
  "electron/window_host/main.ts": {
    "id-length": {
      "count": 1
    }
  },
  "electron/window_host/page_link.ts": {
    "complexity": {
      "count": 1
    },
    "id-length": {
      "count": 2
    }
  },
```

Run `npx prettier --write` on the three TypeScript files, and `git add` the new one before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/window_host/main.ts | sed -n "787,991p") <(sed -n "/^  interface OpenStream/,/^  linkStoppers.add/p" electron/window_host/page_link.ts)'`
- `sh -c '! grep -nE "serveLink\(port: HostPort|interface HeldFetch|linkStoppers" electron/window_host/main.ts'`
- `sh -c 'out="$(mktemp -d)"; npx tsc -p electron --outDir "$out" && test "$(grep -c "held\.abort\.abort(" "$out/window_host/page_link.js")" -eq 1 && test "$(grep -c "stream\.handle?\.cancel(why);" "$out/window_host/page_link.js")" -eq 1'`, the two points the planted fault edits

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/window_host/page_link.ts electron/window_host/main.ts harness/shakeout/close_and_cancel.ts` returns 0
- `npx prettier --check electron/window_host/page_link.ts electron/window_host/main.ts harness/shakeout/close_and_cancel.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names request_deadlines,search_worker_stall,pool_lanes` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: how a page's message becomes a request, and what a close cancels, is one decision.
- 14: `tellUnheard` does one thing and is called in two places.
- 18: the link is handed its port, its daemon and the one to tell. It reaches for none of them.

## done criteria

`serveLink` is declared once, in `page_link.ts`; `main.ts` holds the entry alone, in about 100 lines; the gate of deadlines and closes passes.

## notes

The close handler's order changes in one place: the link leaves its table after its requests are cancelled, and not before. Nothing reads the table in between. `cancelHeld` aborts controllers and returns, and an aborted request ends as `cancelled`, for which `answer` posts nothing.

The running app's gates of the same behavior, `close_and_cancel` with its planted fault among them, open windows, and run at the close of the pass.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the planted fault's path and the suppressions follow the code.

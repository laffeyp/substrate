---
id: 659
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 659 — the page's messages have their module

## scope

In substrate-ui, the code that checks what a page posts (`fetchMessage`, `eventsMessage`, `requestTarget`) and that shapes what it is sent (`endEvent`, `eventsEnd`, `headerPairs`, `exactBytes`, `decodeBody`) moves from `electron/window_host/main.ts` to the new `electron/window_host/page_messages.ts`. `main.ts` is then under 500 lines and leaves the size baseline.

## prerequisites

- 658 (changes `main.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/window_host/main.ts`
- `eslint-suppressions.json`, the entry of `electron/window_host/main.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The moved lines are the same, but for `export` before the ten names `main.ts` uses.
- `page_messages.ts` takes values and returns values: it holds no port, no timer and no state.
- `electron/window_host/main.ts` has 500 lines or fewer.

## artifact contract

### Files created

- `electron/window_host/page_messages.ts`
- `scripts/baselines/entries/electron-hosts-659.json`

### Files modified

- `electron/window_host/main.ts`
- `eslint-suppressions.json`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/window_host/page_messages.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The messages between a page and the window host: the check of what a page posts, and the form of
// what it is sent.
//
// A message that fails its check is dropped: one with no route family the vocabulary names, a
// method the daemon does not route, a path that is not a path, a header or an event ID with a
// character HTTP refuses.

import type { IncomingHttpHeaders } from "node:http";
import { RequestTimedOutRouteFamily } from "../signals.gen";
import type { StreamEnd } from "./requests";
```

Then one empty line, and these lines of `main.ts`, in this order:

1. 685–705: `endEvent`, and the empty line after it;
2. 723–746: `decodeBody`, `requestTarget`, `headerPairs`, `exactBytes`, `FETCH_METHODS`, `FAMILIES`, and the empty line after each;
3. 1001–1091: `eventsEnd`, `EventsMessage`, `eventsMessage`, `wellFormedHeaders`, `FetchMessage`, `fetchMessage`.

```
git show d2914853:electron/window_host/main.ts | sed -n '685,705p;723,746p;1001,1091p'
```

Ten of them take `export` at the front of their first line: `function endEvent`, `const decodeBody`, `function requestTarget`, `function headerPairs`, `function exactBytes`, `function eventsEnd`, `interface EventsMessage`, `function eventsMessage`, `interface FetchMessage`, `function fetchMessage`. `FETCH_METHODS`, `FAMILIES` and `wellFormedHeaders` do not. Nothing else in them changes.

**`electron/window_host/main.ts`**, four edits.

1. Lines 685–705 go. `const routed` (683) and `const paneLinks` (706) then stand one empty line apart.
2. Lines 723–746 go. `tellMain` (717–721) and `interface HeldFetch` (747) then stand one empty line apart.
3. Lines 1001–1092 go. `serveLink`, which ends at 999, and `function onParentMessage` (1093) then stand one empty line apart.
4. The imports, as card 658 left them. Old:

```ts
import type { IncomingHttpHeaders } from "node:http";
import { RequestTimedOutRouteFamily } from "../signals.gen";
import type { HostPort } from "./host_port";
import {
  Cancelled,
  DaemonRequests,
  recordEventsPath,
  sessionEventsPath,
  type DaemonLike,
  type StreamEnd,
  type StreamHandle,
} from "./requests";
```

New:

```ts
import { RequestTimedOutRouteFamily } from "../signals.gen";
import type { HostPort } from "./host_port";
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
  Cancelled,
  DaemonRequests,
  recordEventsPath,
  sessionEventsPath,
  type DaemonLike,
  type StreamHandle,
} from "./requests";
```

**`eslint-suppressions.json`**. One of the two complexity findings moves (`fetchMessage`, 20) and two of the five short names (1028 and 1060, `m`). The entry of `electron/window_host/main.ts` becomes, with the new entry after it:

```json
  "electron/window_host/main.ts": {
    "complexity": {
      "count": 1
    },
    "id-length": {
      "count": 3
    }
  },
  "electron/window_host/page_messages.ts": {
    "complexity": {
      "count": 1
    },
    "id-length": {
      "count": 2
    }
  },
```

**`scripts/baselines/entries/electron-hosts-659.json`**, new. `main.ts` is about 442 lines:

```json
{
  "file_size": {
    "substrate-ui/electron/window_host/main.ts": null
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/window_host/main.ts | sed -n "685,705p;723,746p;1001,1091p") <(sed -n "/^export function endEvent/,\$p" electron/window_host/page_messages.ts | sed "s/^export //")'`
- `sh -c 'test "$(grep -c "^export " electron/window_host/page_messages.ts)" -eq 10'`
- `sh -c 'test "$(wc -l < electron/window_host/main.ts)" -lt 500'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/window_host/page_messages.ts electron/window_host/main.ts` returns 0
- `npx prettier --check electron/window_host/page_messages.ts electron/window_host/main.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names request_deadlines` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: what comes from outside is checked once, where it enters, and turned into its type there.
- 18: the checks and the forms touch nothing; the link posts what they return.

## done criteria

Each of the thirteen declarations stands once, in `page_messages.ts`; `main.ts` is under 500 lines; the gate that sends every kind of request passes.

## notes

The module is named for what it holds: `FetchMessage`, `EventsMessage`, and the messages sent back.

The four host gates that drive an event stream in the running app open windows, and run at the close of the pass.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the two baselines follow them.

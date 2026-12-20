---
id: 658
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 658 — the routed daemon has its module

## scope

In substrate-ui, `routedDaemon`, which sends a request to the service host when its route has moved and to the daemon when it has not or when the service host does not answer, moves from `electron/window_host/main.ts` to the new `electron/window_host/routed_daemon.ts`, with the four functions it calls. The part of `main.ts`'s opening text that describes it goes with it. `main.ts` exports the function again for two harness files, until card 677.

## prerequisites

- 651 (creates `sse_parser.ts`)
- 652 (creates `operation.ts`)
- 655, 656, 657 (create what the module imports, and change `main.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/window_host/main.ts`
- `electron/window_host/service_link.ts`
- `electron/window_host/moved_routes.ts`
- `eslint-suppressions.json`, the entry of `electron/window_host/main.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The 254 moved lines are the same, byte for byte.
- `routed_daemon.ts` exports `routedDaemon` and nothing else.

## artifact contract

### Files created

- `electron/window_host/routed_daemon.ts`
- `scripts/baselines/entries/electron-hosts-658.json`

### Files modified

- `electron/window_host/main.ts`
- `eslint-suppressions.json`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/window_host/routed_daemon.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The daemon as the window host's links see it: a request whose route has moved goes to the service
// host, and every other goes to the daemon.
//
// The daemon keeps the table of sessions, so a moved request first reads the session's workspace
// from the daemon's manifest, then asks the service host over its link: `{ op: "watch", id,
// session, root }` for a stream, `{ op: "read", id, route, session, root, query, body? }` for a
// request, `{ op: "cancel", id }` to end either. A watch answers `open`, `bytes` and `end`; its
// bytes are parsed as the daemon's stream is, so the page's handlers are called the same way. A
// read answers `{ ev: "answer", status, statusText, headers, bytes }`.
//
// Whatever the service host does not answer (`refused`, a manifest that names no absolute folder, a
// link that closed under a read) goes to the daemon whole, with what is left of the request's
// deadline. With no link yet, a request waits for one under its deadline. A link that closes under
// a stream ends the stream as a cut socket does, and the page reconnects.

import type { IncomingHttpHeaders } from "node:http";
import type { ReadRoute } from "../service_host/files";
import { movedRequest, movedStreamSession } from "./moved_routes";
import { Cancelled } from "./operation";
import type {
  DaemonLike,
  RequestResult,
  RequestSpec,
  StreamEnd,
  StreamHandle,
  StreamSpec,
} from "./requests";
import type { ServiceLink, ServiceMessage } from "./service_link";
import { SseParser } from "./sse_parser";
```

Then one empty line, and lines 426–679 of `main.ts`, unchanged: from `function workspaceFromManifest(` to the `}` that closes `export function routedDaemon`.

```
git show d2914853:electron/window_host/main.ts | sed -n '426,679p'
```

**`electron/window_host/main.ts`**, three edits.

1. Lines 426–680 go: the same functions and the empty line after them. `STREAM_OPEN_DEADLINE_MS` (201) and `const defaultDaemon` (681) then stand one empty line apart.
2. Lines 106–160 of the opening text go: from `// Sprint 712 (stage 5): the window host's link to the service host. Main makes one` to the `//` before `// Complexity (sprint 711)`.
3. The imports, as card 657 left them. Old:

```ts
import type { IncomingHttpHeaders } from "node:http";
import { RequestTimedOutRouteFamily } from "../signals.gen";
import type { ReadRoute } from "../service_host/files";
import type { HostPort } from "./host_port";
import { movedRequest, movedStreamSession } from "./moved_routes";
import {
  Cancelled,
  DaemonRequests,
  SseParser,
  recordEventsPath,
  sessionEventsPath,
  type DaemonLike,
  type RequestResult,
  type RequestSpec,
  type StreamEnd,
  type StreamHandle,
  type StreamSpec,
} from "./requests";
import { ServiceLink, type ServiceMessage } from "./service_link";

export { ServiceLink, movedRequest, type DaemonLike, type HostPort };
```

New:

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
import { routedDaemon } from "./routed_daemon";
import { ServiceLink } from "./service_link";

export { movedRequest } from "./moved_routes";
export { ServiceLink, routedDaemon, type DaemonLike, type HostPort };
```

**`eslint-suppressions.json`**. Three of the eight short names of `main.ts` move (490, 547 and 622, `m`). In the entry of `electron/window_host/main.ts`, the count under `id-length` changes from `8` to `5`. Before the entry of `electron/window_host/service_link.ts`, add:

```json
  "electron/window_host/routed_daemon.ts": {
    "id-length": {
      "count": 3
    }
  },
```

**`scripts/baselines/entries/electron-hosts-658.json`**, new. `main.ts` is about 569 lines:

```json
{
  "file_size": {
    "substrate-ui/electron/window_host/main.ts": 585
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/window_host/main.ts | sed -n "426,679p") <(sed -n "/^function workspaceFromManifest/,\$p" electron/window_host/routed_daemon.ts)'`
- `sh -c '! grep -nE "function (workspaceFromManifest|openMovedStream|answerResult|movedRead|routedDaemon)|Sprint 71[2-7]" electron/window_host/main.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/window_host/routed_daemon.ts electron/window_host/main.ts` returns 0
- `npx prettier --check electron/window_host/routed_daemon.ts electron/window_host/main.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names search_worker_stall,request_deadlines` returns 0
- `UV_PROJECT_ENVIRONMENT=/tmp/python314-app uv sync --locked --project ../substrate --python 3.14.4 --extra examples --extra openai-compat` returns 0
- `UV_PYTHON=3.14.4 UV_NO_SYNC=1 UV_PROJECT_ENVIRONMENT=/tmp/python314-app npx tsx harness/run_gates.ts --names file_service_parity` returns 0, in about 90 seconds

## observation contract

None; the card changes no behavior.

## rules

- 11: who answers a request is one decision, behind the same two methods the daemon has.
- 13: this is an Adapter: two answerers behind the one interface `DaemonLike`.

## done criteria

`routedDaemon` is declared once, in `routed_daemon.ts`, and every row of the parity gate gives the daemon's answer.

## notes

The module takes the function's name. The whole parity gate runs here and not one group of it, because the watch, the reads and the saves each cross this code.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the two baselines follow them.

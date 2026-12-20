---
id: 654
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 654 — the port a host speaks over has its module

## scope

In substrate-ui, interface `HostPort` moves from `electron/window_host/main.ts` to the new `electron/window_host/host_port.ts`, unchanged. The link to the service host (card 655) and the page's link (card 660) both take a port, and neither can import the entry that imports them. `main.ts` exports the type again for three harness files, until card 677.

## prerequisites

- none

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/window_host/main.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The seven moved lines are the same, byte for byte.
- `host_port.ts` imports nothing.

## artifact contract

### Files created

- `electron/window_host/host_port.ts`

### Files modified

- `electron/window_host/main.ts`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/window_host/host_port.ts`**, new, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The end of a message channel as a host uses it: Electron's `MessagePortMain` has this shape, and
// so does a `MessageChannel` end behind a small adapter.

export interface HostPort {
  on(event: "message", listener: (ev: { data: unknown }) => void): unknown;
  on(event: "close", listener: () => void): unknown;
  postMessage(message: unknown): void;
  start(): void;
  close(): void;
}
```

**`electron/window_host/main.ts`**, lines 166–190. Old:

```ts
import type { IncomingHttpHeaders } from "node:http";
import { RequestTimedOutRouteFamily } from "../signals.gen";
import type { ReadRoute } from "../service_host/files";
import {
  Cancelled,
  DaemonRequests,
  SseParser,
  recordEventsPath,
  sessionEventsPath,
  type RequestResult,
  type RequestSpec,
  type StreamEnd,
  type StreamHandle,
  type StreamSpec,
} from "./requests";

export interface HostPort {
  on(event: "message", listener: (ev: { data: unknown }) => void): unknown;
  on(event: "close", listener: () => void): unknown;
  postMessage(message: unknown): void;
  start(): void;
  close(): void;
}

interface ParentPortLike {
```

New:

```ts
import type { IncomingHttpHeaders } from "node:http";
import { RequestTimedOutRouteFamily } from "../signals.gen";
import type { ReadRoute } from "../service_host/files";
import type { HostPort } from "./host_port";
import {
  Cancelled,
  DaemonRequests,
  SseParser,
  recordEventsPath,
  sessionEventsPath,
  type RequestResult,
  type RequestSpec,
  type StreamEnd,
  type StreamHandle,
  type StreamSpec,
} from "./requests";

export { type HostPort };

interface ParentPortLike {
```

Run `npx prettier --write` on the two files, and `git add` the new one before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/window_host/main.ts | sed -n "182,188p") <(sed -n "/^export interface HostPort/,\$p" electron/window_host/host_port.ts)'`
- `sh -c '! grep -n "interface HostPort" electron/window_host/main.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/window_host/host_port.ts electron/window_host/main.ts` returns 0
- `npx prettier --check electron/window_host/host_port.ts electron/window_host/main.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names request_deadlines,search_worker_stall` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 9 and 11: the entry imports its parts and no part imports the entry.

## done criteria

`HostPort` is declared once, in `host_port.ts`, and the two gates that speak over a port pass.

## notes

`electron/service_host/files.ts` declares `LinkPort` with the same five members. It is the service host's own end of a channel; the two processes' types change apart, so they are not joined here (rule 12). The deck records it.

The size baseline of `main.ts` stays at 1110: the file falls by five lines, inside the check's 50.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

---
id: 651
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 651 — the event-stream parser has its module

## scope

In substrate-ui, `SseEvent` and `SseParser` move from `electron/window_host/requests.ts` to the new `electron/window_host/sse_parser.ts`, unchanged. `requests.ts` imports them and exports them again for the two harness files that take them from it, until cards 673, 676 and 677.

## prerequisites

- none

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/window_host/requests.ts`
- `scripts/baselines/entries.py`, which says what an entry file holds

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The 59 moved lines are the same, byte for byte.
- `requests.ts` still exports `SseParser` and `SseEvent`, and each is declared once.
- `sse_parser.ts` imports nothing.

## artifact contract

### Files created

- `electron/window_host/sse_parser.ts`
- `scripts/baselines/entries/electron-hosts-651.json`

### Files modified

- `electron/window_host/requests.ts`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/window_host/sse_parser.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// Reads the bytes of a Server-Sent-Events body, in pieces of any size, as the events an
// `EventSource` would give.
```

Then one empty line, and lines 139–197 of `requests.ts`, unchanged: from `export interface SseEvent {` to the `}` that closes `export class SseParser`. This prints them:

```
git show d2914853:electron/window_host/requests.ts | sed -n '139,197p'
```

**`electron/window_host/requests.ts`**, two edits.

1. Lines 139–198 go: the same two declarations and the empty line after them. `export interface DaemonRequestsOptions` (132–137) and `const reasonText` (199) then stand one empty line apart.

2. Lines 43–46. Old:

```ts
import * as os from "node:os";
import * as path from "node:path";

export const REQUEST_SOCKET_COUNT = 16;
```

New:

```ts
import * as os from "node:os";
import * as path from "node:path";
import { SseParser, type SseEvent } from "./sse_parser";

export { SseParser, type SseEvent };

export const REQUEST_SOCKET_COUNT = 16;
```

**`scripts/baselines/entries/electron-hosts-651.json`**, new. `requests.ts` falls from 663 lines to about 606, and the size check refuses a baseline more than 50 too high:

```json
{
  "file_size": {
    "substrate-ui/electron/window_host/requests.ts": 625
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks, because `check_file_size.py` reads tracked files only.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/window_host/requests.ts | sed -n "139,197p") <(sed -n "/^export interface SseEvent/,\$p" electron/window_host/sse_parser.ts)'`
- `sh -c '! grep -nE "class SseParser|interface SseEvent" electron/window_host/requests.ts'`
- `sh -c '! grep -n "^import" electron/window_host/sse_parser.ts'`

### Command exit codes

- `npm run --silent typecheck` returns 0
- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/window_host/sse_parser.ts electron/window_host/requests.ts` returns 0
- `npx prettier --check electron/window_host/sse_parser.ts electron/window_host/requests.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names window_host_parsing_and_paths,window_host_requests,request_deadlines` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: how an event stream is read is one decision, and its interface is `push` and `lastEventId`.
- 12: the parser is the one that stood in `requests.ts`; no second one is written.

## done criteria

The parser is declared once, in a module of its own, and the three gates that read event streams pass.

## notes

The name is the class's. The window host's other stream, the moved watch, uses the same parser: card 658 imports it from here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the entry file follows them.

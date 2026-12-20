---
id: 652
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 652 — a request's deadline and cancel have their module

## scope

In substrate-ui, class `Operation`, which holds one request's deadline and its cancel, moves from `electron/window_host/requests.ts` to the new `electron/window_host/operation.ts`, with the two errors it aborts with (`DeadlineExceeded`, `Cancelled`), the type it ends as (`Ended`) and `reasonText`. `requests.ts` exports the two errors again for the harness and the window host's `main.ts`: `DeadlineExceeded` until card 675, `Cancelled` until card 677.

## prerequisites

- 651 (changes `requests.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/window_host/requests.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The moved lines are the same, but for `export` before `class Operation`.
- There is one class `Cancelled` and one `DeadlineExceeded`: `instanceof` holds across the modules.
- `operation.ts` imports nothing.

## artifact contract

### Files created

- `electron/window_host/operation.ts`
- `scripts/baselines/entries/electron-hosts-652.json`

### Files modified

- `electron/window_host/requests.ts`

### Edits

Line numbers are those of the file at `d2914853`; card 651 changed none of the lines quoted here but the import block.

**`electron/window_host/operation.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// One request's deadline and cancel: an abort signal, and the typed end it gives.
//
// A deadline is an `AbortController` aborted from a timer, because Node's `timeout` option only
// adds an event and aborts nothing. A deadline and a cancel are told apart by `error.cause`, which
// Node sets to the abort's reason.
```

Then, each after one empty line and in this order, from `requests.ts`:

1. lines 55–60, `export class DeadlineExceeded`, unchanged;
2. lines 62–67, `export class Cancelled`, unchanged;
3. lines 80–83, `export type Ended`, unchanged;
4. lines 199–200, `const reasonText`, unchanged;
5. lines 202–251, `class Operation`, with its first line `export class Operation {`.

This prints all five, with the empty lines between them:

```
git show d2914853:electron/window_host/requests.ts | sed -n '55,68p;80,84p;199,251p'
```

**`electron/window_host/requests.ts`**, four edits.

1. Lines 55–68 go: the two error classes and the empty line after each. `CONNECT_RETRY_BOUND_MS` (53) and `daemonSocketPath` (69) then stand one empty line apart.
2. Lines 80–84 go: `Ended` and the empty line after it.
3. Lines 199–252 go: `reasonText`, `Operation` and the empty line after each.
4. The imports, as card 651 left them. Old:

```ts
import * as path from "node:path";
import { SseParser, type SseEvent } from "./sse_parser";

export { SseParser, type SseEvent };
```

New:

```ts
import * as path from "node:path";
import { Cancelled, Operation, type Ended } from "./operation";
import { SseParser, type SseEvent } from "./sse_parser";

export { DeadlineExceeded } from "./operation";
export { Cancelled, SseParser, type SseEvent };
```

**`scripts/baselines/entries/electron-hosts-652.json`**, new. `requests.ts` is about 535 lines:

```json
{
  "file_size": {
    "substrate-ui/electron/window_host/requests.ts": 550
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/window_host/requests.ts | sed -n "55,68p;80,84p;199,251p" | sed "s/^class Operation/export class Operation/") <(sed -n "/^export class DeadlineExceeded/,\$p" electron/window_host/operation.ts)'`
- `sh -c '! grep -nE "class (Operation|Cancelled|DeadlineExceeded)|reasonText" electron/window_host/requests.ts'`
- `sh -c '! grep -n "^import" electron/window_host/operation.ts'`

### Command exit codes

- `npm run --silent typecheck` returns 0
- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/window_host/operation.ts electron/window_host/requests.ts` returns 0
- `npx prettier --check electron/window_host/operation.ts electron/window_host/requests.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names window_host_requests,window_host_connection_reuse,pool_lanes,request_deadlines` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: how a request ends by its deadline or by a cancel is one decision.
- 15: the class joins the timer, the abort and the caller's signal with the code that lets them go.
- 19: `typed` is the one place an abort's reason becomes a result.

## done criteria

`Operation` and its two errors are declared once, in `operation.ts`, and the gates of deadlines and cancels pass.

## notes

The module takes the class's name. The two errors keep their names: the harness and the window host read them, and the standard's suffix `Error` (N818) is a code of ruff, which reads Python.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the entry file follows them.

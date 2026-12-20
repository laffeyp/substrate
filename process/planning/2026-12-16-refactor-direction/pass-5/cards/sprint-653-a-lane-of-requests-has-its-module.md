---
id: 653
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 653 — a lane of requests has its module

## scope

In substrate-ui, class `Lane`, which admits requests to one agent's sockets and counts them, moves from `electron/window_host/requests.ts` to the new `electron/window_host/lane.ts`, with `LaneStats`, `percentile` and `socketsHeld`. `requests.ts` is then under 500 lines and leaves the size baseline.

## prerequisites

- 652 (changes `requests.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/window_host/requests.ts`
- `eslint-suppressions.json`, the entry of `electron/window_host/requests.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The moved lines are the same, but for `export` before `class Lane`.
- `lane.ts` imports `node:http` and nothing else.
- `electron/window_host/requests.ts` has 500 lines or fewer.

## artifact contract

### Files created

- `electron/window_host/lane.ts`
- `scripts/baselines/entries/electron-hosts-653.json`

### Files modified

- `electron/window_host/requests.ts`
- `eslint-suppressions.json`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/window_host/lane.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// A lane of requests to the daemon: one keep-alive agent, the requests admitted to it and waiting
// for it, and the numbers of both.
//
// The queue is the lane's and not the agent's, because Node does not end a request queued in an
// agent when it is aborted: it emits the abort's error only once the agent hands it a socket.

import * as http from "node:http";
```

Then, each after one empty line and in this order, from `requests.ts`:

1. lines 253–260, `export interface LaneStats`, unchanged;
2. lines 273–276, `const percentile`, unchanged;
3. lines 278–282, `const socketsHeld`, unchanged;
4. lines 284–332, `class Lane`, with its first line `export class Lane {`.

This prints all four, with the empty lines between them:

```
git show d2914853:electron/window_host/requests.ts | sed -n '253,261p;273,332p'
```

**`electron/window_host/requests.ts`**, three edits.

1. Lines 253–261 go: `LaneStats` and the empty line after it. `export interface PoolStats` (262–271) stays.
2. Lines 273–333 go: `percentile`, `socketsHeld`, `Lane` and the empty line after each. `PoolStats` and `export class DaemonRequests` then stand one empty line apart.
3. The imports. Old:

```ts
import * as path from "node:path";
import { Cancelled, Operation, type Ended } from "./operation";
```

New:

```ts
import * as path from "node:path";
import { Lane, type LaneStats } from "./lane";
import { Cancelled, Operation, type Ended } from "./operation";
```

**`eslint-suppressions.json`**. Three of the four short names of `requests.ts` move with their lines (280 `n`, 318 `a` and `b`). Old:

```json
  "electron/window_host/requests.ts": {
    "id-length": {
      "count": 4
    }
  },
```

New:

```json
  "electron/window_host/lane.ts": {
    "id-length": {
      "count": 3
    }
  },
  "electron/window_host/requests.ts": {
    "id-length": {
      "count": 1
    }
  },
```

The entry of `electron/window_host/main.ts` stands just above and does not change.

**`scripts/baselines/entries/electron-hosts-653.json`**, new. `requests.ts` is about 466 lines:

```json
{
  "file_size": {
    "substrate-ui/electron/window_host/requests.ts": null
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/window_host/requests.ts | sed -n "253,261p;273,332p" | sed "s/^class Lane/export class Lane/") <(sed -n "/^export interface LaneStats/,\$p" electron/window_host/lane.ts)'`
- `sh -c '! grep -nE "class Lane|interface LaneStats|const (percentile|socketsHeld)" electron/window_host/requests.ts'`
- `sh -c 'test "$(wc -l < electron/window_host/requests.ts)" -lt 500'`

### Command exit codes

- `npm run --silent typecheck` returns 0
- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/window_host/lane.ts electron/window_host/requests.ts` returns 0
- `npx prettier --check electron/window_host/lane.ts electron/window_host/requests.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names pool_lanes,window_host_requests,window_host_connection_reuse` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: how many requests run at once, and in what order the rest wait, is one decision.
- 15: the class joins the agent, the queue and the counts with the code that keeps them true.

## done criteria

`Lane` is declared once, in `lane.ts`; `requests.ts` is under 500 lines; the lane gate passes.

## notes

The module takes the class's name. `DaemonRequests` still reads `lane.waiting` and `lane.inFlight`, as it did; the move changes no body.

The suppressions follow the code, as `scripts/check_dead_code.py` says of every baseline: "a card that moves a finding carries its entry to the new path in the same change."

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the two baselines follow them.

---
id: 655
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 655 — the link to the service host has its module

## scope

In substrate-ui, class `ServiceLink`, the window host's end of its link to the service host, moves from `electron/window_host/main.ts` to the new `electron/window_host/service_link.ts` with the type of the messages it hands on, `ServiceMessage`. `main.ts` exports the class again for two harness files, until card 677.

## prerequisites

- 654 (creates `host_port.ts` and changes `main.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/window_host/main.ts`
- `electron/window_host/host_port.ts`
- `eslint-suppressions.json`, the entry of `electron/window_host/main.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The moved lines are the same, but for `export` before `interface ServiceMessage`.
- `service_link.ts` imports the type `HostPort` and nothing else.

## artifact contract

### Files created

- `electron/window_host/service_link.ts`
- `scripts/baselines/entries/electron-hosts-655.json`

### Files modified

- `electron/window_host/main.ts`
- `eslint-suppressions.json`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/window_host/service_link.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The window host's end of its link to the service host: one port, the listener of each id on it,
// and those who wait for the port to come.
//
// Main posts the port, and posts another when the service host is replaced. When a port closes,
// every listener is told `link_closed` and forgotten.

import type { HostPort } from "./host_port";
```

Then, each after one empty line, from `main.ts`:

1. lines 342–350, `interface ServiceMessage`, with its first line `export interface ServiceMessage {`;
2. lines 352–424, `export class ServiceLink`, unchanged.

```
git show d2914853:electron/window_host/main.ts | sed -n '342,424p'
```

**`electron/window_host/main.ts`**, two edits.

1. Lines 342–425 go: both declarations and the empty line after each. `movedStreamSession` (322–340) and `workspaceFromManifest` (426) then stand one empty line apart.
2. The end of the import block, as card 654 left it. Old:

```ts
} from "./requests";

export { type HostPort };
```

New:

```ts
} from "./requests";
import { ServiceLink, type ServiceMessage } from "./service_link";

export { ServiceLink, type HostPort };
```

**`eslint-suppressions.json`**. One of the nine short names moves (372 `m`). Old:

```json
  "electron/window_host/main.ts": {
    "complexity": {
      "count": 2
    },
    "id-length": {
      "count": 9
    }
  },
```

New:

```json
  "electron/window_host/main.ts": {
    "complexity": {
      "count": 2
    },
    "id-length": {
      "count": 8
    }
  },
```

and, after the entry of `electron/window_host/requests.ts`:

```json
  "electron/window_host/service_link.ts": {
    "id-length": {
      "count": 1
    }
  },
```

**`scripts/baselines/entries/electron-hosts-655.json`**, new. `main.ts` is about 1,022 lines:

```json
{
  "file_size": {
    "substrate-ui/electron/window_host/main.ts": 1040
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/window_host/main.ts | sed -n "342,424p" | sed "s/^interface ServiceMessage/export interface ServiceMessage/") <(sed -n "/^export interface ServiceMessage/,\$p" electron/window_host/service_link.ts)'`
- `sh -c '! grep -nE "class ServiceLink|interface ServiceMessage" electron/window_host/main.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/window_host/service_link.ts electron/window_host/main.ts` returns 0
- `npx prettier --check electron/window_host/service_link.ts electron/window_host/main.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names search_worker_stall,request_deadlines` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: how an answer finds the one who asked, and what happens when the link closes, is one decision.
- 15: the class joins the port, the listeners and the waiters with the code that empties them.

## done criteria

`ServiceLink` is declared once, in `service_link.ts`, and the search gate, which runs over it, passes.

## notes

The module takes the class's name. The harness has a `ServiceMessage` of its own in `service_host_thread.ts`; it is the test's, and does not change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the two baselines follow them.

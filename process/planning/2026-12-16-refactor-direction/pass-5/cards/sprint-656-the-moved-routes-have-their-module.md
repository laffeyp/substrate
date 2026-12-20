---
id: 656
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 656 — the moved routes have their module

## scope

In substrate-ui, the two tables of the routes the service host answers, `MOVED_STREAMS` and `MOVED_REQUESTS`, and the functions that match a request against them move from `electron/window_host/main.ts` to the new `electron/window_host/moved_routes.ts`, unchanged. `main.ts` exports `movedRequest` again for `harness/file_service_parity.ts`, until card 677.

## prerequisites

- 655 (changes `main.ts`)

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

- The 138 moved lines are the same, byte for byte.
- `moved_routes.ts` imports one type, `ReadRoute`, and touches nothing outside: it takes a method, a target and a body and returns values.

## artifact contract

### Files created

- `electron/window_host/moved_routes.ts`
- `scripts/baselines/entries/electron-hosts-656.json`

### Files modified

- `electron/window_host/main.ts`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/window_host/moved_routes.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The routes the service host answers in the daemon's place, and how a request is matched to one.
//
// A request that matches no row is the daemon's. So is one whose path holds a percent escape, and
// one whose body was sent as bytes, because the link to the service host carries a body as a
// string.

import type { ReadRoute } from "../service_host/files";
```

Then one empty line, and lines 203–340 of `main.ts`, unchanged: from `export interface MovedRoute {` to the `}` that closes `export function movedStreamSession`.

```
git show d2914853:electron/window_host/main.ts | sed -n '203,340p'
```

**`electron/window_host/main.ts`**, two edits.

1. Lines 203–341 go: the same declarations and the empty line after them. `STREAM_OPEN_DEADLINE_MS` (201) and `workspaceFromManifest` (426) then stand one empty line apart.
2. The imports, as card 655 left them. Old:

```ts
import type { HostPort } from "./host_port";
import {
  Cancelled,
```

New:

```ts
import type { HostPort } from "./host_port";
import { movedRequest, movedStreamSession } from "./moved_routes";
import {
  Cancelled,
```

Old:

```ts
export { ServiceLink, type HostPort };
```

New:

```ts
export { ServiceLink, movedRequest, type HostPort };
```

**`scripts/baselines/entries/electron-hosts-656.json`**, new. `main.ts` is about 884 lines:

```json
{
  "file_size": {
    "substrate-ui/electron/window_host/main.ts": 905
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/window_host/main.ts | sed -n "203,340p") <(sed -n "/^export interface MovedRoute /,\$p" electron/window_host/moved_routes.ts)'`
- `sh -c '! grep -nE "const (MOVED_STREAMS|MOVED_REQUESTS)|function (movedRequest|movedRow|takesVerb|plainTarget|movedWithBody|movedStreamSession)" electron/window_host/main.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/window_host/moved_routes.ts electron/window_host/main.ts` returns 0
- `npx prettier --check electron/window_host/moved_routes.ts electron/window_host/main.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names search_worker_stall` returns 0
- `UV_PROJECT_ENVIRONMENT=/tmp/python314-app uv sync --locked --project ../substrate --python 3.14.4 --extra examples --extra openai-compat` returns 0
- `UV_PYTHON=3.14.4 UV_NO_SYNC=1 UV_PROJECT_ENVIRONMENT=/tmp/python314-app FILE_PARITY_ONLY=write npx tsx harness/run_gates.ts --names file_service_parity` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: which routes have moved is one decision, kept in two tables.
- 18: the module decides from values and touches neither link nor daemon.

## done criteria

Each table is declared once, in `moved_routes.ts`, and the parity gate's write group, which tests `movedRequest` row by row, passes.

## notes

The module is named after the pieces: `MovedRoute`, `MOVED_STREAMS`, `MOVED_REQUESTS`.

The opening text of `main.ts` still names both tables after this card, at lines 108 and 118. Card 658 takes that text out.

Since `c8944615` the parity gate starts the daemon in the app's own environment. Its comparisons with Python run in `../substrate`, in the environment `UV_PROJECT_ENVIRONMENT` names; the `uv sync` line makes that one, outside both repositories, and `UV_NO_SYNC=1` keeps each `uv run` from making it again. The runbook's form of the command, without the two, exits 0 as well.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the entry file follows them.

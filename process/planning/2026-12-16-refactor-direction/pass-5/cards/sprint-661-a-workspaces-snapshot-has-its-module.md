---
id: 661
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 661 — a workspace's snapshot has its module

## scope

In substrate-ui, `takeSnapshot`, which walks a workspace, and `snapshotChanges`, which compares two walks, move from `electron/service_host/files.ts` to the new `electron/service_host/snapshot.ts`, with `sortEntries`, the types `Snapshot` and `Change`, and the cap `WATCH_MAX_FILES`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/files.ts`
- `eslint-suppressions.json`, the entry of `electron/service_host/files.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The moved lines are the same, byte for byte.
- `snapshot.ts` imports `daemon_forms.ts` and Node, and no other module of the service host.

## artifact contract

### Files created

- `electron/service_host/snapshot.ts`
- `scripts/baselines/entries/electron-hosts-661.json`

### Files modified

- `electron/service_host/files.ts`
- `eslint-suppressions.json`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/service_host/snapshot.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// A workspace's files at one moment, each with the time and size it had, and the changes between
// two such moments.
//
// The walk is the daemon's: names in code-point order, a link listed as a file and not followed,
// `.git` folders and a save's temporary files left out, and a stop at `WATCH_MAX_FILES`.

import type * as fs from "node:fs";
import { lstat, readdir, stat } from "node:fs/promises";
import * as path from "node:path";
import { WRITE_TEMP_PREFIX, byCodePoint } from "./daemon_forms";

export const WATCH_MAX_FILES = 20_000;
```

The last of these is line 111 of `files.ts`. Then one empty line, and lines 143–217 of `files.ts`, unchanged: `Snapshot`, `sortEntries`, `takeSnapshot`, `Change` and `snapshotChanges`.

```
git show d2914853:electron/service_host/files.ts | sed -n '143,217p'
```

**`electron/service_host/files.ts`**, four edits.

1. Line 111, `export const WATCH_MAX_FILES = 20_000;`, goes.
2. Lines 143–218 go: the five declarations and the empty line after each. `WATCH_HEAD` (137–141) and `readyFrame` (219) then stand one empty line apart.
3. Lines 83–91. Old:

```ts
import {
  lstat,
  open as openFile,
  readdir,
  readFile,
  realpath,
  stat,
  type FileHandle,
} from "node:fs/promises";
```

New:

```ts
import { open as openFile, readFile, realpath, stat, type FileHandle } from "node:fs/promises";
```

4. Lines 94–109. The name `byCodePoint` goes from the import of `./daemon_forms`. Old:

```ts
  WRITE_TEMP_PREFIX,
  byCodePoint,
  decodeAny,
```

New:

```ts
  WRITE_TEMP_PREFIX,
  decodeAny,
```

Old:

```ts
import { searchWorkers, type SearchReport, type SearchRunner } from "./search";
```

New:

```ts
import { searchWorkers, type SearchReport, type SearchRunner } from "./search";
import {
  WATCH_MAX_FILES,
  snapshotChanges,
  takeSnapshot,
  type Change,
  type Snapshot,
} from "./snapshot";
```

**`eslint-suppressions.json`**. Three of the eleven short names of `files.ts` move (156 `s`, 216 `a` and `b`). In the entry of `electron/service_host/files.ts`, the count under `id-length` changes from `11` to `8`. After the entry of `electron/service_host/search.ts`, add:

```json
  "electron/service_host/snapshot.ts": {
    "id-length": {
      "count": 3
    }
  },
```

**`scripts/baselines/entries/electron-hosts-661.json`**, new. `files.ts` is about 1,119 lines, and one of its three abbreviated names (187, `st`) moves:

```json
{
  "file_size": {
    "substrate-ui/electron/service_host/files.ts": 1140
  },
  "names": {
    "substrate-ui/electron/service_host/files.ts": 2,
    "substrate-ui/electron/service_host/snapshot.ts": 1
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/service_host/files.ts | sed -n "143,217p") <(sed -n "/^export type Snapshot/,\$p" electron/service_host/snapshot.ts)'`
- `sh -c '! grep -nE "function (sortEntries|takeSnapshot|snapshotChanges)|type Snapshot =|interface Change |const WATCH_MAX_FILES" electron/service_host/files.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/service_host/snapshot.ts electron/service_host/files.ts` returns 0
- `npx prettier --check electron/service_host/snapshot.ts electron/service_host/files.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names search_worker_stall` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: what counts as a change in a workspace is one decision.
- 18: `snapshotChanges` takes two walks and returns the difference; `takeSnapshot` alone reads the disk.

## done criteria

The walk and the comparison are declared once, in `snapshot.ts`, and window 2's watch in the search gate still reports its change.

## notes

The module takes the name of the type it holds. `search_worker_stall` opens a watch and waits for a change, so it runs both functions; the whole parity gate, with the cap of 20,000 files, runs at card 662.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the two baselines follow them.

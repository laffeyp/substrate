---
id: 663
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 663 — the reads of a file have their module

## scope

In substrate-ui, `readWhole` and `readBytes`, which answer the routes `/file` and `/bytes`, move from `electron/service_host/files.ts` to the new `electron/service_host/read.ts`, with what they alone use and the two helpers the lines share with them, `fileIn` and `readFull`.

## prerequisites

- 662 (changes `files.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/files.ts`
- `electron/service_host/listing.ts`, lines 65–73, the form a group's report and answer take

## signal contract

### Emits

- none — behavior-preserving. `FILE_READ` and `FILE_BYTES_READ` are reported as before, with the same payloads

### Consumes

- the files under `context_files`

### Invariants

- The moved lines are the same, but for `export` before `fileIn` and `readFull`, the line breaks `export` asks of `readFull`'s signature, and the answer's type, which names this group's two reports and not every group's.
- `read.ts` does not import `files.ts`.

## artifact contract

### Files created

- `electron/service_host/read.ts`
- `scripts/baselines/entries/electron-hosts-663.json`

### Files modified

- `electron/service_host/files.ts`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/service_host/read.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The file service's read group: a workspace's file whole, as text, and a range of its bytes.
//
// Each answers with the daemon's exact JSON (`daemon/workspace/read.py` `workspace_read` and
// `workspace_bytes`) and the tag the daemon writes. A null answer is the daemon's to give: a path
// outside the workspace or not a file, a number below zero, a file the host cannot read.

import { createHash } from "node:crypto";
import type * as fs from "node:fs";
import { open as openFile, readFile, realpath, stat, type FileHandle } from "node:fs/promises";
import { FileReadEncoding, Signal, type SignalPayloads } from "../signals.gen";
import {
  PyFloat,
  decodeAny,
  hasUtf8Mark,
  jsonText,
  modifiedSeconds,
  resolveInside,
  type DecodedName,
} from "./daemon_forms";

export type FileReadReport =
  | { name: Signal.FILE_READ; payload: SignalPayloads[Signal.FILE_READ] }
  | { name: Signal.FILE_BYTES_READ; payload: SignalPayloads[Signal.FILE_BYTES_READ] };

interface FileReadSuccess {
  body: string;
  report: FileReadReport;
}

export const BYTES_MAX = 256 * 1024;
```

The last of these is line 228 of `files.ts`. Then one empty line, and lines 263–376 of `files.ts`: `Found`, `fileIn`, `Encoding`, `ENCODINGS`, `encodingOf`, `lineEndings`, `readWhole`, `readFull` and `readBytes`.

```
git show d2914853:electron/service_host/files.ts | sed -n '263,376p'
```

Four lines in them change, and no other:

- 268, `async function fileIn(` becomes `export async function fileIn(`;
- 337 takes `export` too. With it the line is 101 columns wide, so it is written as Prettier breaks it:

```ts
export async function readFull(
  handle: FileHandle,
  position: number,
  size: number,
): Promise<Buffer> {
```

- 308 and 354, `): Promise<ReadSuccess | null> {` becomes `): Promise<FileReadSuccess | null> {`.

**`electron/service_host/files.ts`**, five edits.

1. Lines 39–52 of the opening text go: from `// Sprint 713: the read group.` to the `//` before `// Sprint 715: the diff group`.
2. Line 228, `export const BYTES_MAX = 256 * 1024;`, goes.
3. Lines 235–238. Old:

```ts
export type ReadReport =
  | { name: Signal.FILE_READ; payload: SignalPayloads[Signal.FILE_READ] }
  | { name: Signal.FILE_LINES_READ; payload: SignalPayloads[Signal.FILE_LINES_READ] }
  | { name: Signal.FILE_BYTES_READ; payload: SignalPayloads[Signal.FILE_BYTES_READ] }
```

New:

```ts
export type ReadReport =
  | FileReadReport
  | { name: Signal.FILE_LINES_READ; payload: SignalPayloads[Signal.FILE_LINES_READ] }
```

4. Lines 263–377 go: the nine declarations and the empty line after each. `wholeNumber` (258–261) and `class Reader` (378) then stand one empty line apart.
5. The imports, as card 662 left them. Old:

```ts
import { createHash } from "node:crypto";
import * as fs from "node:fs";
import { open as openFile, readFile, realpath, stat, type FileHandle } from "node:fs/promises";
import * as path from "node:path";
import { FileReadEncoding, Signal, type SignalPayloads } from "../signals.gen";
import {
  PyFloat,
  decodeAny,
  decodeWide,
  hasUtf8Mark,
  jsonText,
  modifiedSeconds,
  resolveInside,
  type DecodedName,
} from "./daemon_forms";
import { readDiff, type DiffReport } from "./git";
import { findNames, listAll, listFolder, type ListingReport } from "./listing";
```

New:

```ts
import type * as fs from "node:fs";
import { open as openFile, realpath, stat, type FileHandle } from "node:fs/promises";
import * as path from "node:path";
import { Signal, type SignalPayloads } from "../signals.gen";
import { decodeWide, jsonText } from "./daemon_forms";
import { readDiff, type DiffReport } from "./git";
import { findNames, listAll, listFolder, type ListingReport } from "./listing";
import { BYTES_MAX, fileIn, readBytes, readFull, readWhole, type FileReadReport } from "./read";
```

**`scripts/baselines/entries/electron-hosts-663.json`**, new. `files.ts` is about 714 lines:

```json
{
  "file_size": {
    "substrate-ui/electron/service_host/files.ts": 735
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/service_host/files.ts | sed -n "263,336p" | sed -E "s/^async function fileIn/export &/; s/Promise<ReadSuccess/Promise<FileReadSuccess/") <(sed -n "/^interface Found/,/^export async function readFull/p" electron/service_host/read.ts | sed "\$d")'`, the lines above `readFull`
- `bash -c 'diff <(git show d2914853:electron/service_host/files.ts | sed -n "338,376p" | sed "s/Promise<ReadSuccess/Promise<FileReadSuccess/") <(sed -n "/^): Promise<Buffer> {/,\$p" electron/service_host/read.ts | sed 1d)'`, its body and the lines below it
- `sh -c '! grep -nE "function (fileIn|encodingOf|lineEndings|readWhole|readFull|readBytes)\(|createHash" electron/service_host/files.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/service_host/read.ts electron/service_host/files.ts` returns 0
- `npx prettier --check electron/service_host/read.ts electron/service_host/files.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `UV_PROJECT_ENVIRONMENT=/tmp/python314-app uv sync --locked --project ../substrate --python 3.14.4 --extra examples --extra openai-compat` returns 0
- `UV_PYTHON=3.14.4 UV_NO_SYNC=1 UV_PROJECT_ENVIRONMENT=/tmp/python314-app FILE_PARITY_ONLY=reads npx tsx harness/run_gates.ts --names file_service_parity` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: how a file's bytes become the daemon's answer is one decision.
- 16: the group's answer names its own two reports, and `files.ts` joins every group's in `ReadReport`.

## done criteria

Both reads are declared once, in `read.ts`, and the parity gate's read group gives the daemon's bytes for every case.

## notes

The module is named as its neighbors are, `listing.ts`, `git.ts`, `search.ts` and `write.ts`, and as the daemon's own `daemon/workspace/read.py`.

`FileReadReport` and `FileReadSuccess` follow `ListingReport` and `ListingSuccess` in `listing.ts`. With the type as it was, `read.ts` would import every other group for a name it does not use.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the entry file follows them.

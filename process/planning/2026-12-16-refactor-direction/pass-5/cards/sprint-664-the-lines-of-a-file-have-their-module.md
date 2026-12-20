---
id: 664
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 664 — the lines of a file have their module

## scope

In substrate-ui, `readLines`, which answers the route `/lines`, moves from `electron/service_host/files.ts` to the new `electron/service_host/lines.ts`, with the index of a file's lines it keeps (`LineIndexes`), the scan that makes one, and `Reader`. `files.ts` is then under 500 lines and leaves the size baseline.

## prerequisites

- 663 (creates `read.ts` and changes `files.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/files.ts`
- `electron/service_host/read.ts`

## signal contract

### Emits

- none — behavior-preserving. `FILE_LINES_READ` is reported as before, with the same payload

### Consumes

- the files under `context_files`

### Invariants

- The moved lines are the same, but for the type of `readLines`'s answer.
- `lines.ts` imports `read.ts` and `daemon_forms.ts`, and not `files.ts`.
- `electron/service_host/files.ts` has 500 lines or fewer.

## artifact contract

### Files created

- `electron/service_host/lines.ts`
- `scripts/baselines/entries/electron-hosts-664.json`

### Files modified

- `electron/service_host/files.ts`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/service_host/lines.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// A range of a file's lines, read by an index of where they begin.
//
// The answer is the daemon's exact JSON (`daemon/workspace/read.py` `workspace_lines`). A file is
// scanned once for each version of it: the scan counts its lines, marks every `LINES_STEP`th and
// finds its encoding, and the last few indexes are kept. A line longer than `LINE_PIECE` is cut at
// a whole character, and the answer says how many bytes are left and where they begin.

import type * as fs from "node:fs";
import { open as openFile, type FileHandle } from "node:fs/promises";
import { Signal, type SignalPayloads } from "../signals.gen";
import { decodeWide, jsonText } from "./daemon_forms";
import { fileIn, readFull } from "./read";

export type LinesReadReport = {
  name: Signal.FILE_LINES_READ;
  payload: SignalPayloads[Signal.FILE_LINES_READ];
};

interface LinesReadSuccess {
  body: string;
  report: LinesReadReport;
}
```

Then, each after one empty line, from `files.ts`:

1. lines 229–234, unchanged: `LINES_STEP`, `LINES_MAX`, `LINE_PIECE`, `LINE_BLOCK`, `LINE_INDEX_KEEP` and `READ_CHUNK`;
2. lines 378–704, from `class Reader {` to the `}` that closes `export async function readLines`. One line changes: 679, `): Promise<ReadSuccess | null> {` becomes `): Promise<LinesReadSuccess | null> {`.

```
git show d2914853:electron/service_host/files.ts | sed -n '229,234p'
git show d2914853:electron/service_host/files.ts | sed -n '378,704p'
```

**`electron/service_host/files.ts`**, four edits.

1. Lines 229–234 go. `ReadRoute` (225–226) and `export type ReadReport` (235) then stand one empty line apart.
2. Lines 378–705 go: the same declarations and the empty line after them. `wholeNumber` (258–261) and `export interface FileServiceOptions` (832) then stand one empty line apart.
3. `ReadReport`, as card 663 left it. Old:

```ts
  | FileReadReport
  | { name: Signal.FILE_LINES_READ; payload: SignalPayloads[Signal.FILE_LINES_READ] }
```

New:

```ts
  | FileReadReport
  | LinesReadReport
```

4. The imports, as card 663 left them. Old:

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

New:

```ts
import { realpath, stat } from "node:fs/promises";
import * as path from "node:path";
import { Signal } from "../signals.gen";
import { readDiff, type DiffReport } from "./git";
import { LINES_MAX, LineIndexes, readLines, type LinesReadReport } from "./lines";
import { findNames, listAll, listFolder, type ListingReport } from "./listing";
import { BYTES_MAX, readBytes, readWhole, type FileReadReport } from "./read";
```

**`scripts/baselines/entries/electron-hosts-664.json`**, new. `files.ts` is about 377 lines:

```json
{
  "file_size": {
    "substrate-ui/electron/service_host/files.ts": null
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/service_host/files.ts | sed -n "378,704p" | sed "s/Promise<ReadSuccess/Promise<LinesReadSuccess/") <(sed -n "/^class Reader/,\$p" electron/service_host/lines.ts)'`
- `bash -c 'diff <(git show d2914853:electron/service_host/files.ts | sed -n "229,234p") <(sed -n "/^export const LINES_STEP/,/^const READ_CHUNK/p" electron/service_host/lines.ts)'`
- `sh -c '! grep -nE "class (Reader|LineIndexes)|LINE_PIECE|function (scanLines|readRange|readLines)\(" electron/service_host/files.ts'`
- `sh -c 'test "$(wc -l < electron/service_host/files.ts)" -lt 500'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/service_host/lines.ts electron/service_host/files.ts` returns 0
- `npx prettier --check electron/service_host/lines.ts electron/service_host/files.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `UV_PROJECT_ENVIRONMENT=/tmp/python314-app uv sync --locked --project ../substrate --python 3.14.4 --extra examples --extra openai-compat` returns 0
- `UV_PYTHON=3.14.4 UV_NO_SYNC=1 UV_PROJECT_ENVIRONMENT=/tmp/python314-app FILE_PARITY_ONLY=reads npx tsx harness/run_gates.ts --names file_service_parity` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: where a file's lines begin, and how a range of them is read, is one decision.
- 15: `LineIndexes` joins the kept indexes with the code that drops the oldest.

## done criteria

`readLines` is declared once, in `lines.ts`; `files.ts` is under 500 lines; the parity gate's read group, which counts the scans through `service.lineIndexes.scans`, passes.

## notes

The module takes the route's name, `lines`, which `readLines`, `LineIndex` and `LineIndexes` share.

The module is about 360 lines. `Reader` stands with the lines because nothing else reads a file that way.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the entry file follows them.

---
id: 668
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 668 — the text a search runs over has its module

## scope

In substrate-ui, what the search and the replace both read text by moves from `electron/service_host/search.ts` to the new `electron/service_host/search_text.ts`: `pyLines`, which splits a text into lines as Python does, `readText`, `under`, and `Pacer`, which lets the thread's loop turn between files and stops a cancelled read.

## prerequisites

- 667 (changes `search.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/search.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The moved lines are the same, but for `export` before `readText`, `under` and `Pacer`.
- `search_text.ts` does not import `search.ts`.

## artifact contract

### Files created

- `electron/service_host/search_text.ts`
- `scripts/baselines/entries/electron-hosts-668.json`

### Files modified

- `electron/service_host/search.ts`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/service_host/search_text.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The text of a workspace's files as a search and a replace read it: a file that is text, its
// lines as Python splits them, and the pause between one file and the next.

import { isUtf8 } from "node:buffer";
import { readFile } from "node:fs/promises";
import { Unsupported } from "./daemon_forms";

const SLICE_MS = 20;
```

The last of these is line 86 of `search.ts`. Then one empty line, and lines 262–297 of `search.ts`: `pyLines`, `readText`, `under` and `Pacer`.

```
git show d2914853:electron/service_host/search.ts | sed -n '262,297p'
```

Three lines in them change, and no other: 273 becomes `export async function readText(`…, 279 becomes `export function under(`… and 284 becomes `export class Pacer {`.

**`electron/service_host/search.ts`**, four edits.

1. Line 86, `const SLICE_MS = 20;`, goes.
2. Lines 262–298 go: the four declarations and the empty line after each. `spansOf` (249–260) and `interface Hit` (299) then stand one empty line apart.
3. Lines 50 and 52 go:

```ts
import { isUtf8 } from "node:buffer";
import { readFile } from "node:fs/promises";
```

4. After the import of `./search_job`. Old:

```ts
import type { SearchJob, SearchReport, SearchSuccess } from "./search_job";

```

New:

```ts
import type { SearchJob, SearchReport, SearchSuccess } from "./search_job";
import { Pacer, pyLines, readText, under } from "./search_text";

```

**`scripts/baselines/entries/electron-hosts-668.json`**, new. `search.ts` is about 532 lines:

```json
{
  "file_size": {
    "substrate-ui/electron/service_host/search.ts": 550
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/service_host/search.ts | sed -n "262,297p" | sed -E "s/^(async function readText|function under|class Pacer)/export &/") <(sed -n "/^export function pyLines/,\$p" electron/service_host/search_text.ts)'`
- `sh -c '! grep -nE "function (pyLines|readText|under)\(|class Pacer|SLICE_MS|isUtf8" electron/service_host/search.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/service_host/search_text.ts electron/service_host/search.ts` returns 0
- `npx prettier --check electron/service_host/search_text.ts electron/service_host/search.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names search_worker_stall` returns 0
- `UV_PROJECT_ENVIRONMENT=/tmp/python314-app uv sync --locked --project ../substrate --python 3.14.4 --extra examples --extra openai-compat` returns 0
- `UV_PYTHON=3.14.4 UV_NO_SYNC=1 UV_PROJECT_ENVIRONMENT=/tmp/python314-app FILE_PARITY_ONLY=search npx tsx harness/run_gates.ts --names file_service_parity` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: what counts as text, and where its lines end, is one decision for both routes.
- 12: the search and the replace share one reader, as they do today.

## done criteria

The four are declared once, in `search_text.ts`, and the parity gate's search group passes.

## notes

The move comes before the pattern's (card 669) and the replace's (card 670), because the replace cannot import `search.ts`, which imports it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the entry file follows them.

---
id: 670
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 670 — the replace has its module

## scope

In substrate-ui, `readReplace`, which answers the route `/search/replace`, moves from `electron/service_host/search.ts` to the new `electron/service_host/replace.ts`, with the functions it calls, unchanged. `search.ts` is left the search, and `runSearchJob`, which runs either.

## prerequisites

- 665, 667, 668, 669 (create what the module imports, and change `search.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/search.ts`
- `eslint-suppressions.json`, the entry of `electron/service_host/search.ts`

## signal contract

### Emits

- none — behavior-preserving. `FILES_REPLACE_PREPARED` is reported as before, with the same payload

### Consumes

- the files under `context_files`

### Invariants

- The 196 moved lines are the same, byte for byte.
- `replace.ts` does not import `search.ts`, and writes no file.

## artifact contract

### Files created

- `electron/service_host/replace.ts`

### Files modified

- `electron/service_host/search.ts`
- `eslint-suppressions.json`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/service_host/replace.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The file service's replace: the new text of each file a replace would change, and the hash of the
// bytes it was read at. Nothing is written.
//
// The answer is the daemon's (`daemon/workspace/search.py` `workspace_replace`). An unsaved text
// the request carries is changed in place of the file on disk. `$1`, `$&` and `$$` in the
// replacement are read as the daemon reads them, and a form the two engines hold differently is the
// daemon's.

import { createHash } from "node:crypto";
import { Signal, type FilesReplacePreparedScope } from "../signals.gen";
import { Unsupported, jsonText, resolveWithin } from "./daemon_forms";
import { searchGlobs, walkFiles } from "./listing";
import type { ReplaceArgs } from "./search_arguments";
import type { SearchSuccess } from "./search_job";
import { compileQuery, type Compiled } from "./search_pattern";
import { Pacer, pyLines, readText, under } from "./search_text";
```

Then one empty line, and lines 486–681 of `search.ts`, unchanged: from `export function expandReplacement(` to the `}` that closes `function replaceResult`.

```
git show d2914853:electron/service_host/search.ts | sed -n '486,681p'
```

**`electron/service_host/search.ts`**, two edits.

1. Lines 486–682 go: the same declarations and the empty line after them. `readSearch` (455–484) and `runSearchJob` (693) then stand one empty line apart.
2. The imports, as card 669 left them. Old:

```ts
import { createHash } from "node:crypto";
import { FilesReplacePreparedScope, Signal } from "../signals.gen";
import { Unsupported, byCodePoint, jsonText, resolveWithin } from "./daemon_forms";
import { searchGlobs, walkFiles, type Walked } from "./listing";
import {
  replaceArgsFromBody,
  searchArgsFromBody,
  searchArgsFromQuery,
  type ReplaceArgs,
  type SearchArgs,
} from "./search_arguments";
```

New:

```ts
import { Signal } from "../signals.gen";
import { Unsupported, byCodePoint, jsonText } from "./daemon_forms";
import { searchGlobs, walkFiles, type Walked } from "./listing";
import { readReplace } from "./replace";
import {
  replaceArgsFromBody,
  searchArgsFromBody,
  searchArgsFromQuery,
  type SearchArgs,
} from "./search_arguments";
```

**`eslint-suppressions.json`**. One of the two short names of `search.ts` moves (530, `k`). Before the entry of `electron/service_host/search.ts`, add an entry for the new file, and change the count of the old one from `2` to `1`:

```json
  "electron/service_host/replace.ts": {
    "id-length": {
      "count": 1
    }
  },
  "electron/service_host/search.ts": {
    "id-length": {
      "count": 1
    }
  },
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new one before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/service_host/search.ts | sed -n "486,681p") <(sed -n "/^export function expandReplacement/,\$p" electron/service_host/replace.ts)'`
- `sh -c '! grep -nE "function (expandReplacement|expandDollar|replaceIn|replaceLine|replacePaths|replaceFile|readReplace|replaceResult)\(|createHash" electron/service_host/search.ts'`
- `sh -c '! grep -nE "from \"\./search\"|writeFile" electron/service_host/replace.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/service_host/replace.ts electron/service_host/search.ts` returns 0
- `npx prettier --check electron/service_host/replace.ts electron/service_host/search.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `UV_PROJECT_ENVIRONMENT=/tmp/python314-app uv sync --locked --project ../substrate --python 3.14.4 --extra examples --extra openai-compat` returns 0
- `UV_PYTHON=3.14.4 UV_NO_SYNC=1 UV_PROJECT_ENVIRONMENT=/tmp/python314-app FILE_PARITY_ONLY=search npx tsx harness/run_gates.ts --names file_service_parity` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: what a replacement becomes is one decision.
- 12: the replace uses the search's own reader, walk and pattern.

## done criteria

`readReplace` is declared once, in `replace.ts`; `search.ts` is about 270 lines; the parity gate's replace cases give the daemon's answers.

## notes

The module takes the route's name, `replace`, as `write.ts` takes `write`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the suppressions follow them.

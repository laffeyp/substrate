---
id: 667
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 667 — what a search asks for has its module

## scope

In substrate-ui, the types `SearchArgs` and `ReplaceArgs` and the functions that read them from a query string or a JSON body move from `electron/service_host/search.ts` to the new `electron/service_host/search_arguments.ts`, unchanged.

## prerequisites

- 666 (changes `search.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/search.ts`
- `electron/service_host/daemon_forms.ts`, lines 185–218, the reader of a JSON body

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The 111 moved lines are the same, byte for byte.
- `search_arguments.ts` takes a string or a map and returns a value or throws `Unsupported`: it reads no file.

## artifact contract

### Files created

- `electron/service_host/search_arguments.ts`
- `scripts/baselines/entries/electron-hosts-667.json`

### Files modified

- `electron/service_host/search.ts`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/service_host/search_arguments.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// What a search or a replace asks for, read from its query or its JSON body as the daemon reads it.
//
// A form the host cannot show it reads as Python does is refused as `Unsupported`, and the daemon
// answers it: a field of a type Python would turn into text, a boolean where Python reads an int.

import { FilesReplacePreparedScope } from "../signals.gen";
import { Unsupported, readJsonBody as readBody, type Lexeme } from "./daemon_forms";
```

Then one empty line, and lines 88–198 of `search.ts`, unchanged: from `export interface SearchArgs {` to the `}` that closes `export function replaceArgsFromBody`.

```
git show d2914853:electron/service_host/search.ts | sed -n '88,198p'
```

**`electron/service_host/search.ts`**, three edits.

1. Lines 88–199 go: the same declarations and the empty line after them. `SLICE_MS` (86) and `LONE_SURROGATE` (200) then stand one empty line apart.
2. Lines 56–63. Old:

```ts
import {
  Unsupported,
  byCodePoint,
  jsonText,
  readJsonBody as readBody,
  resolveWithin,
  type Lexeme,
} from "./daemon_forms";
```

New:

```ts
import { Unsupported, byCodePoint, jsonText, resolveWithin } from "./daemon_forms";
```

3. After the import of `./py_regex`. Old:

```ts
} from "./py_regex";
import type { SearchJob, SearchReport, SearchSuccess } from "./search_job";
```

New:

```ts
} from "./py_regex";
import {
  replaceArgsFromBody,
  searchArgsFromBody,
  searchArgsFromQuery,
  type ReplaceArgs,
  type SearchArgs,
} from "./search_arguments";
import type { SearchJob, SearchReport, SearchSuccess } from "./search_job";
```

`FilesReplacePreparedScope` stays in the import of `../signals.gen`: `replaceResult` takes one.

**`scripts/baselines/entries/electron-hosts-667.json`**, new. `search.ts` is about 571 lines, and its six abbreviated names (`SearchArgs`, `ReplaceArgs`, `argText` and the three readers) all move:

```json
{
  "file_size": {
    "substrate-ui/electron/service_host/search.ts": 590
  },
  "names": {
    "substrate-ui/electron/service_host/search.ts": null,
    "substrate-ui/electron/service_host/search_arguments.ts": 6
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/service_host/search.ts | sed -n "88,198p") <(sed -n "/^export interface SearchArgs/,\$p" electron/service_host/search_arguments.ts)'`
- `sh -c '! grep -nE "interface (SearchArgs|ReplaceArgs) |function (buffersOf|argText|textOf|wholeOrNone|searchArgsFrom|replaceArgsFrom)" electron/service_host/search.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/service_host/search_arguments.ts electron/service_host/search.ts` returns 0
- `npx prettier --check electron/service_host/search_arguments.ts electron/service_host/search.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `UV_PROJECT_ENVIRONMENT=/tmp/python314-app uv sync --locked --project ../substrate --python 3.14.4 --extra examples --extra openai-compat` returns 0
- `UV_PYTHON=3.14.4 UV_NO_SYNC=1 UV_PROJECT_ENVIRONMENT=/tmp/python314-app FILE_PARITY_ONLY=search npx tsx harness/run_gates.ts --names file_service_parity` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: what comes from outside is checked once, where it enters, and turned into its type there.
- 18: the module decides from values.

## done criteria

Both types and their readers are declared once, in `search_arguments.ts`, and the parity gate's search group gives the daemon's answer to every form of request.

## notes

The module spells out the word the types shorten, because the names check refuses a new abbreviation. The types keep their names: the move changes no body.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the entry file follows them.

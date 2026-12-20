---
id: 665
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 665 — a search job has its module

## scope

In substrate-ui, the four types that say what a search job is and what it answers, `SearchJob`, `SearchRunner`, `SearchSuccess` and `SearchReport`, move from `electron/service_host/search.ts` to the new `electron/service_host/search_job.ts`, unchanged. The pool of Workers (card 666) and the replace (card 670) both name them, and neither can import `search.ts`, which imports the second and, until card 672, exports the first. `search.ts` exports the three types others take from it: `SearchRunner` until card 671, the other two until card 678.

## prerequisites

- none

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

- The moved lines are the same, byte for byte.
- `search_job.ts` holds types only, and imports types only.

## artifact contract

### Files created

- `electron/service_host/search_job.ts`

### Files modified

- `electron/service_host/search.ts`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/service_host/search_job.ts`**, new, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// One search or replace, as it is handed to whatever runs it, and what it answers.
//
// The request is unparsed: its query, and its body as the page sent it. A null answer is the
// daemon's to give.

import type { Signal, SignalPayloads } from "../signals.gen";

export type SearchReport =
  | { name: Signal.FILES_SEARCHED; payload: SignalPayloads[Signal.FILES_SEARCHED] }
  | { name: Signal.FILES_REPLACE_PREPARED; payload: SignalPayloads[Signal.FILES_REPLACE_PREPARED] };

export interface SearchSuccess {
  body: string;
  report: SearchReport;
}

export interface SearchJob {
  kind: "search" | "replace";
  base: string;
  query: ReadonlyMap<string, string>;
  body: string | undefined;
  session: string;
}

export type SearchRunner = (job: SearchJob, signal: AbortSignal) => Promise<SearchSuccess | null>;
```

These are lines 74–81 and 683–691 of `search.ts`.

**`electron/service_host/search.ts`**, four edits.

1. Lines 74–82 go: `SearchReport`, `SearchSuccess` and the empty line after each. The imports and `const MAX_LINES` (83) then stand one empty line apart.
2. Lines 683–692 go: `SearchJob`, `SearchRunner` and the empty line after each. `replaceResult` (670–681) and `runSearchJob` (693) then stand one empty line apart.
3. Line 55. Old:

```ts
import { FilesReplacePreparedScope, Signal, type SignalPayloads } from "../signals.gen";
```

New:

```ts
import { FilesReplacePreparedScope, Signal } from "../signals.gen";
```

4. Lines 71–73, the end of the imports. Old:

```ts
  translatePattern,
} from "./py_regex";
```

New:

```ts
  translatePattern,
} from "./py_regex";
import type { SearchJob, SearchReport, SearchRunner, SearchSuccess } from "./search_job";

export type { SearchJob, SearchReport, SearchRunner };
```

Run `npx prettier --write` on the two files, and `git add` the new one before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/service_host/search.ts | sed -n "74,82p;683,691p") <(sed -n "/^export type SearchReport/,\$p" electron/service_host/search_job.ts)'`
- `sh -c '! grep -nE "interface (SearchSuccess|SearchJob) |type (SearchReport|SearchRunner) =" electron/service_host/search.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/service_host/search_job.ts electron/service_host/search.ts` returns 0
- `npx prettier --check electron/service_host/search_job.ts electron/service_host/search.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names search_worker_pool,search_worker_stall` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: both sides of the thread know the job and its answer, and nothing of each other.
- 16: one type, one home.

## done criteria

The four types are declared once, in `search_job.ts`, and both gates of the Workers pass.

## notes

The module takes the name of `SearchJob`.

The size baseline of `search.ts` stays at 895: the file falls by about 16 lines, inside the check's 50.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

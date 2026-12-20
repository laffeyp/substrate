---
id: 666
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 666 — the pool of search Workers has its module

## scope

In substrate-ui, class `SearchWorkers`, which runs each search in a thread of its own and ends the thread on a cancel, moves from `electron/service_host/search.ts` to the new `electron/service_host/search_worker_pool.ts`, with the host's one pool, `searchWorkers`, and everything the class alone uses. The part of `search.ts`'s opening text that describes it goes with it. `search.ts` exports the pool's names again for `files.ts` and two harness files, until card 678.

## prerequisites

- 665 (creates `search_job.ts` and changes `search.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/search.ts`
- `electron/service_host/search_job.ts`
- `electron/service_host/search_worker.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The 183 moved lines are the same, byte for byte.
- `search_worker_pool.ts` stands in the folder of `search_worker.ts`, because `workerEntry` finds the entry by `__dirname`.
- `search_worker_pool.ts` imports no module of the search but the types of `search_job.ts`.

## artifact contract

### Files created

- `electron/service_host/search_worker_pool.ts`
- `scripts/baselines/entries/electron-hosts-666.json`

### Files modified

- `electron/service_host/search.ts`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/service_host/search_worker_pool.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The pool of Worker threads that searches and replaces run in, one Worker a job.
//
// The service host's event loop serves every window's watch, read, listing and diff, and one match
// of a pattern that backtracks without end (`(a+)+$` over a run of `a`) never returns. So the loop
// only posts a job and waits. A cancel calls `worker.terminate()`, which stops the match where it
// is and ends the thread. A Worker that finishes its job waits a while for the next one.

import { existsSync } from "node:fs";
import * as path from "node:path";
import { Worker } from "node:worker_threads";
import type { SearchJob, SearchRunner, SearchSuccess } from "./search_job";
```

Then one empty line, and lines 713–895 of `search.ts`, unchanged: from `interface Slot {` to `export const searchWorkers = new SearchWorkers();`.

```
git show d2914853:electron/service_host/search.ts | sed -n '713,895p'
```

**`electron/service_host/search.ts`**, four edits.

1. Lines 712–895 go. The file then ends with the `}` that closes `runSearchJob` (711).
2. Lines 37–47 of the opening text go: the `//` before `// Sprint 718 (a search cannot stall the service host)`, and that paragraph.
3. Lines 51, 53 and 54 go:

```ts
import { existsSync } from "node:fs";
import * as path from "node:path";
import { Worker } from "node:worker_threads";
```

`path` in the rest of the file is a local name of three functions, and not the module.

4. The lines card 665 left. Old:

```ts
import type { SearchJob, SearchReport, SearchRunner, SearchSuccess } from "./search_job";

export type { SearchJob, SearchReport, SearchRunner };
```

New:

```ts
import type { SearchJob, SearchReport, SearchSuccess } from "./search_job";

export type { SearchJob, SearchReport };
export type { SearchRunner } from "./search_job";
export { SearchWorkers, searchWorkers, type SearchWorkerStats } from "./search_worker_pool";
```

**`scripts/baselines/entries/electron-hosts-666.json`**, new. `search.ts` is about 683 lines:

```json
{
  "file_size": {
    "substrate-ui/electron/service_host/search.ts": 700
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/service_host/search.ts | sed -n "713,895p") <(sed -n "/^interface Slot/,\$p" electron/service_host/search_worker_pool.ts)'`
- `sh -c '! grep -nE "class SearchWorkers|interface Slot|worker_threads|workerEntry" electron/service_host/search.ts'`
- `test -f electron/service_host/search_worker.ts`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/service_host/search_worker_pool.ts electron/service_host/search.ts` returns 0
- `npx prettier --check electron/service_host/search_worker_pool.ts electron/service_host/search.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names search_worker_pool,search_worker_stall` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: which thread a search runs in is one decision, behind `run`.
- 15: the class joins the parked Workers, their timers and the counts with the code that ends them.
- 20: the pool owns every thread it starts, and ends it.

## done criteria

`SearchWorkers` is declared once, in `search_worker_pool.ts`; the two gates find the entry beside it, answer through it, and see a cancelled thread gone within its bound.

## notes

The module is `search_worker_pool.ts` and not `search_workers.ts`, which would differ from the entry `search_worker.ts` by one letter. The gate that tests it has the name already, and `WORKING_AGREEMENT.md` calls the class "the pool".

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the entry file follows them.

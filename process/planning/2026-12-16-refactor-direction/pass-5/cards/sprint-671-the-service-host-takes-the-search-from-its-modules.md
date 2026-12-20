---
id: 671
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 671 — the service host takes the search from its modules

## scope

In substrate-ui, the two modules of the service host that still take a moved name from `search.ts` take it from its own module: `electron/service_host/files.ts` and `electron/service_host/search_worker.ts`. `search.ts` stops exporting `SearchRunner` and `SearchReport`, whose last importer there was `files.ts`.

## prerequisites

- 664 (the last card before this one to change `files.ts`)
- 665, 666 (create `search_job.ts` and `search_worker_pool.ts`)
- 670 (the last card before this one to change `search.ts`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/files.ts`
- `electron/service_host/search_worker.ts`
- `electron/service_host/search.ts`, its imports and exports

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `files.ts` uses the one pool, `searchWorkers`, as before.

## artifact contract

### Files created

- none

### Files modified

- `electron/service_host/files.ts`
- `electron/service_host/search_worker.ts`
- `electron/service_host/search.ts`, its exports

### Edits

**`electron/service_host/files.ts`**, one import. Old:

```ts
import { searchWorkers, type SearchReport, type SearchRunner } from "./search";
```

New:

```ts
import type { SearchReport, SearchRunner } from "./search_job";
import { searchWorkers } from "./search_worker_pool";
```

**`electron/service_host/search_worker.ts`**, two edits.

Line 9 of the opening text. Old:

```ts
// a thread of its own (`SearchWorkers` in `search.ts` starts it and ends it). The loop posts one
```

New:

```ts
// a thread of its own (`search_worker_pool.ts` starts it and ends it). The loop posts one
```

Line 17. Old:

```ts
import { runSearchJob, type SearchJob } from "./search";
```

New:

```ts
import { runSearchJob } from "./search";
import type { SearchJob } from "./search_job";
```

**`electron/service_host/search.ts`**, its exports. Old:

```ts
export type { SearchJob, SearchReport };
export type { SearchRunner } from "./search_job";
export { SearchWorkers, searchWorkers, type SearchWorkerStats } from "./search_worker_pool";
```

New:

```ts
export type { SearchJob };
export { SearchWorkers, searchWorkers, type SearchWorkerStats } from "./search_worker_pool";
```

### Content assertions

- `sh -c '! grep -n "SearchRunner" electron/service_host/search.ts'`
- `sh -c '! grep -nE "from \"\./search\"" electron/service_host/files.ts'`
- `grep -n "^import { runSearchJob } from \"./search\";" electron/service_host/search_worker.ts`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/service_host/files.ts electron/service_host/search_worker.ts electron/service_host/search.ts` returns 0
- `npx prettier --check electron/service_host/files.ts electron/service_host/search_worker.ts electron/service_host/search.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `npx tsx harness/run_gates.ts --names search_worker_pool,search_worker_stall` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: each module names the one that holds what it uses.

## done criteria

No module of the service host takes a moved name from `search.ts`.

## notes

`files.ts` no longer loads `search.ts`: the search's code is loaded by the Worker, which is where it runs.

The old exports go here and not in card 678, because the hook `dead-code` runs at every commit and refuses an export that nothing imports. Build correction, 2026-12-20 (E5): this includes the local type export `SearchReport`. Cards 672 and 678 quote the resulting exports; 672 also removes `SearchJob` when its last importer moves.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept; the export they leave unused goes with them.

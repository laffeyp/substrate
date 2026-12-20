---
id: 672
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 672 — the search gates import the new modules

## scope

In substrate-ui, `harness/search_worker_pool.ts` and `harness/service_host_thread.ts` import each moved name from the module that holds it. Their checks do not change. `electron/service_host/search.ts` stops exporting the pool's names and `SearchJob`, whose last importers there were these two.

## prerequisites

- 654 (creates `host_port.ts`)
- 665, 666 (create `search_job.ts` and `search_worker_pool.ts`)
- 671 (takes `files.ts` off the pool's old path, and changes `search.ts`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/search.ts`, its imports and exports
- `harness/search_worker_pool.ts`
- `harness/service_host_thread.ts`
- `.dependency-cruiser.cjs`, lines 1–11 and the rule `harness-imports-listed-product-only`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed, skipped or changed: the edits are imports and one export.

## artifact contract

### Files created

- `scripts/baselines/entries/electron-hosts-672.json`

### Files modified

- `harness/search_worker_pool.ts`
- `harness/service_host_thread.ts`
- `electron/service_host/search.ts`, its exports

### Edits

**`harness/search_worker_pool.ts`**, line 11. Old:

```ts
import { SearchWorkers, runSearchJob, type SearchJob } from "../electron/service_host/search";
```

New:

```ts
import { runSearchJob } from "../electron/service_host/search";
import type { SearchJob } from "../electron/service_host/search_job";
import { SearchWorkers } from "../electron/service_host/search_worker_pool";
```

**`harness/service_host_thread.ts`**, lines 12–18. Old:

```ts
import { FileService } from "../electron/service_host/files";
import {
  runSearchJob,
  searchWorkers,
  type SearchWorkerStats,
} from "../electron/service_host/search";
import type { HostPort } from "../electron/window_host/main";
```

New:

```ts
import { FileService } from "../electron/service_host/files";
import { runSearchJob } from "../electron/service_host/search";
import { searchWorkers, type SearchWorkerStats } from "../electron/service_host/search_worker_pool";
import type { HostPort } from "../electron/window_host/host_port";
```

**`electron/service_host/search.ts`**, as card 671 left it. Old:

```ts
export type { SearchJob };
export { SearchWorkers, searchWorkers, type SearchWorkerStats } from "./search_worker_pool";
```

Delete both lines.

**`scripts/baselines/entries/electron-hosts-672.json`**, new. The import check lets the harness import a product module only when the list names it:

```json
{
  "product_imports": {
    "add": [
      "electron/service_host/search_job.ts",
      "electron/service_host/search_worker_pool.ts",
      "electron/window_host/host_port.ts"
    ]
  }
}
```

### Content assertions

- `sh -c '! grep -nE "window_host/main\"" harness/service_host_thread.ts'`
- `sh -c 'test "$(grep -c "electron/service_host/search\"" harness/search_worker_pool.ts harness/service_host_thread.ts | grep -c ":1$")" -eq 2'`, the one name each still takes from `search.ts`, `runSearchJob`
- `sh -c '! grep -nE "^export .* from " electron/service_host/search.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint harness/search_worker_pool.ts harness/service_host_thread.ts electron/service_host/search.ts` returns 0
- `npx prettier --check harness/search_worker_pool.ts harness/service_host_thread.ts electron/service_host/search.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `npx tsx harness/run_gates.ts --names search_worker_pool,search_worker_stall` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 21: the gates use what a caller uses, and no check changes.

## done criteria

Both files import the modules that hold the names, and both gates pass.

## notes

The old exports go in this commit, because the hook `dead-code` refuses an export that nothing imports. Build correction, 2026-12-20 (E5): this includes `SearchJob`, and the old block follows the correction of card 671.

The two harness files are the group harness's, which is carded after this one is built and quotes them as this card leaves them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two importers, one concept; the export they leave unused and the entry file go with them.

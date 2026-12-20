---
id: 673
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 673 — the parity and stall gates import the new modules

## scope

In substrate-ui, `harness/file_service_parity.ts` and `harness/search_worker_stall.ts` import each moved name from the module that holds it, and the two lines of their opening text that name a moved piece name its new file. Their checks do not change. `electron/service_host/files.ts` stops exporting `PING_FRAME` and `WatchFn`, whose one importer there was the parity gate.

## prerequisites

- 651, 652, 654, 655, 656, 657, 658 (create the window host's modules)
- 662, 666, 669 (create `watch.ts`, `search_worker_pool.ts` and `search_pattern.ts`)
- 671 (the last card before this one to change `files.ts`)
- 672 (lists `host_port.ts` among the imports the harness may make)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/files.ts`, its imports and exports
- `harness/file_service_parity.ts`, lines 1–150
- `harness/search_worker_stall.ts`, lines 1–45

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed, skipped or changed: the edits are imports, two lines of text and one export.

## artifact contract

### Files created

- `scripts/baselines/entries/electron-hosts-673.json`

### Files modified

- `harness/file_service_parity.ts`
- `harness/search_worker_stall.ts`
- `electron/service_host/files.ts`, one line

### Edits

Line numbers are those of the files at `d2914853`.

**`harness/file_service_parity.ts`**, two edits.

Line 12. Old:

```ts
//     (electron/window_host/main.ts `routedDaemon`), over the same service.
```

New:

```ts
//     (electron/window_host/routed_daemon.ts `routedDaemon`), over the same service.
```

Lines 117–146. Old:

```ts
import {
  FileService,
  PING_FRAME,
  type TraceReport,
  type WatchFn,
} from "../electron/service_host/files";
import { Unsupported, WRITE_TEMP_PREFIX } from "../electron/service_host/daemon_forms";
import { compileQuery, spansOf } from "../electron/service_host/search";
import {
  daemonAppender,
  writeInWorkspace,
  type RecordAppend,
  type RecordAppender,
  type RecordEdit,
} from "../electron/service_host/write";
import { readDiff } from "../electron/service_host/git";
import {
  ServiceLink,
  movedRequest,
  routedDaemon,
  type HostPort,
} from "../electron/window_host/main";
import {
  Cancelled,
  DaemonRequests,
  SseParser,
  daemonSocketPath,
  type SseEvent,
  type StreamEnd,
} from "../electron/window_host/requests";
```

New:

```ts
import { FileService, type TraceReport } from "../electron/service_host/files";
import { PING_FRAME, type WatchFn } from "../electron/service_host/watch";
import { Unsupported, WRITE_TEMP_PREFIX } from "../electron/service_host/daemon_forms";
import { compileQuery, spansOf } from "../electron/service_host/search_pattern";
import {
  daemonAppender,
  writeInWorkspace,
  type RecordAppend,
  type RecordAppender,
  type RecordEdit,
} from "../electron/service_host/write";
import { readDiff } from "../electron/service_host/git";
import type { HostPort } from "../electron/window_host/host_port";
import { movedRequest } from "../electron/window_host/moved_routes";
import { Cancelled } from "../electron/window_host/operation";
import { DaemonRequests, daemonSocketPath, type StreamEnd } from "../electron/window_host/requests";
import { routedDaemon } from "../electron/window_host/routed_daemon";
import { ServiceLink } from "../electron/window_host/service_link";
import { SseParser, type SseEvent } from "../electron/window_host/sse_parser";
```

**`harness/search_worker_stall.ts`**, two edits.

Lines 9–10. Old:

```ts
// `worker_threads` Worker (electron/service_host/search.ts `SearchWorkers`, entry
// search_worker.ts), so the loop stays free and a cancel or a deadline ends the Worker.
```

New:

```ts
// `worker_threads` Worker (electron/service_host/search_worker_pool.ts `SearchWorkers`, entry
// search_worker.ts), so the loop stays free and a cancel or a deadline ends the Worker.
```

Lines 37–38. Old:

```ts
import { ServiceLink, routedDaemon, type DaemonLike } from "../electron/window_host/main";
import type { RequestResult, RequestSpec } from "../electron/window_host/requests";
```

New:

```ts
import type { DaemonLike, RequestResult, RequestSpec } from "../electron/window_host/requests";
import { routedDaemon } from "../electron/window_host/routed_daemon";
import { ServiceLink } from "../electron/window_host/service_link";
```

**`electron/service_host/files.ts`**, the export card 662 left. Old:

```ts
import { daemonAppender, writeInWorkspace, type RecordAppender, type WriteReport } from "./write";

export { PING_FRAME, type WatchFn } from "./watch";

export interface LinkPort {
```

New:

```ts
import { daemonAppender, writeInWorkspace, type RecordAppender, type WriteReport } from "./write";

export interface LinkPort {
```

**`scripts/baselines/entries/electron-hosts-673.json`**, new:

```json
{
  "product_imports": {
    "add": [
      "electron/service_host/search_pattern.ts",
      "electron/service_host/watch.ts",
      "electron/window_host/moved_routes.ts",
      "electron/window_host/operation.ts",
      "electron/window_host/routed_daemon.ts",
      "electron/window_host/service_link.ts",
      "electron/window_host/sse_parser.ts"
    ]
  }
}
```

### Content assertions

- `sh -c '! grep -nE "electron/window_host/main|electron/service_host/search(\"|\.ts)" harness/file_service_parity.ts harness/search_worker_stall.ts'`
- `sh -c '! grep -nE "^export .* from " electron/service_host/files.ts'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint harness/file_service_parity.ts harness/search_worker_stall.ts electron/service_host/files.ts` returns 0
- `npx prettier --check harness/file_service_parity.ts harness/search_worker_stall.ts electron/service_host/files.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names search_worker_stall` returns 0
- `UV_PROJECT_ENVIRONMENT=/tmp/python314-app uv sync --locked --project ../substrate --python 3.14.4 --extra examples --extra openai-compat` returns 0
- `UV_PYTHON=3.14.4 UV_NO_SYNC=1 UV_PROJECT_ENVIRONMENT=/tmp/python314-app npx tsx harness/run_gates.ts --names file_service_parity` returns 0, in about 90 seconds

## observation contract

None; the card changes no behavior.

## rules

- 21: the gates use what a caller uses, and no check changes.

## done criteria

Neither file imports the window host's entry, and every check of both gates passes.

## notes

The old export goes in this commit, because the hook `dead-code` refuses an `export … from` that nothing imports.

`file_service_parity.ts` falls by eleven lines, inside the size check's 50. The group harness cuts it later and quotes it as this card leaves it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two importers, one concept; the export they leave unused and the entry file go with them.

---
id: 675
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 675 — the lane and request gates import the new modules

## scope

In substrate-ui, `harness/pool_lanes.ts` takes `NO_DEADLINE_MS` from `page_link.ts`, and `harness/window_host_requests.ts` takes the two errors from `operation.ts`. Their checks do not change.

## prerequisites

- 652, 660 (create `operation.ts` and `page_link.ts`)
- 673, 674 (list the two modules among the imports the harness may make)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `harness/pool_lanes.ts`
- `harness/window_host_requests.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed, skipped or changed: the edits are imports.

## artifact contract

### Files created

- none

### Files modified

- `harness/pool_lanes.ts`
- `harness/window_host_requests.ts`

### Edits

**`harness/pool_lanes.ts`**, line 27. Old:

```ts
import { NO_DEADLINE_MS } from "../electron/window_host/main";
```

New:

```ts
import { NO_DEADLINE_MS } from "../electron/window_host/page_link";
```

**`harness/window_host_requests.ts`**, lines 21–29. Old:

```ts
import {
  Cancelled,
  DaemonRequests,
  DeadlineExceeded,
  recordEventsPath,
  sessionEventsPath,
  type RequestResult,
  type StreamEnd,
} from "../electron/window_host/requests";
```

New:

```ts
import { Cancelled, DeadlineExceeded } from "../electron/window_host/operation";
import {
  DaemonRequests,
  recordEventsPath,
  sessionEventsPath,
  type RequestResult,
  type StreamEnd,
} from "../electron/window_host/requests";
```

### Content assertions

- `sh -c '! grep -nE "electron/window_host/main\"" harness/pool_lanes.ts'`
- `grep -n "^import { Cancelled, DeadlineExceeded } from \"../electron/window_host/operation\";" harness/window_host_requests.ts`

### Command exit codes

- `npx tsc -p harness --noEmit` returns 0
- `npx eslint harness/pool_lanes.ts harness/window_host_requests.ts` returns 0
- `npx prettier --check harness/pool_lanes.ts harness/window_host_requests.ts` returns 0
- `npm run --silent cycles` returns 0
- `npx tsx harness/run_gates.ts --names pool_lanes,window_host_requests` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 21: the gates use what a caller uses, and no check changes.

## done criteria

Both files import the modules that hold the names, and both gates pass.

## notes

`harness/measurements/pool_table.ts`, `harness/library/daemon_relay.ts`, `harness/library/hung_route_relay.spec.ts`, `harness/daemon_requests_rig.ts` and `harness/window_host_connection_reuse.ts` take only names that stay in `requests.ts`, and do not change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

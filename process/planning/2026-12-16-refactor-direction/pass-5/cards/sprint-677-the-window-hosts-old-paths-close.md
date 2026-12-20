---
id: 677
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 677 — the window host's old paths close

## scope

In substrate-ui, `electron/window_host/main.ts` and `electron/window_host/requests.ts` stop exporting the names that moved, because nothing imports them there any more, and the opening text of `requests.ts` says what the file holds now.

## prerequisites

- 660 (leaves `main.ts` as quoted here)
- 672, 673, 674, 675, 676 (move the importers; 675 leaves `requests.ts` as quoted here)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/window_host/main.ts`
- `electron/window_host/requests.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each name of the window host is exported by one module, the one that declares it.

## artifact contract

### Files created

- none

### Files modified

- `electron/window_host/main.ts`
- `electron/window_host/requests.ts`

### Edits

**`electron/window_host/main.ts`**. Old:

```ts
import { ServiceLink } from "./service_link";

export { movedRequest } from "./moved_routes";
export { NO_DEADLINE_MS } from "./page_link";
export { ServiceLink, routedDaemon, type DaemonLike, type HostPort };

interface ParentPortLike {
```

New:

```ts
import { ServiceLink } from "./service_link";

interface ParentPortLike {
```

**`electron/window_host/requests.ts`**, two edits.

1. The export card 675 left. Old:

```ts
import { SseParser, type SseEvent } from "./sse_parser";

export { Cancelled, SseParser, type SseEvent };

export const REQUEST_SOCKET_COUNT = 16;
```

New:

```ts
import { SseParser, type SseEvent } from "./sse_parser";

export const REQUEST_SOCKET_COUNT = 16;
```

2. The opening text, lines 3–39 at `d2914853`: from `// electron/window_host/requests.ts` to `// sprint 692): this module only produces the typed results they report.` New:

```ts
// The window host's connection to the daemon: every request and stream, sent with Node `http` over
// `daemon.sock` and ended as a typed result.
//
// There are three kinds of connection, each with its own agent, so what one holds never makes
// another wait. Short requests share a keep-alive lane `REQUEST_SOCKET_COUNT` wide. Held requests,
// those with no deadline, have a lane with no cap, because each is a person's act and its answer
// takes minutes by design. Record and event streams each hold a connection of their own while they
// are open.
//
// A connect the daemon refuses is tried again with a growing pause, inside the request's deadline
// and for `CONNECT_RETRY_BOUND_MS` at most. A request that fails with ECONNRESET on a connection
// an earlier one had used, before any byte of its answer, is sent once more on a fresh one: the
// daemon closed the idle connection as the request was sent on it, Node's documented keep-alive
// race.
//
// With `SUBSTRATE_POOL_STATS_DIR` set, the numbers of the lanes and streams are written to
// `host-<pid>.json` in the folder it names.
```

### Content assertions

- `sh -c '! grep -nE "^export .* from |^export \{" electron/window_host/main.ts electron/window_host/requests.ts'`
- `sh -c '! grep -niE "sprint|prototype|stage [0-9]" electron/window_host/main.ts electron/window_host/requests.ts'`
- `sh -c 'test -z "$(wc -l electron/window_host/*.ts | awk "\$2 != \"total\" && \$1 > 500")"'`

### Command exit codes

- `npm run --silent typecheck` returns 0
- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/window_host` returns 0
- `npx prettier --check electron/window_host` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check electron/window_host/main.ts electron/window_host/requests.ts` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `npx tsx harness/run_gates.ts --names window_host_requests,window_host_connection_reuse,window_host_parsing_and_paths,pool_lanes,request_deadlines,search_worker_stall` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11 and 16: a name has one home, and its importers name it.

## done criteria

No module of the window host passes on another's name; every file in the folder is under 500 lines; the folder's six non-window gates pass.

## notes

The text that went told when each behavior came and which prototype measured it. The measurements stand in `WORKING_AGREEMENT.md`, "Node 24.22.0: `http` over a Unix socket", and the rest is in git.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

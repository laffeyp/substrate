---
id: 678
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 678 — the service host's old paths close

## scope

In substrate-ui, `electron/service_host/files.ts` and `electron/service_host/search.ts` stop exporting the names that moved, because nothing imports them there any more, and the opening text of each says what the file holds now.

## prerequisites

- 670, 671 (leave the two files as quoted here)
- 672, 673 (move the importers)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/files.ts`
- `electron/service_host/search.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each name of the service host is exported by one module, the one that declares it.

## artifact contract

### Files created

- none

### Files modified

- `electron/service_host/files.ts`
- `electron/service_host/search.ts`

### Edits

**`electron/service_host/files.ts`**, two edits.

1. The export card 662 left. Old:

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

2. The opening text. What cards 662 and 663 left of it begins with line 3 at `d2914853`, the path of the file, and ends with line 79, the last before the empty line and the imports. All of it goes. New, after the two licence lines:

```ts
// The service host's file service: what a window host asks for over its link, and the answer it
// posts back.
//
// `watch` is answered by the bytes of the daemon's event stream (`watch.ts`). `read` names a route
// and is answered by the group that holds it: `read.ts` and `lines.ts` a file, `listing.ts` the
// names of a workspace, `git.ts` its changes, `search_worker_pool.ts` a search or a replace,
// `write.ts` a save. `cancel` ends either.
//
// The host answers a read only as the daemon would. Where a group has no answer, the host posts
// `refused`, and the window host asks the daemon, which gives the refusal its own text, status and
// trace. What a success reports goes to main, which writes the trace.
```

**`electron/service_host/search.ts`**, two edits.

1. The exports. Old:

```ts
import { Pacer, pyLines, readText, under } from "./search_text";

export { compileQuery, spansOf };
export type { SearchJob, SearchReport };
export type { SearchRunner } from "./search_job";
export { SearchWorkers, searchWorkers, type SearchWorkerStats } from "./search_worker_pool";
```

New:

```ts
import { Pacer, pyLines, readText, under } from "./search_text";
```

2. The opening text, lines 3–36 at `d2914853`: from `// electron/service_host/search.ts` to the last line before the imports. New:

```ts
// The file service's search: the lines of a workspace's files that match, and the files and folders
// whose path does. It also runs a job of either kind, a search or a replace, on the thread that
// calls it.
//
// The answer is the daemon's (`daemon/workspace/search.py` `workspace_search`), with ranges in
// UTF-16 units. The walk is `listing.ts`'s with the search's include and exclude globs, and an
// unsaved text the request carries is searched in place of the file on disk. A null answer is the
// daemon's to give: a query that does not compile, or a form the host cannot show it reads as
// Python does.
```

### Content assertions

- `sh -c '! grep -nE "^export .* from |^export (type )?\{" electron/service_host/files.ts electron/service_host/search.ts'`
- `sh -c '! grep -niE "sprint|stage [0-9]" electron/service_host/files.ts electron/service_host/search.ts'`
- `sh -c 'test -z "$(wc -l electron/service_host/*.ts | awk "\$2 != \"total\" && \$1 > 500")"'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/service_host` returns 0
- `npx prettier --check electron/service_host` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check electron/service_host/files.ts electron/service_host/search.ts` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `npx tsx --test electron/main/__tests__/service_write_mode.spec.ts` returns 0
- `npx tsx harness/run_gates.ts --names search_worker_pool,search_worker_stall` returns 0
- `UV_PROJECT_ENVIRONMENT=/tmp/python314-app uv sync --locked --project ../substrate --python 3.14.4 --extra examples --extra openai-compat` returns 0
- `UV_PYTHON=3.14.4 UV_NO_SYNC=1 UV_PROJECT_ENVIRONMENT=/tmp/python314-app npx tsx harness/run_gates.ts --names file_service_parity` returns 0, in about 90 seconds

## observation contract

None; the card changes no behavior.

## rules

- 11 and 16: a name has one home, and its importers name it.

## done criteria

No module of the service host passes on another's name; every file in the folder has 500 lines or fewer; the folder's three non-window gates pass.

## notes

`listing.ts` has exactly 500 lines, which the size check allows, and does not change.

The text that went told when each route came. What it said of each route stands in the opening text of the module that answers it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

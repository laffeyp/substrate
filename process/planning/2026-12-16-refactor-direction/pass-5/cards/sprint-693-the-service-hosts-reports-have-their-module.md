---
id: 693
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 693 — the service host's reports have their module

*Committed in substrate-ui.*

## scope

What main does with a report of the service host moves from `src/main/application.ts` to the new `src/main/hosts/service_reports.ts`: which tag it names, the check of each field, and the record main writes for it. `application.ts` hands `noteServiceReport` to the host and holds no writer.

## prerequisites

- 691, 692 (leave `application.ts` as quoted here)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `src/main/application.ts`
- `src/main/hosts/host_supervisor.ts`, the type `HostSurroundings`
- `src/main/trace/trace.ts`, `traceEmit`
- `eslint.config.mjs`, `nothingRunsAtImport`

## signal contract

### Emits

- none new. Main writes as before, for the service host: `FILES_WATCH_OPENED`, `FILES_WATCH_CLOSED`, `FILE_READ`, `FILE_LINES_READ`, `FILE_BYTES_READ`, `FILES_LISTED`, `FILES_LISTED_ALL`, `FILES_FOUND`, `DIFF_READ`, `FILES_SEARCHED`, `FILES_REPLACE_PREPARED`, `FILE_WRITTEN`

### Consumes

- the files under `context_files`

### Invariants

- A report is dropped in the cases it is dropped today: its type is not `trace`, its window is no number, its payload has no `session_id` that is a string, its tag is none of the twelve, or a field fails its check.
- Each field's check is the one it has, no stricter and no looser. The watch's `files` and `change_events` ask for a number, the other counts for a safe integer of 0 or more.
- Each record holds the same fields in the same order, under the same window.
- The module runs nothing when it loads.

## artifact contract

### Files created

- `src/main/hosts/service_reports.ts`

### Files modified

- `src/main/application.ts`
- `eslint-suppressions.json`: the entry of `application.ts` goes with the names `m` and `p` it held
- `WORKING_AGREEMENT.md`: the row of the composition root, and one new row

### Edits

1. **`src/main/hosts/service_reports.ts`**, the whole file:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The service host's reports, written to main's trace. A report names a tag of the file service, a
// window and a payload; one whose tag or fields are not what the vocabulary says is dropped.

import {
  DiffReadBase,
  FileReadEncoding,
  FilesReplacePreparedScope,
  FileWrittenEncoding,
  FileWrittenWritten,
  Signal,
} from "../../shared/signals.gen";
import { traceEmit } from "../trace/trace";

type Fields = Record<string, unknown>;
type Write = (windowId: number, sessionId: string, fields: Fields) => void;

const WRITES = new Map<unknown, Write>([
  [Signal.FILES_WATCH_OPENED, writeWatchOpened],
  [Signal.FILES_WATCH_CLOSED, writeWatchClosed],
  [Signal.FILE_READ, writeFileRead],
  [Signal.FILE_LINES_READ, writeLinesRead],
  [Signal.FILE_BYTES_READ, writeBytesRead],
  [Signal.FILES_LISTED, writeFilesListed],
  [Signal.FILES_LISTED_ALL, writeFilesListedAll],
  [Signal.FILES_FOUND, writeFilesFound],
  [Signal.DIFF_READ, writeDiffRead],
  [Signal.FILES_SEARCHED, writeFilesSearched],
  [Signal.FILES_REPLACE_PREPARED, writeReplacePrepared],
  [Signal.FILE_WRITTEN, writeFileWritten],
]);

export function noteServiceReport(message: unknown) {
  const report = message as {
    type?: unknown;
    window?: unknown;
    name?: unknown;
    payload?: unknown;
  } | null;
  if (!report || report.type !== "trace" || typeof report.window !== "number") return;
  const fields = (report.payload ?? {}) as Fields;
  if (typeof fields.session_id !== "string") return;
  WRITES.get(report.name)?.(report.window, fields.session_id, fields);
}

const isFlag = (value: unknown): value is boolean => typeof value === "boolean";
const isCount = (value: unknown): value is number =>
  typeof value === "number" && Number.isSafeInteger(value) && value >= 0;
const isFileReadEncoding = (value: unknown): value is FileReadEncoding =>
  Object.values<unknown>(FileReadEncoding).includes(value);
const isDiffReadBase = (value: unknown): value is DiffReadBase =>
  Object.values<unknown>(DiffReadBase).includes(value);
const isReplaceScope = (value: unknown): value is FilesReplacePreparedScope =>
  Object.values<unknown>(FilesReplacePreparedScope).includes(value);
const isFileWrittenWritten = (value: unknown): value is FileWrittenWritten =>
  Object.values<unknown>(FileWrittenWritten).includes(value);
const isFileWrittenEncoding = (value: unknown): value is FileWrittenEncoding =>
  Object.values<unknown>(FileWrittenEncoding).includes(value);

function writeWatchOpened(windowId: number, sessionId: string, fields: Fields) {
  const { files, truncated } = fields;
  if (typeof files === "number" && isFlag(truncated))
    traceEmit(Signal.FILES_WATCH_OPENED, { session_id: sessionId, files, truncated }, windowId);
}

function writeWatchClosed(windowId: number, sessionId: string, fields: Fields) {
  const { change_events } = fields;
  if (typeof change_events === "number")
    traceEmit(Signal.FILES_WATCH_CLOSED, { session_id: sessionId, change_events }, windowId);
}

function writeFileRead(windowId: number, sessionId: string, fields: Fields) {
  const { bytes, encoding } = fields;
  if (isCount(bytes) && isFileReadEncoding(encoding))
    traceEmit(Signal.FILE_READ, { session_id: sessionId, bytes, encoding }, windowId);
}

function writeLinesRead(windowId: number, sessionId: string, fields: Fields) {
  const { from, count } = fields;
  if (isCount(from) && isCount(count))
    traceEmit(Signal.FILE_LINES_READ, { session_id: sessionId, from, count }, windowId);
}

function writeBytesRead(windowId: number, sessionId: string, fields: Fields) {
  const { offset, length } = fields;
  if (isCount(offset) && isCount(length))
    traceEmit(Signal.FILE_BYTES_READ, { session_id: sessionId, offset, length }, windowId);
}

function writeFilesListed(windowId: number, sessionId: string, fields: Fields) {
  const { entries } = fields;
  if (isCount(entries))
    traceEmit(Signal.FILES_LISTED, { session_id: sessionId, entries }, windowId);
}

function writeFilesListedAll(windowId: number, sessionId: string, fields: Fields) {
  const { files, truncated, unreadable } = fields;
  if (isCount(files) && isFlag(truncated) && isCount(unreadable))
    traceEmit(
      Signal.FILES_LISTED_ALL,
      { session_id: sessionId, files, truncated, unreadable },
      windowId,
    );
}

function writeFilesFound(windowId: number, sessionId: string, fields: Fields) {
  const { fuzzy, name_length, files, folders, truncated, unreadable } = fields;
  if (
    !isFlag(fuzzy) ||
    !isFlag(truncated) ||
    !isCount(name_length) ||
    !isCount(files) ||
    !isCount(folders) ||
    !isCount(unreadable)
  )
    return;
  traceEmit(
    Signal.FILES_FOUND,
    { session_id: sessionId, fuzzy, name_length, files, folders, truncated, unreadable },
    windowId,
  );
}

function diffReadExtra(fields: Fields): { hunks?: number; repositories?: number } | null {
  const { hunks, repositories } = fields;
  if (hunks !== undefined && repositories !== undefined) return null;
  if (hunks !== undefined) return isCount(hunks) ? { hunks } : null;
  if (repositories !== undefined) return isCount(repositories) ? { repositories } : null;
  return {};
}

function writeDiffRead(windowId: number, sessionId: string, fields: Fields) {
  const { base, files } = fields;
  const extra = diffReadExtra(fields);
  if (isDiffReadBase(base) && isCount(files) && extra !== null)
    traceEmit(Signal.DIFF_READ, { session_id: sessionId, base, files, ...extra }, windowId);
}

const isSearchFlags = (
  fields: Fields,
): fields is Record<"regex" | "word" | "truncated", boolean> =>
  isFlag(fields.regex) && isFlag(fields.word) && isFlag(fields.truncated);
const isSearchCounts = (
  fields: Fields,
): fields is Record<"files" | "lines" | "matches" | "buffers" | "unreadable" | "names", number> =>
  isCount(fields.files) &&
  isCount(fields.lines) &&
  isCount(fields.matches) &&
  isCount(fields.buffers) &&
  isCount(fields.unreadable) &&
  isCount(fields.names);

function writeFilesSearched(windowId: number, sessionId: string, fields: Fields) {
  if (!isSearchFlags(fields) || !isSearchCounts(fields)) return;
  traceEmit(
    Signal.FILES_SEARCHED,
    {
      session_id: sessionId,
      regex: fields.regex,
      word: fields.word,
      files: fields.files,
      lines: fields.lines,
      matches: fields.matches,
      truncated: fields.truncated,
      buffers: fields.buffers,
      unreadable: fields.unreadable,
      names: fields.names,
    },
    windowId,
  );
}

function writeReplacePrepared(windowId: number, sessionId: string, fields: Fields) {
  const { scope, files, replaced } = fields;
  if (isReplaceScope(scope) && isCount(files) && isCount(replaced))
    traceEmit(
      Signal.FILES_REPLACE_PREPARED,
      { session_id: sessionId, scope, files, replaced },
      windowId,
    );
}

function writeFileWritten(windowId: number, sessionId: string, fields: Fields) {
  const { bytes, created, written, seq, encoding } = fields;
  if (
    !isCount(bytes) ||
    !isFlag(created) ||
    !isFileWrittenWritten(written) ||
    !isFileWrittenEncoding(encoding)
  )
    return;
  if (seq !== null && !isCount(seq)) return;
  traceEmit(
    Signal.FILE_WRITTEN,
    { session_id: sessionId, bytes, created, written, seq, encoding },
    windowId,
  );
}
```

2. **`src/main/application.ts`**, three edits.

The imports of the hosts. Old:

```ts
import { forkServiceHost } from "./hosts/service_host";
```

New:

```ts
import { forkServiceHost } from "./hosts/service_host";
import { noteServiceReport } from "./hosts/service_reports";
```

The names of the vocabulary. Old:

```ts
import {
  Signal,
  AppQuitRequestedCause,
  DiffReadBase,
  FileReadEncoding,
  FileWrittenEncoding,
  FileWrittenWritten,
  FilesReplacePreparedScope,
  ServiceHostStartedReason,
  WindowOpenedCause,
} from "../shared/signals.gen";
```

New:

```ts
import {
  Signal,
  AppQuitRequestedCause,
  ServiceHostStartedReason,
  WindowOpenedCause,
} from "../shared/signals.gen";
```

The writers: every line from `function noteServiceReport(message: unknown) {` to the closing brace of `writeWatchOpened`, above `export function startApplication() {`, goes. What stands between `hostSurroundings` and `startApplication` is then one empty line:

```ts
const hostSurroundings = (): HostSurroundings => ({
  storeEnvironment: STORE_ENV,
  windowOf,
  quitting: quitNoted,
  onServiceReport: noteServiceReport,
});

export function startApplication() {
```

3. **`eslint-suppressions.json`**. The entry of `application.ts` goes: its 13 short names were the parameters of the writers.

```
npx eslint src/main/application.ts --prune-suppressions
```

4. **`WORKING_AGREEMENT.md`**. In the row "Electron main: the composition root". Old:

```
The order of boot and everything main registers or runs at start. Until the cards that move them, it still holds `STORE_ENV` and the writers of the service host's file-service reports (`noteServiceReport` and the `write*` functions). |
```

New:

```
The order of boot and everything main registers or runs at start. |
```

A new row after "Electron main: the service host":

```
| Electron main: the service host's reports | `src/main/hosts/service_reports.ts` | Which file-service tags main writes for the service host, each field of a report checked against the vocabulary before the record is written; a report that fails is dropped. Owns no state; `noteServiceReport` is handed to the host through `HostSurroundings`. |
```

5. The format, and the new file known to git:

```
npx prettier --write --log-level warn src/main/hosts/service_reports.ts src/main/application.ts
git add src/main/hosts/service_reports.ts
```

### Content assertions

- `sh -c 'test "$(grep -cE "^  \[Signal\.[A-Z_]+, write[A-Za-z]+\],$" src/main/hosts/service_reports.ts)" -eq 12'`
- `sh -c 'test "$(grep -oE "traceEmit\($|traceEmit\(Signal" src/main/hosts/service_reports.ts | wc -l)" -eq 12'`
- `sh -c '! grep -nE "function write|isCount|isFlag|function noteServiceReport" src/main/application.ts'`
- `sh -c '! grep -n "src/main/application.ts" eslint-suppressions.json'`
- `sh -c 'test "$(grep -c "src/main/hosts/service_reports.ts" WORKING_AGREEMENT.md)" -eq 1'`

### Command exit codes

- `npm run build` returns 0
- `npm run --silent signals` returns 0: each of the twelve tags still has its call
- `npm run --silent cycles` returns 0
- `npx prettier --check src/main/hosts/service_reports.ts src/main/application.ts` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check src/main/hosts/service_reports.ts` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `npx tsx harness/run_gates.ts --names main_import_clean,workspace_files_signals` returns 0, after `npm run build`

## observation contract

`workspace_files_signals` opens the built app in a hidden window on a workspace and reads the file service's tags from the trace. For the close of the pass, the gates that read the other tags from `main.jsonl`: `editor_search`, `editor_tree`, `editor_tree_find`, `editor_quick_open`, `editor_dots`, `editor_any_size`, `editor_edit_any_file`, `editor_inspector`.

## rules

- 11: which reports main accepts, and what it writes for each, is one decision behind `noteServiceReport`.
- 13: the chain of tests on the tag is a table, as the standard's example has it. It is a `Map`, so a name that is no tag finds nothing.
- 14: each function checks one tag's fields and writes one record.
- 12: `traceEmit` and the generated enums are used as they are.

## done criteria

`application.ts` holds the order of the start and no writer, and the service host's twelve tags are written as before.

## notes

The module's name and place are the project's own: row 13 of `process/planning/2026-12-10-master-refactor/layers/PLAN-2026-12-10-master-refactor-electron-main.md` gives `hosts/service_reports.ts`, "which file-service tags main writes for the service host, each payload checked field by field". That plan also asks main to refuse a report for a window it did not create. That is a stricter check, so it is not done here.

`Fields` takes the place of the parameter `p`, and a destructuring the place of `p.bytes` and its like. The conditions are the same ones.

`writeDiffRead` works out `extra` before it looks at `base` and `files`. `diffReadExtra` reads two fields and changes nothing, so the order cannot be seen.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two code files, one concept.

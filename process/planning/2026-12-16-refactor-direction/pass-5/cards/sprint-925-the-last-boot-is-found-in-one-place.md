---
id: 925
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 925 — the last boot of a launch is found in one place

*Committed in substrate-ui.*

## scope

In `harness/library/trace_reading.ts`, `latestBoot` alone finds the folder of a launch's last boot, and `traceRecords` alone reads one of its files whole. `traceFolder`, a second copy of `latestBoot` that no other file imports, goes. Every function that other files import keeps its name, its arguments, its result and its errors.

## prerequisites

- 691 (moves `signals.gen.ts`, which this file imports)
- 876

## context_files

- `../standards/python-form.md`, rules 11, 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `harness/library/trace_reading.ts`, as card 691 leaves it: its import reads `"../../src/shared/signals.gen"`
- `harness/library/trace_reading.spec.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `writtenRecords` still answers an empty list for a launch with no trace folder and for a file that is not there. `wallsOf` and `openedWindows` still answer one for a trace that cannot be read. Every other reader still throws there.
- `windowRecords` and `writtenRecords` still read line by line, so a trace of 600 MB is read.

## artifact contract

### Files created

- none

### Files modified

- `harness/library/trace_reading.ts`
- `harness/library/trace_reading.spec.ts`

### Edits

1. **`harness/library/trace_reading.ts`**.

`traceFolder`, `writtenRecords` and `traceRecords`. Old:

```ts
export function traceFolder(state: string): string {
  const traces = join(state, "electron", "logs", "traces");
  return join(traces, readdirSync(traces).sort().pop() as string);
}

export function writtenRecords<T>(launch: { state: string }, file: string): T[] {
  const traces = join(launch.state, "electron", "logs", "traces");
  if (!existsSync(traces)) return [];
  const path = join(traces, readdirSync(traces).sort().pop() as string, file);
  if (!existsSync(path)) return [];
```

New:

```ts
function tracesFolder(state: string): string {
  return join(state, "electron", "logs", "traces");
}

export function latestBoot(state: string): string {
  const traces = tracesFolder(state);
  return join(traces, readdirSync(traces).sort().pop() as string);
}

export function writtenRecords<T>(launch: { state: string }, file: string): T[] {
  if (!existsSync(tracesFolder(launch.state))) return [];
  const path = join(latestBoot(launch.state), file);
  if (!existsSync(path)) return [];
```

Old:

```ts
  const text = readFileSync(join(traceFolder(state), file), "utf8");
  return text
    .split("\n")
```

New:

```ts
  return readFileSync(join(latestBoot(state), file), "utf8")
    .split("\n")
```

In `brokenPayloads`. Old:

```ts
  const traces = join(state, "electron", "logs", "traces");
  if (!existsSync(traces)) return [];
  const out: BrokenPayload[] = [];
```

New:

```ts
  const traces = tracesFolder(state);
  if (!existsSync(traces)) return [];
  const out: BrokenPayload[] = [];
```

In `windowRecords`. Old:

```ts
  const traces = join(launch.state, "electron", "logs", "traces");
  const boots = existsSync(traces) ? readdirSync(traces).sort() : [];
```

New:

```ts
  const traces = tracesFolder(launch.state);
  const boots = existsSync(traces) ? readdirSync(traces).sort() : [];
```

In `bootedPayload`. Old:

```ts
  const traces = join(state, "electron", "logs", "traces");
  const boot = readdirSync(traces).sort().pop()!;
  let payload: Record<string, unknown> | undefined;
  forEachJsonlLine(join(traces, boot, "main.jsonl"), (line) => {
```

New:

```ts
  let payload: Record<string, unknown> | undefined;
  forEachJsonlLine(join(latestBoot(state), "main.jsonl"), (line) => {
```

`latestBoot`, where it stood, below `buildKind`, goes. Old:

```ts
export function latestBoot(state: string): string {
  const traces = join(state, "electron", "logs", "traces");
  return join(traces, readdirSync(traces).sort().pop() as string);
}
export interface MainRec<K extends Signal = Signal> {
```

New:

```ts
export interface MainRec<K extends Signal = Signal> {
```

`mainRecords`. Old:

```ts
  const traces = join(launch.state, "electron", "logs", "traces");
  const boot = readdirSync(traces).sort().pop() as string;
  return readFileSync(join(traces, boot, "main.jsonl"), "utf8")
    .split("\n")
    .filter(Boolean)
    .map((line) => JSON.parse(line) as MainRec);
```

New:

```ts
  return traceRecords<MainRec>(launch.state, "main.jsonl");
```

In `wallsOf`. Old:

```ts
    text = readFileSync(join(traceFolder(launch.state), file), "utf8");
```

New:

```ts
    text = readFileSync(join(latestBoot(launch.state), file), "utf8");
```

In `openedWindows`. Old:

```ts
    text = readFileSync(join(traceFolder(launch.state), "main.jsonl"), "utf8");
```

New:

```ts
    text = readFileSync(join(latestBoot(launch.state), "main.jsonl"), "utf8");
```

In `fileServiceRecords`. Old:

```ts
  const traces = join(launch.state, "electron", "logs", "traces");
  const boot = readdirSync(traces).sort().pop() as string;
  const wanted = new Set<string>(names.map(String));
  return ["server.jsonl", "main.jsonl"]
    .flatMap((file) =>
      readFileSync(join(traces, boot, file), "utf8")
        .split("\n")
        .filter(Boolean)
        .map((line) => JSON.parse(line) as TraceRecord),
    )
```

New:

```ts
  const wanted = new Set<string>(names.map(String));
  return ["server.jsonl", "main.jsonl"]
    .flatMap((file) => traceRecords<TraceRecord>(launch.state, file))
```

2. **`harness/library/trace_reading.spec.ts`**. The imports. Old:

```ts
import { closeSync, mkdirSync, openSync, writeSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import { scratchDir } from "./scratch_folders";
import { windowRecords } from "./trace_reading";
```

New:

```ts
import { closeSync, mkdirSync, openSync, writeFileSync, writeSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import { Signal } from "../../src/shared/signals.gen";
import { scratchDir } from "./scratch_folders";
import {
  fileServiceRecords,
  latestBoot,
  mainRecords,
  windowRecords,
  writtenRecords,
} from "./trace_reading";
```

After `stateWithBoot`, a new helper:

```ts
function stateWithTraces(boots: Record<string, Record<string, object[]>>): string {
  const state = scratchDir("trace-reading-");
  for (const [boot, files] of Object.entries(boots)) {
    const folder = join(state, "electron", "logs", "traces", boot);
    mkdirSync(folder, { recursive: true });
    for (const [file, records] of Object.entries(files))
      writeFileSync(
        join(folder, file),
        records.map((record) => `${JSON.stringify(record)}\n`).join(""),
      );
  }
  return state;
}
```

At the end of the file, three tests:

```ts

void test("the records of a launch come from its last boot", () => {
  const state = stateWithTraces({
    "boot-1": { "main.jsonl": [{ name: "FIRST" }] },
    "boot-2": { "main.jsonl": [{ name: "SECOND" }] },
  });
  assert.equal(latestBoot(state), join(state, "electron", "logs", "traces", "boot-2"));
  assert.deepEqual(mainRecords({ state }), [{ name: "SECOND" }]);
  assert.deepEqual(writtenRecords({ state }, "main.jsonl"), [{ name: "SECOND" }]);
});

void test("fileServiceRecords joins the server's records and main's in the order of their times", () => {
  const read = { name: String(Signal.FILE_READ), wall: "2026-01-01T00:00:02Z", payload: {} };
  const listed = { name: String(Signal.FILES_LISTED), wall: "2026-01-01T00:00:01Z", payload: {} };
  const other = { name: "OTHER", wall: "2026-01-01T00:00:00Z", payload: {} };
  const state = stateWithTraces({
    "boot-1": { "server.jsonl": [read, other], "main.jsonl": [listed] },
  });
  assert.deepEqual(fileServiceRecords({ state }, [Signal.FILE_READ, Signal.FILES_LISTED]), [
    listed,
    read,
  ]);
});

void test("writtenRecords is empty when the launch wrote no such file", () => {
  assert.deepEqual(writtenRecords({ state: scratchDir("trace-reading-") }, "main.jsonl"), []);
  const state = stateWithTraces({ "boot-1": {} });
  assert.deepEqual(writtenRecords({ state }, "main.jsonl"), []);
});
```

3. The format: `npx prettier --write --log-level warn harness/library/trace_reading.ts harness/library/trace_reading.spec.ts`

The three tests hold on the old module too. Run them after step 2 and before step 1, and again after it.

### Content assertions

- `sh -c 'test "$(grep -c "\"electron\", \"logs\", \"traces\"" harness/library/trace_reading.ts)" -eq 1'`
- `sh -c 'test "$(grep -c "sort().pop()" harness/library/trace_reading.ts)" -eq 1'`
- `sh -c '! git grep -nw "traceFolder" -- harness'`

### Command exit codes

Each returns 0:

- `npx tsx --test harness/library/trace_reading.spec.ts harness/library/launch.spec.ts`
- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/library/trace_reading.ts harness/library/trace_reading.spec.ts`
- `npx prettier --check harness/library/trace_reading.ts harness/library/trace_reading.spec.ts`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/library/trace_reading.ts harness/library/trace_reading.spec.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

For the close of the pass: the set `electron`, whose gates read their traces through this module and print the same lines and verdicts as before.

## rules

- 12: one function finds the boot, one reads a file of it. The module's own `forEachJsonlLine` stays for the files that may be large.
- 21: each test states one behavior and reads a trace written for it.

## done criteria

The path of the trace folder and the choice of the last boot are each written once, and the spec holds what the readers answer.

## notes

Many gates of `harness/shakeout/` still work out the same folder in a line of their own. The deck counts them under "Found and left".

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] Two files, one concept.

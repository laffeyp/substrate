---
id: 929
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 929 — the crash gate reads main's trace with the library

*Committed in substrate-ui.*

## scope

`harness/shakeout/renderer_crash_recovery.ts` reads `main.jsonl` with `traceRecords` of `harness/library/trace_reading.ts`, and its own reader goes. Its description tells no history.

## prerequisites

- 876, 925 (leaves `traceRecords` as the one reader of a whole trace file)

## context_files

- `../standards/python-form.md`, rules 8 and 12
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/shakeout/renderer_crash_recovery.ts`
- `harness/library/trace_reading.ts`, as card 925 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The gate takes the same steps, asks the same of the four records, and prints and returns what it did.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/renderer_crash_recovery.ts`

### Edits

1. Line 3. Old: `// Sprint 528 — renderer crash recovery gate.` New:

```ts
// The window comes back after its renderer dies.
```

2. The imports. Old:

```ts
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { _electron as electron, type ElectronApplication } from "playwright";
import { bindPaneAsUser } from "../library/binding";
import { launchArgs } from "../library/launch";
import { waitForApp } from "../library/window_reading";
```

New:

```ts
import { _electron as electron, type ElectronApplication } from "playwright";
import { bindPaneAsUser } from "../library/binding";
import { launchArgs } from "../library/launch";
import { traceRecords } from "../library/trace_reading";
import { waitForApp } from "../library/window_reading";
```

3. The function `mainRecords` goes, whole, with the empty line below it. Old:

```ts
function mainRecords(state: string): MainRecord[] {
  const traces = join(state, "electron", "logs", "traces");
  const boot = readdirSync(traces).sort().pop()!;
  return readFileSync(join(traces, boot, "main.jsonl"), "utf8")
    .split("\n")
    .filter(Boolean)
    .map((line) => JSON.parse(line) as MainRecord);
}
```

4. In `main`. Old: `    const records = mainRecords(launch.state);` New:

```ts
    const records = traceRecords<MainRecord>(launch.state, "main.jsonl");
```

### Content assertions

- `sh -c '! grep -nEi "sprint|readdirSync|function mainRecords" harness/shakeout/renderer_crash_recovery.ts'`
- `sh -c 'test "$(grep -c "not in trace" harness/shakeout/renderer_crash_recovery.ts)" -eq 4'`

### Command exit codes

Each returns 0:

- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/shakeout/renderer_crash_recovery.ts`
- `npx prettier --check harness/shakeout/renderer_crash_recovery.ts`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/renderer_crash_recovery.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`
- `npx tsx --test harness/library/trace_reading.spec.ts`

## observation contract

For the close of the pass: `npx tsx harness/run_gates.ts --names renderer_crash_recovery`. Its line `ok` names the four records in their order, as before, and it exits 0.

## rules

- 8: the description says what the gate checks, with no sprint.
- 12: `traceRecords` exists and is the same reader.

## done criteria

The gate declares no reader of a trace.

## notes

`mainRecords` of the library is not used here, because its records are named by the enum `Signal` and this gate compares plain words.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] One file, one concept.

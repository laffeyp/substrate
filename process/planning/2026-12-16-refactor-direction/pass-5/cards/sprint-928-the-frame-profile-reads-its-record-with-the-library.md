---
id: 928
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 928 — the frame profile reads its record with the library

*Committed in substrate-ui.*

## scope

`harness/shakeout/fold_frame_profile.ts` describes its record, takes a quantile and waits with the functions `harness/library/` holds, and its own copies go. Its description tells no history.

## prerequisites

- 691, 821 (change the paths this file names)
- 876

## context_files

- `../standards/python-form.md`, rules 8 and 12
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/shakeout/fold_frame_profile.ts`, as card 821 leaves it
- `harness/library/long_record_build.ts`, `describeRecord`
- `harness/library/statistics.ts`, `nearestRank`
- `harness/library/step_verdicts.ts`, `sleep`
- `harness/library/fold_frame_profile.spec.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The tool reads the same variables, prints the same lines, returns the same codes, and saves its profile under `runs/packaged/sprint-724-<stamp>-<view>/`, where `fold_frame_profile.spec.ts` looks for it.
- `describeRecord` of the library works out `sessionId` and `envelopes` as the copy does, and returns five more fields this tool does not read.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/fold_frame_profile.ts`
- `eslint-suppressions.json`, by ESLint's own command

### Edits

1. The comment below the two license lines goes, whole, down to the first empty line. New:

```ts
// One frame of a long session's fold, profiled. The controller folds a live stream a frame at a
// time (`RunController.drainBatch`, src/renderer/controller/run_controller.ts); this tool opens the
// long session's record in pane 1 (the record harness/shakeout/drawing_thread_free.ts builds and
// keeps, DRAWFREE_RECORD=<folder>), waits for the whole record to be folded, then feeds
// PROFILE_FRAMES frames of FRAME_CHUNKS live envelopes (a tool call, its streaming chunks, its
// result and a reply) one frame at a time under Chromium's CPU profiler (the Profiler domain over
// Playwright's CDP session). The pane is the focused, drawn one, so a frame includes the listeners
// and the transcript's React render and commit, which the tool waits for (an animation frame, then
// a macrotask). It prints each frame's time from the first envelope's arrival to that draw, and the
// profile's functions by self time and by time on the stack.
//
// PROFILE_VIEW=<view> opens one of the views that read the focused pane's whole record before the
// frames run, so a frame includes that view's listeners and render (the views are named in
// library/long_pane_views.ts). Without PROFILE_VIEW the profile is of the transcript alone.
//
// PROFILE_COLLECT=1 collects garbage before the frames and prints the heap before and after. After
// the frames the tool prints the browser's own account of them (layouts, style recalculations,
// script and task time, heap).
//
// The profile names functions only in an unminified bundle: `npx vite build --minify false` first.
// Exit 0 prints the report; 2 means it could not run. SHAKEOUT_APP=<Substrate.app> is not used; the
// app runs from source. It reads no setting from the user's folders: the launch's state is a
// scratch folder holding a copy of the record's `sessions/`.
```

2. The imports. Old:

```ts
import { cpSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { _electron as electron, type Page } from "playwright";
import { forEachJsonlLine } from "../library/trace_reading";
import { launchArgs } from "../library/launch";
import { runFolder } from "../library/run_folder";
import { waitForApp, waitForExpression } from "../library/window_reading";
import { openView, VIEWS, type View } from "../library/long_pane_views";
```

New:

```ts
import { cpSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { _electron as electron, type Page } from "playwright";
import { launchArgs } from "../library/launch";
import { runFolder } from "../library/run_folder";
import { waitForApp, waitForExpression } from "../library/window_reading";
import { openView, VIEWS, type View } from "../library/long_pane_views";
import { describeRecord } from "../library/long_record_build";
import { nearestRank } from "../library/statistics";
import { sleep } from "../library/step_verdicts";
```

3. The function `describeRecord` goes, whole, from `function describeRecord(dir: string): { sessionId: string; envelopes: number } {` to its closing brace and the empty line below it.

4. Old:

```ts
const sleep = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));
const fmt = (value: number): string => String(Math.round(value * 100) / 100);
const nearest = (sorted: number[], q: number): number =>
  sorted[Math.min(sorted.length - 1, Math.ceil(q * sorted.length) - 1)];
```

New:

```ts
const fmt = (value: number): string => String(Math.round(value * 100) / 100);
```

5. In `main`, in the line that prints the frame's times, `nearest(sorted, 0.5)` becomes `nearestRank(sorted, 0.5)` and `nearest(sorted, 0.9)` becomes `nearestRank(sorted, 0.9)`.

6. The held count of short names falls: `npx eslint --prune-suppressions harness/shakeout/fold_frame_profile.ts`

### Content assertions

- `sh -c '! grep -nE "function describeRecord|const (sleep|nearest) =" harness/shakeout/fold_frame_profile.ts'`
- `sh -c 'test "$(grep -ciE "sprint|card [0-9]" harness/shakeout/fold_frame_profile.ts)" -eq 1'`, the folder `sprint-724`, which is the artifact's name
- `sh -c 'test "$(grep -o "nearestRank(sorted" harness/shakeout/fold_frame_profile.ts | wc -l)" -eq 2'`

### Command exit codes

Each returns 0:

- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/shakeout/fold_frame_profile.ts`
- `npx prettier --check harness/shakeout/fold_frame_profile.ts eslint-suppressions.json`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/fold_frame_profile.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`
- `npx tsx --test harness/library/fold_frame_profile.spec.ts`
- `sh -c 'env -u DRAWFREE_RECORD npx tsx harness/shakeout/fold_frame_profile.ts 2>&1 | grep -q "DRAWFREE_RECORD=<a record folder drawing_thread_free kept> is required"'`

## observation contract

The tool is of kind `measurement` and is not run for a pass. With a record that `drawing_thread_free` kept, `DRAWFREE_RECORD=<folder> npx tsx --test harness/library/fold_frame_profile.spec.ts` runs it whole.

## rules

- 8: the description names no sprint and no card.
- 12: the three functions exist in the library.

## done criteria

The tool declares no helper the library holds.

## notes

For an empty list `nearestRank` gives `NaN` and the copy gave `undefined`; `fmt` prints both as `NaN`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract says why nothing runs at the close.
- [x] One file, one concept.

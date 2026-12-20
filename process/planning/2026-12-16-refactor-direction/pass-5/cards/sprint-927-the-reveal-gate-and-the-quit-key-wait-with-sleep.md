---
id: 927
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 927 — the reveal's gate and the quit key wait with `sleep`

*Committed in substrate-ui.*

## scope

`harness/shakeout/reveal_timing.ts` and `harness/measurements/quit_key_latency.ts` wait with `sleep` of `harness/library/step_verdicts.ts`, and their own copies of it go. Their descriptions tell no history.

## prerequisites

- 876

## context_files

- `../standards/python-form.md`, rules 8 and 12
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/library/step_verdicts.ts`, `sleep`
- `harness/shakeout/reveal_timing.ts`
- `harness/measurements/quit_key_latency.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every wait has the length it had. Every check, printed line, environment variable and exit code stays.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/reveal_timing.ts`
- `harness/measurements/quit_key_latency.ts`
- `eslint-suppressions.json`, by ESLint's own command

### Edits

1. **`harness/shakeout/reveal_timing.ts`**, lines 3–5. Old:

```ts
// The reveal's visible timing end-to-end: the single-timeline ordering (sprint 04), the three
// display policies (sprint 05), and pause/jump-to-live (sprint 07), driven through the real render
// and rAF.
```

New:

```ts
// The reveal's visible timing end-to-end: the single-timeline ordering, the three display policies,
// and pause/jump-to-live, driven through the real render and rAF.
```

The imports. Old:

```ts
import { launchArgs } from "../library/launch";
import { settled, waitForApp, waitForExpression } from "../library/window_reading";
```

New:

```ts
import { launchArgs } from "../library/launch";
import { sleep } from "../library/step_verdicts";
import { settled, waitForApp, waitForExpression } from "../library/window_reading";
```

Old:

```ts
const num = (win: Page, expr: string): Promise<number> => win.evaluate<number>(expr);
const sleep = (ms: number): Promise<void> => new Promise((r) => setTimeout(r, ms));
```

New:

```ts
const num = (win: Page, expr: string): Promise<number> => win.evaluate<number>(expr);
```

2. **`harness/measurements/quit_key_latency.ts`**, lines 3–4. Old:

```ts
// quit_key_latency.ts — does a real ⌘Q reach the app while its page is busy? (research
// 2026-11-18-window-productionizing r3, § 0.2 "Not yet judged", § 6.)
```

New:

```ts
// Does a real ⌘Q reach the app while its page is busy?
```

The imports. Old:

```ts
import { launchArgs } from "../library/launch";
import { waitForApp, waitForExpression } from "../library/window_reading";
```

New:

```ts
import { launchArgs } from "../library/launch";
import { sleep } from "../library/step_verdicts";
import { waitForApp, waitForExpression } from "../library/window_reading";
```

Old:

```ts
const out = (o: unknown) => console.log(JSON.stringify(o));
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
```

New:

```ts
const out = (o: unknown) => console.log(JSON.stringify(o));
```

3. The held counts of short names fall by one each: `npx eslint --prune-suppressions harness/shakeout/reveal_timing.ts harness/measurements/quit_key_latency.ts`

### Content assertions

- `sh -c '! grep -nE "const sleep =" harness/shakeout/reveal_timing.ts harness/measurements/quit_key_latency.ts'`
- `sh -c '! grep -nEi "sprint|research|§" harness/shakeout/reveal_timing.ts harness/measurements/quit_key_latency.ts'`

### Command exit codes

Each returns 0:

- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/shakeout/reveal_timing.ts harness/measurements/quit_key_latency.ts`
- `npx prettier --check harness/shakeout/reveal_timing.ts harness/measurements/quit_key_latency.ts eslint-suppressions.json`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/reveal_timing.ts harness/measurements/quit_key_latency.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`
- `env -u SUBSTRATE_TEST_DESKTOP npx tsx harness/measurements/quit_key_latency.ts`, which prints its one `SKIP` line and opens nothing

## observation contract

For the close of the pass: `npx tsx harness/run_gates.ts --names reveal_timing`. It prints the same orders, policies and pause as before and exits 0. `quit_key_latency` is of kind `measurement` and is not run for a pass.

## rules

- 8: the descriptions name no sprint and no research paper.
- 12: `sleep` of `step_verdicts.ts` exists and is the same function.

## done criteria

Neither file declares a wait of its own.

## notes

none

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] Two files, one concept.

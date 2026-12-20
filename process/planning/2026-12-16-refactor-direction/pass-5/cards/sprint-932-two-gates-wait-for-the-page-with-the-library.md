---
id: 932
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 932 — two gates wait for the page with the library

*Committed in substrate-ui.*

## scope

`harness/shakeout/message_refused_order.ts` and `harness/shakeout/narrow_text.ts` wait for a value of the page with `untilSettled` of `harness/library/window_reading.ts`, and their two copies of it, named `until`, go. Their descriptions tell no history.

## prerequisites

- 876

## context_files

- `../standards/python-form.md`, rules 8 and 12
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/shakeout/message_refused_order.ts`, `harness/shakeout/narrow_text.ts`
- `harness/library/window_reading.ts`, `untilSettled`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each wait asks the same of the page, with the same limit (15 s where none is given), and fails with the same text. Every check, printed line, screenshot and exit code stays; the screenshots of `narrow_text` still go to `runs/packaged/sprint-461-<stamp>-<source|packaged>/`.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/message_refused_order.ts`
- `harness/shakeout/narrow_text.ts`
- `eslint-suppressions.json`, by ESLint's own command

### Edits

1. **`harness/shakeout/message_refused_order.ts`**, lines 3–7. Old:

```ts
// A refused message stays where it was and its draft comes back (sprint 451; roadmap r13 E10.2;
// ADD-TO-MESSAGE-2026-11-10-r3, the prototype's faults: the Architect saw "what is that", refused,
// refused, "what is this", "what is this"). The deterministic driver. "hello" is sent; then "what
// is this" with a chip naming a path outside the workspace (put in the bar's store: the tree offers
// no such path), which the server refuses (400). These agree:
```

New:

```ts
// A refused message stays where it was and its draft comes back. The deterministic driver. "hello"
// is sent; then "what is this" with a chip naming a path outside the workspace (put in the bar's
// store: the tree offers no such path), which the server refuses (400). These agree:
```

2. **`harness/shakeout/narrow_text.ts`**, lines 3–6. Old:

```ts
// Text in narrow columns wraps, and nothing is cut (sprint 461; roadmap r13 E12; BLACKBOARD
// 2026-11-09 deferred). The deterministic driver, bound to a folder whose name has no break point
// (underscores, no hyphens), so its path is one unbreakable run longer than the column. After
// "hello", in two layouts:
```

New:

```ts
// Text in narrow columns wraps, and nothing is cut. The deterministic driver, bound to a folder
// whose name has no break point (underscores, no hyphens), so its path is one unbreakable run
// longer than the column. After "hello", in two layouts:
```

3. In both files. Old:

```ts
import { settled, waitForApp } from "../library/window_reading";
```

New:

```ts
import { untilSettled, waitForApp } from "../library/window_reading";
```

4. In both files the function `until` goes, whole. Old:

```ts
async function until<T>(
  win: Page,
  what: string,
  read: () => Promise<T>,
  ok: (v: T) => boolean,
  ms = 15_000,
): Promise<T> {
  const deadline = Date.now() + ms;
  let v = await read();
  while (!ok(v) && Date.now() < deadline) {
    await settled(win);
    v = await read();
  }
  if (!ok(v)) throw new Error(`${what}: ${JSON.stringify(v)}`);
  return v;
}
```

5. The calls, and the held counts of short names, which fall:

```
perl -pi -e 's{\bawait until\(}{await untilSettled(}' harness/shakeout/message_refused_order.ts harness/shakeout/narrow_text.ts
npx prettier --write --log-level warn harness/shakeout/message_refused_order.ts harness/shakeout/narrow_text.ts
npx eslint --prune-suppressions harness/shakeout/message_refused_order.ts harness/shakeout/narrow_text.ts
```

### Content assertions

- `sh -c '! grep -nE "\buntil(<T>)?\(" harness/shakeout/message_refused_order.ts harness/shakeout/narrow_text.ts'`
- `sh -c 'test "$(grep -c "await untilSettled(" harness/shakeout/message_refused_order.ts)" -eq 5'`
- `sh -c 'test "$(grep -c "await untilSettled(" harness/shakeout/narrow_text.ts)" -eq 8'`
- `sh -c '! grep -nE "roadmap|BLACKBOARD|Architect|\(sprint" harness/shakeout/message_refused_order.ts harness/shakeout/narrow_text.ts'`

### Command exit codes

Each returns 0:

- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/shakeout/message_refused_order.ts harness/shakeout/narrow_text.ts`
- `npx prettier --check harness/shakeout/message_refused_order.ts harness/shakeout/narrow_text.ts eslint-suppressions.json`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/message_refused_order.ts harness/shakeout/narrow_text.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

For the close of the pass: `npx tsx harness/run_gates.ts --names message_refused_order,narrow_text`. Both print their line `ok` as before and exit 0.

## rules

- 8: the descriptions name no sprint, no roadmap and no person.
- 12: `untilSettled` exists in the library and is the same function.

## done criteria

Neither gate declares a wait for the page.

## notes

The folder `sprint-461-…` is the name of an artifact and stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] Two files, one concept.

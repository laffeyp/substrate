---
id: 926
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 926 — the relay's spec and the resumed stream wait with `sleep`

*Committed in substrate-ui.*

## scope

`harness/library/hung_route_relay.spec.ts` and `harness/shakeout/stream_resume_controller.ts` wait with `sleep` of `harness/library/step_verdicts.ts`, and their own copies of it go. The description of the second tells no history.

## prerequisites

- 691, 821 (change the imports and the paths of both files)
- 876

## context_files

- `../standards/python-form.md`, rules 8 and 12
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/library/step_verdicts.ts`, `sleep`
- `harness/library/hung_route_relay.spec.ts`, `harness/shakeout/stream_resume_controller.ts`, as card 821 leaves them

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every wait has the length it had. Every check, line and exit code of the gate stays.

## artifact contract

### Files created

- none

### Files modified

- `harness/library/hung_route_relay.spec.ts`
- `harness/shakeout/stream_resume_controller.ts`
- `eslint-suppressions.json`, by ESLint's own command

### Edits

1. **`harness/library/hung_route_relay.spec.ts`**. Old:

```ts
import { scratchDir } from "./scratch_folders";

const wait = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));
```

New:

```ts
import { scratchDir } from "./scratch_folders";
import { sleep } from "./step_verdicts";
```

In `until`. Old: `  for (let tick = 0; tick < 200 && !done(); tick++) await wait(10);` New:

```ts
  for (let tick = 0; tick < 200 && !done(); tick++) await sleep(10);
```

In `holdOneRequest`. Old: `  await wait(150);` New: `  await sleep(150);`

2. **`harness/shakeout/stream_resume_controller.ts`**. The comment below the two license lines goes, whole, down to the first empty line. New:

```ts
// The stream resumes by event id: the controller's reconnect.
//
// The controller (RunController through NodeSubstrateClient) resumes a dropped stream through the
// `since_seq` query parameter (a new EventSource cannot set an initial Last-Event-ID). The gate
// owns its own server.py (ServerHandle) so it can drop the SSE the way the reconnect code exists
// to handle — a SIGKILL that RSTs the socket — which CDP network emulation cannot do to a
// loopback connection. A streaming turn parks; the server is SIGKILLed so the socket RSTs
// (onError → STREAM_RECONNECTING → the 1 s reconnect timer); the server restarts on the same
// port; the controller's fresh connection resumes. A second turn then grows the record past the
// pre-drop cursor. Asserts: a second STREAM_ATTACHED, STREAM_RECONNECTING, a STREAM_BATCH_FOLDED
// whose first_seq is past the pre-drop last_seq, and no duplicate transcript rows — the resume
// drew the new envelopes once, not a replay leaning on seenSeqs. The server's side of the cursor
// is stream_resume_daemon.ts.
```

The imports. Old:

```ts
import { ServerHandle } from "../flows/test_server";
```

New:

```ts
import { ServerHandle } from "../flows/test_server";
import { sleep } from "../library/step_verdicts";
```

Old:

```ts
const sleep = (ms: number): Promise<void> => new Promise((r) => setTimeout(r, ms));
async function until(cond: () => boolean, timeoutMs: number): Promise<boolean> {
```

New:

```ts
async function until(cond: () => boolean, timeoutMs: number): Promise<boolean> {
```

3. The held count of short names falls by one: `npx eslint --prune-suppressions harness/shakeout/stream_resume_controller.ts`

### Content assertions

- `sh -c '! grep -nE "const (wait|sleep) =" harness/library/hung_route_relay.spec.ts harness/shakeout/stream_resume_controller.ts'`
- `sh -c '! grep -nEi "sprint" harness/shakeout/stream_resume_controller.ts'`

### Command exit codes

Each returns 0:

- `npx tsx --test harness/library/hung_route_relay.spec.ts`
- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/library/hung_route_relay.spec.ts harness/shakeout/stream_resume_controller.ts`
- `npx prettier --check harness/library/hung_route_relay.spec.ts harness/shakeout/stream_resume_controller.ts eslint-suppressions.json`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/library/hung_route_relay.spec.ts harness/shakeout/stream_resume_controller.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

For the close of the pass: `npx tsx harness/run_gates.ts --names stream_resume_controller`. It prints the same four checks as before and exits 0. The gate starts a server and opens no window.

## rules

- 8: the description names no sprint.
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

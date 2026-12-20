---
id: 921
status: pending
phase: 5
pass_kind: docs
---

# Sprint 921 — the daemon's client and the relay say what they are

*Committed in substrate-ui.*

## scope

The descriptions at the top of `harness/library/daemon_client.ts` and `harness/library/daemon_relay.ts` say what each module does and tell no history. No line of code changes.

## prerequisites

- 691, 821, 822 (change the paths these files name)
- 876 (the last card that commits a new revision of the baselines)

## context_files

- `../standards/python-form.md`, rule 8
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/library/daemon_client.ts`, as card 822 leaves it
- `harness/library/daemon_relay.ts`, as card 821 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the description changes in each file.

## artifact contract

### Files created

- none

### Files modified

- `harness/library/daemon_client.ts`
- `harness/library/daemon_relay.ts`

### Edits

In each file the comment below the two license lines goes, whole, down to the first empty line, and the new one takes its place.

1. **`harness/library/daemon_client.ts`**. The old comment begins `// A gate's own reads and writes of the daemon, from the gate's process (sprint 706).` and ends `// through the page only because the page was at hand.` New:

```ts
// A gate's own reads and writes of the daemon, from the gate's process.
//
// The page opens no connection: the app's Content-Security-Policy is `connect-src 'none'`
// (src/renderer/index.html), and it refuses a `fetch` or an `EventSource` that a gate makes inside
// `win.evaluate`. A gate that needs a session made, a manifest read, a file saved by hand or a
// watch opened for its own purposes calls the daemon here, in Node, at the origin of the window it
// launched. It sends the `Origin` header the daemon checks on writes.
//
// What the page does for itself, its requests through the window host, is not touched: a gate still
// drives the window and reads the window.
```

2. **`harness/library/daemon_relay.ts`**. The old comment begins `// How a gate stubs or waits for a request (sprint 704).` and ends `// stubs and waits, to show the gate fails on the step they serve.` New:

```ts
// How a gate stubs or waits for a request of the window. The window's requests run in its window
// host, so the page's network carries none of them, and Playwright's `win.route`, `waitForRequest`
// and `page.on("request")` never see one. The relay (`watchDaemon`) sits in front of the daemon's
// socket, where they arrive: `stub` answers a method and path with a given status and body,
// rewrites the daemon's answer, holds it, or passes the request on; `waitFor` resolves when a
// matching request has been sent or answered. `GATE_PLANT_NO_STUB=<gate>` removes a gate's stubs
// and waits, to show the gate fails on the step they serve.
```

### Content assertions

- `sh -c '! grep -nEi "sprint|cards? [0-9]|stage [0-9]" harness/library/daemon_client.ts harness/library/daemon_relay.ts'`
- `grep -q "^// A gate's own reads and writes of the daemon, from the gate's process\.$" harness/library/daemon_client.ts`
- `test -e src/renderer/index.html`

### Command exit codes

Each returns 0:

- `uv run --project . python scripts/checks/check_code_unchanged.py HEAD`, before the commit
- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/library/daemon_client.ts harness/library/daemon_relay.ts`
- `npx prettier --check harness/library/daemon_client.ts harness/library/daemon_relay.ts`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/library/daemon_client.ts harness/library/daemon_relay.ts`
- `uv run --project . python scripts/checks/check_gate_index.py`
- `npx tsx --test harness/library/hung_route_relay.spec.ts`

## observation contract

None; no code changes, and `check_code_unchanged.py` proves it.

## rules

- 8: one description of what the module does, with no sprint, card or stage.

## done criteria

Both descriptions are true of the code as it stands and name no sprint.

## notes

`sessionApi`, which the old text calls an older name of `daemonAt`, is gone, so the sentence goes with it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

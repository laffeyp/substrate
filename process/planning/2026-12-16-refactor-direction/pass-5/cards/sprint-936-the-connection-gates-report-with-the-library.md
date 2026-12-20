---
id: 936
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 936 — the connection gates report with the library

*Committed in substrate-ui.*

## scope

`harness/shakeout/connection_budget.ts` prints its verdicts with `printVerdicts` of `harness/library/step_verdicts.ts`, and `harness/measurements/connection_baselines.ts` rounds with `round` of `harness/library/statistics.ts`. Their own copies go. Their descriptions tell no history.

## prerequisites

- 691, 821 (change the paths these files name)
- 876

## context_files

- `../standards/python-form.md`, rules 8 and 12
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/shakeout/connection_budget.ts`, `harness/measurements/connection_baselines.ts`, as card 821 leaves them
- `harness/library/step_verdicts.ts`, `printVerdicts`
- `harness/library/statistics.ts`, `round`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both files print the same lines, read the same variables, take the same steps with the same bounds, and return the same codes.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/connection_budget.ts`
- `harness/measurements/connection_baselines.ts`

### Edits

1. **`harness/shakeout/connection_budget.ts`**. The comment below the two license lines goes, whole, down to the first empty line. New:

```ts
// The connection-budget gate. Chromium allows six connections per origin to one HTTP/1.x server. A
// session pane's record stream and an editor's watch streams each stay open, so if the page held
// them, six would use the pool up, and every other request the window makes (an editor read, a
// search, a save) would queue behind them and never reach the daemon. The gate opens that many in
// the Electron shell, with the deterministic driver, and asks that every step still ends in time.
//
// What it drives: BUDGET_PANES (default 6) session panes, each on its own session whose turn runs a
// bash that prints a line every 0.2 s for 5 minutes (the shape harness/fixtures/golden_master
// builds); the editor in two of those panes, on two workspaces, and in each what a person does:
// list the tree, open a file, type and save it, open and scroll a 100,000-line file, read a lines
// page and a bytes page of large files, let the file watch fire, and search the workspace; then one
// more session, in a new pane, takes a turn. Each step has a bound and a name: tree, file and
// search reads 5 s; the save on disk 5 s; a watch change in the tree 2 s; the extra session's reply
// 10 s; the quit 3 s.
//
// In each editor, after the search: replace on a file on disk and on an unsaved buffer, each
// undone; the tree's find; quick open; a file with a grammar (a chunk from /assets/); a link
// followed from code and from rendered Markdown; a binary file shown by its bytes. Before the
// streams open, on a session that runs no turn: an edit sent with a message is on disk before the
// turn's first envelope.
//
// BUDGET_TURNS=node (default) starts each streaming turn from this process. BUDGET_TURNS=window
// starts it from the pane's input bar, so Input.sendTurn posts it and the request stays open until
// the turn parks (POST /api/session/<id>/turn); there a second message is queued behind pane 1's
// running turn.
//
// How it reads the requests: Playwright's request, response, finished and failed events for the
// window (the page's own: /api/, /assets/ and the page itself), and the client boundary
// (library/request_tracker.ts `Network.watchClient`): the panes' `fetchJson` and streams and the
// window link's requests, which run in the window host and which Chromium never sees. A request
// with no answer is a request held. A failed run names the requests still without a response, with
// their age and sender, and the streams open.
//
// A pass is exit 0. The budget's failure is exit 1. A step that fails with no request pending is a
// different failure: exit 2. SHAKEOUT_APP=<Substrate.app> runs the bundle.
```

The import. Old:

```ts
import { READ_BOUND, Steps, pollUntil } from "../library/step_verdicts";
```

New:

```ts
import { READ_BOUND, Steps, pollUntil, printVerdicts } from "../library/step_verdicts";
```

The function goes, with the empty line below it. Old:

```ts
function printVerdicts(): void {
  console.log("connection_budget: step | bound ms | took ms | verdict");
  for (const verdict of verdicts)
    console.log(
      `  ${verdict.name} | ${verdict.bound} | ${verdict.ms} | ${verdict.ok ? "ok" : `MISSED: ${verdict.why}`}`,
    );
}
```

In `run` and in `main`, `printVerdicts();` becomes `printVerdicts("connection_budget", verdicts);`, once in each.

2. **`harness/measurements/connection_baselines.ts`**. The comment below the two license lines goes, whole, down to the first empty line. New:

```ts
// The baselines of the window's connections: three numbers that must not grow worse, each measured
// RUNS times (default 10) on the build as it stands, reported as median and p90 with the machine
// and commit:
//
//   quit-1w, quit-4w  The quit on a busy page, with one window and with four. Each window holds
//                     PANES streaming session panes (default 3) and the editor in the first, driven
//                     by library/streaming_sessions.ts and library/editor_load_exercise.ts the way
//                     the four-window gate drives them (four_windows_load.ts); then the app quits
//                     as ⌘Q does (app.quit()). Two times per run: until the app's process exits,
//                     and until its backend has gone too (the number the gates call "quit", 3000 ms
//                     bound there).
//   w1-open           The long session's open time. The record is built once the way
//                     harness/shakeout/long_session_open.ts builds it (2500 turns of a Claude Code
//                     session continued with one bash that streams tens of thousands of chunks);
//                     each run opens that session from a substrate:// link in a fresh launch and
//                     reads the window's trace as the gate does. Open time is from the link to the
//                     first TRANSCRIPT_ROW_DRAWN at or past the record's last seq minus 500 (the
//                     gate's "last row drawn"), taken from that row's `wall` stamp, and also to the
//                     first row of any seq.
//   main's own load   From OUTSIDE main, during each busy-page run, from the interval between the
//                     first stream starting and the quit: main's CPU seconds per second from
//                     `ps -o time` every 500 ms; the records main checked per second, from the
//                     `wall` of every record in main.jsonl, window-*.jsonl and server.jsonl (main
//                     checks each one once); and the time in readServerRecords
//                     (src/main/trace/server_record_follower.ts), which is not observable from
//                     outside, so it is rebuilt from parts measured here: the per-call cost of its
//                     early-return path (open, fstat, close of the run's server.jsonl, 20,000
//                     calls) times the calls main made (4 a second from the timer plus one per
//                     record main checks that is not a server record), plus the parse and
//                     src/main/invariants `see` cost per server record, each timed over the run's
//                     own records.
//
// Run: `npm run gate:baselines` (all three; RUNS=10), or BASELINES=quit-1w,quit-4w,w1-open and
// RUNS=n to choose. SHAKEOUT_APP=<Substrate.app> runs the bundle. Each measurement is one child
// process of this script (`--one <kind>`), so a run that breaks a rule of the vocabulary
// (launchArgs's cleanup exits 1) is counted, and the others go on. p90 is the nearest rank: the
// ceil(0.9 n)-th of n sorted values.
```

Old:

```ts
import { median, p90 } from "../library/statistics";
```

New:

```ts
import { median, p90, round } from "../library/statistics";
```

The copy goes, with the empty line below it. Old:

```ts
const round = (value: number, places = 1): number =>
  Math.round(value * 10 ** places) / 10 ** places;
```

### Content assertions

- `sh -c '! grep -nE "function printVerdicts|const round =" harness/shakeout/connection_budget.ts harness/measurements/connection_baselines.ts'`
- `sh -c 'test "$(grep -c "printVerdicts(\"connection_budget\", verdicts);" harness/shakeout/connection_budget.ts)" -eq 2'`
- `sh -c '! grep -nEi "\(sprint|since sprint|cards? [0-9]|milestone|inventory|round 2" harness/shakeout/connection_budget.ts harness/measurements/connection_baselines.ts'`
- `test -e src/main/trace/server_record_follower.ts`

### Command exit codes

Each returns 0:

- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/shakeout/connection_budget.ts harness/measurements/connection_baselines.ts`
- `npx prettier --check harness/shakeout/connection_budget.ts harness/measurements/connection_baselines.ts`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/connection_budget.ts harness/measurements/connection_baselines.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

For the close of the pass: `npx tsx harness/run_gates.ts --names connection_budget,connection_budget_window,connection_baselines`. The table of steps opens with `connection_budget: step | bound ms | took ms | verdict` and has the same rows as before, and each exits 0.

## rules

- 8: the descriptions say what is measured, with no sprint, card or stage.
- 12: both functions exist in the library. A probe printed two verdicts, one kept and one missed, with the copy and with the library: the lines are the same.

## done criteria

Neither file declares a helper the library holds.

## notes

`git` of `connection_baselines.ts` stays. It reads the state of the checkout, trims the answer and ignores a failure, and `git` of the library does neither.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] Two files, one concept.

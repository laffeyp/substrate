---
id: 937
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 937 — the events probe uses the library's stand-in

*Committed in substrate-ui.*

## scope

`harness/shakeout/daemon_events_probe.ts` makes its scripted `codex` with `standInCli` of `harness/library/scripted_cli_fixture.ts`, and its own copy goes. Its description tells no history.

## prerequisites

- 821 (changes the path the description names)
- 876

## context_files

- `../standards/python-form.md`, rules 8 and 12
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/shakeout/daemon_events_probe.ts`, as card 821 leaves it
- `harness/library/scripted_cli_fixture.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The scripted program has the same name, the same folder prefix, the same five lines and the same mode, and fails with the same two texts when there is no `python3` or no `fake_cli.py`.
- Every check, printed line and exit code stays.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/daemon_events_probe.ts`

### Edits

1. The comment below the two license lines goes, whole, down to the first empty line. New:

```ts
// The page opens no EventSource.
//
// A CDP session on the window's page records every request Chromium starts
// (`Network.requestWillBeSent`, with its resource type) and every server-sent message Chromium
// receives (`Network.eventSourceMessageReceived`) from the launch's first pane to its last step. In
// the Electron shell `daemonEvents` runs its streams in the window host
// (src/renderer/transport/daemon_requests.ts, window_link.ts), so the page starts none: no request
// of type `EventSource`, none to a watch or pty-stream route, and no message received by one. What
// the page did with the streams is proved by what it drew, so the probe cannot pass by the streams
// being absent:
//   - the sign-in card (E03): a stand-in `codex` (tests/fixtures/fake_cli.py, as
//     harness/shakeout/signin_load.ts uses it) is picked in pane 1; the card draws, its pty stream
//     delivers the prompt, twenty typed bytes echo (each echo timed from its keydown), Enter ends
//     the child and the card shows the exit (`retry`);
//   - the tree's watch (E01): the editor opens on pane 2's workspace; a file written there from
//     outside appears as a row, which only the watch's change event causes (nothing else re-reads
//     the tree), and the time from the write to the row is reported;
//   - the search tab's watch (E02): a search for a word no file holds finds nothing; a file written
//     with the word is found, which only the second watch's change event causes.
// A control keeps the probe honest: the gate itself makes `new EventSource` from the page, and the
// session must record it.
//
// Exit 0: the page opened no EventSource and every piece of work was done. Exit 1: it opened one,
// or a piece of work was not done, or a request is held (no answer at the end, or ended by its
// deadline: the tracker of library/request_tracker.ts; `LOAD_PLANT_HANG=1` holds one route).
// Exit 2: the run itself failed. SHAKEOUT_APP=<Substrate.app> runs the bundle.
```

2. The imports. Old:

```ts
import { spawnSync } from "node:child_process";
import { chmodSync, existsSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { _electron as electron, type Page } from "playwright";
import { launchArgs } from "../library/launch";
import { settled, untilSettled, waitForApp } from "../library/window_reading";
import { scratchDir } from "../library/scratch_folders";
import { daemonAt } from "../library/daemon_client";
```

New:

```ts
import { writeFileSync } from "node:fs";
import { join } from "node:path";
import { _electron as electron, type Page } from "playwright";
import { launchArgs } from "../library/launch";
import { settled, untilSettled, waitForApp } from "../library/window_reading";
import { standInCli } from "../library/scripted_cli_fixture";
import { daemonAt } from "../library/daemon_client";
```

3. Old:

```ts
const REPO_ROOT = join(__dirname, "..", "..");
const CLI = "codex";
```

New:

```ts
const CLI = "codex";
```

4. The function `standIn` goes, whole, from `function standIn(): string {` to its closing brace and the empty line below it.

5. In `main`. Old:

```ts
  launch.options.env.PATH = `${standIn()}:${process.env.PATH ?? ""}`;
```

New:

```ts
  const bin = standInCli(CLI, "events-bin-", "daemon_events_probe");
  launch.options.env.PATH = `${bin}:${process.env.PATH ?? ""}`;
```

### Content assertions

- `sh -c '! grep -nE "standIn\(|spawnSync|REPO_ROOT|sprint" harness/shakeout/daemon_events_probe.ts'`
- `sh -c 'test -e src/renderer/transport/daemon_requests.ts && test -e src/renderer/transport/window_link.ts'`
- The stand-in answers as the copy did:

```
npx tsx -e '
import { strict as assert } from "node:assert";
import { spawnSync } from "node:child_process";
import { join } from "node:path";
import { standInCli } from "./harness/library/scripted_cli_fixture";
const program = join(standInCli("codex", "events-bin-", "daemon_events_probe"), "codex");
const status = spawnSync(program, ["login", "status"], { encoding: "utf8" });
assert.deepEqual([status.status, status.stdout], [1, "Not logged in\n"]);
const other = spawnSync(program, ["exec", "x"], { encoding: "utf8" });
assert.deepEqual([other.status, other.stderr], [2, "daemon_events_probe stand-in: unsupported: exec x\n"]);
'
```

### Command exit codes

Each returns 0:

- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/shakeout/daemon_events_probe.ts`
- `npx prettier --check harness/shakeout/daemon_events_probe.ts`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/daemon_events_probe.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

For the close of the pass: `npx tsx harness/run_gates.ts --names daemon_events_probe`. It prints the same `PASS` lines as before, ends with `daemon_events_probe: ok`, and exits 0.

## rules

- 8: the description names no sprint and no stage.
- 12: `standInCli` exists in the library and writes the same program.

## done criteria

The probe declares no scripted program.

## notes

none

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] One file, one concept.

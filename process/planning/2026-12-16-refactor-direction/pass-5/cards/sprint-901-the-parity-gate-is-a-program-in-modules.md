---
id: 901
status: pending
phase: 5
pass_kind: functional
---

# Sprint 901 — the parity gate is a program in modules

*Committed in substrate-ui.*

## scope

`harness/file_service_parity.ts`, 5,275 lines, keeps its path and starts the gate. What it held moves into 32 modules of `harness/file_service_parity/`, each for one thing the gate does. Every case, check, line of output, group, environment variable and exit code stays, in its order.

## prerequisites

- 417, 423 (change the Python the gate holds)
- 601, 673, 678, 691, 821 (leave its imports, its paths and its text)
- 629, 630 (the functions its Python calls)
- 851, 876–879, 895 (the checks and baselines at their place and in their form)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "The app", the paragraph on long files
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/file_service_parity.ts`
- `scripts/checks/smallest_test_set.ts`, `selectGates`
- `scripts/checks/check_names.py`, `check_file_size.py`, `baselines/entries.py`
- `tests/test_harness_embedded_python.py`

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- `npx tsx harness/file_service_parity.ts` and `npm run test:file-parity` run the gate. `FILE_PARITY_ONLY` takes `watch`, `reads`, `listing`, `diff`, `search` or `write`.
- Exit 0 when every check held, 1 when one failed, 2 when the run itself failed.
- The groups run in their order, and the cases inside each in theirs. Every `PASS` and `FAIL` line, the parity table, the timing table and the last line keep their words.
- The body of every moved function is the one that stood in the file, but for the folder the Python is started from, one step further up, and the group of a timing, which `report.ts` knows itself.
- The gate keeps its entry in the gate index.
- A change in one of the modules still selects the gate in `smallest_test_set.ts`.

## artifact contract

### Files created

- `harness/file_service_parity/`: `report.ts`, `test_daemon.ts`, `answers.ts`, `workspaces.ts`, `service_links.ts`, `watch_streams.ts`, `watch_changes.ts`, `watch_cases.ts`, `read_cases.ts`, `read_world.ts`, `expected_reports.ts`, `read_checks.ts`, `read_refusals.ts`, `reads.ts`, `listing_workspaces.ts`, `listing_cases.ts`, `listings.ts`, `diff_workspaces.ts`, `diff_cases.ts`, `diff_git_failures.ts`, `diffs.ts`, `search_workspaces.ts`, `search_cases.ts`, `replace_cases.ts`, `search_large_bodies.ts`, `search_patterns.ts`, `searches.ts`, `write_cases.ts`, `write_worlds.ts`, `write_checks.ts`, `write_failures.ts`, `writes.ts`

### Files modified

- `harness/file_service_parity.ts`
- `scripts/checks/smallest_test_set.ts`
- `src/service_host/py_regex.ts`, two lines of its opening text
- `WORKING_AGREEMENT.md`, two rows and a new one
- `eslint-suppressions.json`, `scripts/checks/baselines/names.json`, `file_size.json`, at the lines of the gate

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The gate as it is, run once, for the comparison at the end. Nothing else runs beside it, because some of its checks read a clock:

```
set -eu
kept=$(mktemp -d)
export UV_PYTHON=3.14.4 UV_PROJECT_ENVIRONMENT=/tmp/python314
npx tsx harness/file_service_parity.ts > "$kept/before" 2> "$kept/before.errors"
unset UV_PYTHON UV_PROJECT_ENVIRONMENT
```

2. `move` takes top-level declarations out of the gate, by name, and adds them to a module in the order given. A name with `+` is exported. It stops when a name does not stand there exactly once:

```
E=harness/file_service_parity.ts
D=harness/file_service_parity
mkdir "$D"
move() {
  perl -0777 -e '
    my ($entry, $module, @names) = @ARGV;
    my $start = qr/(?:async )?(?:function|interface|type|const|let) /;
    open my $in, "<", $entry or die $!; my $text = <$in>; close $in;
    my ($head, @parts) = split /^(?=$start\w|main\(\)$)/m, $text;
    my $moved = "";
    for my $name (@names) {
      my $public = $name =~ s/^\+//;
      my @at = grep { $parts[$_] =~ /^$start\Q$name\E\b/ } 0 .. $#parts;
      die "$name stands in $entry @{[scalar @at]} times\n" if @at != 1;
      my $part = splice @parts, $at[0], 1;
      $moved .= ($public ? "export " : "") . $part;
    }
    open my $out, ">>", $module or die $!; print $out $moved; close $out;
    open $out, ">", $entry or die $!; print $out $head, @parts; close $out;
  ' "$E" "$@"
}
```

3. **`report.ts`**, written whole. What it replaces leaves the gate:

```
cat > "$D/report.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// What the parity gate has found: each check as it is made, the hash of both answers for every route
// and case, the time each case took, and the verdict. This module alone writes its four variables.

import { createHash } from "node:crypto";

interface ParityRow {
  route: string;
  case: string;
  daemon: string;
  service: string;
}

interface Timing {
  group: string;
  name: string;
  ms: number;
}

const WHOLE_GROUP = "(group)";
const SLOWEST_SHOWN = 25;

let failures = 0;
let currentGroup = "setup";
const table: ParityRow[] = [];
const timings: Timing[] = [];

export function check(label: string, ok: boolean, detail = ""): void {
  if (!ok) failures += 1;
  console.log(`${ok ? "PASS" : "FAIL"}  ${label}${detail ? ` — ${detail}` : ""}`);
}

export const hash = (text: string | Buffer): string =>
  createHash("sha256").update(text).digest("hex").slice(0, 12);

export function row(route: string, name: string, daemon: string, service: string): void {
  table.push({ route, case: name, daemon, service });
}

export function noteTime(name: string, began: number): void {
  const ms = performance.now() - began;
  timings.push({ group: currentGroup, name, ms });
  console.log(`TIME  ${currentGroup} | ${name} | ${ms.toFixed(0)} ms`);
}

export async function timed<T>(name: string, run: () => Promise<T> | T): Promise<T> {
  const began = performance.now();
  try {
    return await run();
  } finally {
    noteTime(name, began);
  }
}

export async function runGroup(name: string, run: () => Promise<void>): Promise<void> {
  currentGroup = name;
  await timed(WHOLE_GROUP, run);
}

function printParityTable(): void {
  console.log("\nparity table: route | case | daemon answer hash | service host answer hash");
  for (const { route, case: name, daemon, service } of table)
    console.log(
      `${daemon === service ? "equal  " : "DIFFER "} ${route} | ${name} | ${daemon} | ${service}`,
    );
}

function failRowsThatDiffer(): void {
  for (const { route, case: name, daemon, service } of table)
    if (daemon !== service) {
      failures += 1;
      console.log(`FAIL  hashes differ: ${route} ${name}`);
    }
}

function secondsOf(group: string): string {
  const own = timings.filter((timing) => timing.group === group && timing.name !== WHOLE_GROUP);
  const whole = timings.find((timing) => timing.group === group && timing.name === WHOLE_GROUP);
  const ms = whole?.ms ?? own.reduce((sum, timing) => sum + timing.ms, 0);
  return `${own.length} | ${(ms / 1000).toFixed(1)}`;
}

function printTimings(): void {
  console.log("\ntiming table: group | cases timed | total (s)");
  for (const group of new Set(timings.map((timing) => timing.group)))
    console.log(`  ${group} | ${secondsOf(group)}`);
  console.log(`slowest ${SLOWEST_SHOWN} cases: group | case | ms`);
  const slowest = timings
    .filter((timing) => timing.name !== WHOLE_GROUP)
    .sort((one, other) => other.ms - one.ms)
    .slice(0, SLOWEST_SHOWN);
  for (const { group, name, ms } of slowest)
    console.log(`  ${group} | ${name} | ${ms.toFixed(0)}`);
}

export function printVerdict(): number {
  printParityTable();
  failRowsThatDiffer();
  printTimings();
  console.log(
    failures === 0 ? "file_service_parity: ok" : `file_service_parity: ${failures} check(s) FAILED`,
  );
  return failures === 0 ? 0 : 1;
}
TS
move "$kept/replaced" failures check hash table row Timing timings currentGroup noteTime timed printTimings runGroup
```

4. What every group uses:

```
cat > "$D/test_daemon.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The server the gate starts on a fresh state root, and a session of it over a given workspace.

import { ServerHandle } from "../flows/test_server";
import { daemonAt } from "../library/daemon_client";

TS
move "$D/test_daemon.ts" +local +session

cat > "$D/answers.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// An answer to one request, as the bytes the gate compares: status, reason phrase, content type, cache
// control, length and body. The daemon's is asked for over HTTP; a routed one is read from its result.

import * as http from "node:http";
import type { DaemonRequests } from "../../src/window_host/requests";
import { hash } from "./report";
import { local } from "./test_daemon";

TS
move "$D/answers.ts" +Raw +targetOf +daemonGet +daemonCall +rawOf +sameAnswer +answerHashOf

cat > "$D/workspaces.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The workspace most cases start from, a git repository with ignored files and a link that leaves it,
// and what the other workspaces are written with: files by path, a byte-order mark, UTF-16 text, rows.

import { spawnSync } from "node:child_process";
import { mkdirSync, symlinkSync, writeFileSync } from "node:fs";
import { join } from "node:path";

TS
move "$D/workspaces.ts" COMMITTED IGNORED +CHANGED_FILE +put +Fixture +repoWorkspace +BOM +utf16 +rows

cat > "$D/service_links.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The service host's file service in this process, spoken to over a port as the window host speaks to
// it. It counts every `fs.watch` it opens and closes, and keeps every tag it reports.

import * as fs from "node:fs";
import { setTimeout as sleep } from "node:timers/promises";
import { MessageChannel, type MessagePort as NodePort } from "node:worker_threads";
import { FileService, type TraceReport } from "../../src/service_host/files";
import type { WatchFn } from "../../src/service_host/watch";
import type { HostPort } from "../../src/window_host/host_port";
import type { Raw } from "./answers";

TS
move "$D/service_links.ts" +hostEnd countingWatch +Harness +newService +rawLink +until +rawRead
```

5. The watch:

```
cat > "$D/watch_streams.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// A watch of a workspace read from each answerer: the daemon over HTTP, the service host over a port,
// and the page's `EventSource` through the window host's routing. The ready frame is compared whole.
// Each change frame must equal its own JSON written again, sorted by path. The daemon polls every
// 0.5 s and the service host reads after an event, so the events one burst is split into differ with
// timing; the sorted union of the changes is what is compared.

import { renameSync, unlinkSync, writeFileSync } from "node:fs";
import * as http from "node:http";
import { join } from "node:path";
import type { MessagePort as NodePort } from "node:worker_threads";
import type { DaemonRequests, StreamEnd } from "../../src/window_host/requests";
import { routedDaemon } from "../../src/window_host/routed_daemon";
import type { ServiceLink } from "../../src/window_host/service_link";
import type { SseEvent } from "../../src/window_host/sse_parser";
import { check, hash } from "./report";
import { local } from "./test_daemon";
import { CHANGED_FILE, type Fixture } from "./workspaces";

TS
move "$D/watch_streams.ts" BOUND +Answer +daemonWatch +serviceWatch frames Change +readyOf +dataFrames changesOf +flat +sorted +seen +writeScript +EXPECTED_CHANGES +READY_12 +checkAnswer +answerHash +Observed +routedWatch +eventChanges

cat > "$D/watch_changes.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// What a watch reports, the same from both sides: the changes of a burst of writes; the ping of a quiet
// stream after 15 s; a tree past 20,000 files, cut where the daemon's walk cuts it; and the walk's
// rules on links, `.git` files and folders, the server's temporary names and non-ASCII names.

import { mkdirSync, symlinkSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { setTimeout as sleep } from "node:timers/promises";
import { MessageChannel } from "node:worker_threads";
import { PING_FRAME } from "../../src/service_host/watch";
import { Signal } from "../../src/shared/signals.gen";
import { DaemonRequests } from "../../src/window_host/requests";
import { ServiceLink } from "../../src/window_host/service_link";
import { SseParser } from "../../src/window_host/sse_parser";
import { scratchDir } from "../library/scratch_folders";
import { check, hash, row } from "./report";
import { hostEnd, newService, rawLink } from "./service_links";
import { session } from "./test_daemon";
import {
  EXPECTED_CHANGES,
  READY_12,
  answerHash,
  checkAnswer,
  daemonWatch,
  dataFrames,
  eventChanges,
  flat,
  readyOf,
  routedWatch,
  seen,
  serviceWatch,
  sorted,
  writeScript,
  type Answer,
} from "./watch_streams";
import { put, repoWorkspace } from "./workspaces";

TS
move "$D/watch_changes.ts" +caseChanges +casePing +caseCap +caseOddTree

cat > "$D/watch_cases.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The cases of the watch, in the order they run. Those of this module ask how a watch begins and ends:
// the daemon's own refusals; two windows that share one `fs.watch`, which the last to leave closes; a
// link that comes late or closes; and a change no `fs.watch` event announced.

import * as fs from "node:fs";
import { mkdirSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { setTimeout as sleep } from "node:timers/promises";
import { MessageChannel } from "node:worker_threads";
import { FileService } from "../../src/service_host/files";
import type { WatchFn } from "../../src/service_host/watch";
import { Signal } from "../../src/shared/signals.gen";
import { DaemonRequests, type StreamEnd } from "../../src/window_host/requests";
import { routedDaemon } from "../../src/window_host/routed_daemon";
import { ServiceLink } from "../../src/window_host/service_link";
import { daemonAt } from "../library/daemon_client";
import { scratchDir } from "../library/scratch_folders";
import { check, hash, row, timed } from "./report";
import { hostEnd, newService, rawLink, until } from "./service_links";
import { local, session } from "./test_daemon";
import { caseCap, caseChanges, caseOddTree, casePing } from "./watch_changes";
import { flat, seen, serviceWatch, sorted, type Observed } from "./watch_streams";
import { repoWorkspace } from "./workspaces";

TS
move "$D/watch_cases.ts" caseRefusals caseSharing caseLinks +checkIgnored caseFloor +watchCases
```

6. The reads, and what the listing, diff and search groups take from them:

```
cat > "$D/read_cases.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The requests of the read group for /file, /lines and /bytes, the files they read, and who answers
// each: `serves` is the service host's, `under` a listing of one folder, `refuses` the daemon's 400 or
// 404, `delegates` what the daemon reads and the service host does not, `faults` the daemon's 500.

import * as fs from "node:fs";
import { symlinkSync } from "node:fs";
import { join } from "node:path";
import { BOM, CHANGED_FILE, rows, utf16 } from "./workspaces";

TS
move "$D/read_cases.ts" +READ_EXTRAS +readLinks +ReadCase +CASE_SESSION +readCases +Make fileCases lineCases byteCases

cat > "$D/read_world.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// One workspace with its session and its two answerers beside the daemon: the service host over a raw
// link, and the window host's routing, whose requests to the daemon are written down.

import { MessageChannel, type MessagePort as NodePort } from "node:worker_threads";
import { DaemonRequests } from "../../src/window_host/requests";
import { routedDaemon } from "../../src/window_host/routed_daemon";
import { ServiceLink } from "../../src/window_host/service_link";
import { hostEnd, newService, rawLink, type Harness } from "./service_links";
import { session } from "./test_daemon";
import type { Fixture } from "./workspaces";

TS
move "$D/read_world.ts" +ReadWorld +ROUTE_PATH ROUTE_NAMES +routeOf Opened +openWorld

cat > "$D/expected_reports.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The tag and payload the daemon's own answer implies for a request, which the service host has to
// report for the same one.

import { DiffReadBase, Signal } from "../../src/shared/signals.gen";
import type { Raw } from "./answers";

TS
move "$D/expected_reports.ts" firstValue expectedListing expectedDiff flagOn sentObject expectedSearch +expectedReport expectedRead

cat > "$D/read_checks.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// One case asked of all three answerers and compared as bytes. Where the service host answers, the
// daemon is asked for no read and the tag reported is the one its answer implies. Where it does not,
// the window host's answer is the daemon's, asked once, and no tag is reported. A listing of one
// folder is checked against the daemon's whole list filtered to it, because the daemon takes no `dir`.

import type { TraceReport } from "../../src/service_host/files";
import { answerHashOf, daemonCall, rawOf, sameAnswer, targetOf, type Raw } from "./answers";
import { expectedReport } from "./expected_reports";
import { CASE_SESSION, type ReadCase } from "./read_cases";
import { ROUTE_PATH, routeOf, type ReadWorld } from "./read_world";
import { check, noteTime, row } from "./report";
import { rawRead } from "./service_links";

TS
move "$D/read_checks.ts" ReadOutcome checkServed ListedFiles listsOnly underAnswer checkUnder checkDaemons +runReadCase runReadCaseTimed

cat > "$D/read_refusals.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The routes of a group asked of a session the daemon does not know and of a workspace that is gone:
// the daemon's 404 and its text through the window host, and no answer from the service host.

import { mkdirSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import type { DaemonRequests } from "../../src/window_host/requests";
import { routedDaemon } from "../../src/window_host/routed_daemon";
import type { ServiceLink } from "../../src/window_host/service_link";
import { scratchDir } from "../library/scratch_folders";
import { answerHashOf, daemonGet, rawOf, sameAnswer } from "./answers";
import type { ReadWorld } from "./read_world";
import { check, row } from "./report";
import { rawRead } from "./service_links";
import { session } from "./test_daemon";

TS
move "$D/read_refusals.ts" +caseReadRefusals

cat > "$D/reads.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The read group: its cases and refusals; the line indexes (one scan for a version, shared by reads at
// once, eight kept, a changed file scanned again); and a read with no link to the service host, one its
// caller cancels, and one whose link closes under it.

import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { MessageChannel } from "node:worker_threads";
import { Cancelled } from "../../src/window_host/operation";
import { DaemonRequests } from "../../src/window_host/requests";
import { routedDaemon } from "../../src/window_host/routed_daemon";
import { ServiceLink } from "../../src/window_host/service_link";
import { scratchDir } from "../library/scratch_folders";
import { answerHashOf, daemonGet, rawOf, sameAnswer, type Raw } from "./answers";
import { READ_EXTRAS, readCases, readLinks } from "./read_cases";
import { runReadCase } from "./read_checks";
import { caseReadRefusals } from "./read_refusals";
import { openWorld } from "./read_world";
import { check, row, timed } from "./report";
import { hostEnd, newService, rawLink, rawRead } from "./service_links";
import { session } from "./test_daemon";
import { put, repoWorkspace, rows } from "./workspaces";

TS
move "$D/reads.ts" READ_REFUSALS caseLineIndexes caseReadLinks +caseReads
```

7. The listings:

```
cat > "$D/listing_workspaces.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The workspaces of the listing group: one with every ignore form the daemon reads, names that sort in
// every way, links, times and an unreadable folder; one whose names, ignore files and times the service
// host leaves to the daemon; and one past the 50,000 files a walk lists.

import { spawnSync } from "node:child_process";
import * as fs from "node:fs";
import { mkdirSync, symlinkSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { put, repoWorkspace, type Fixture } from "./workspaces";

TS
move "$D/listing_workspaces.ts" ROOT_IGNORE LISTING_FILES +listingWorkspace +unlockListing +oddWorkspace +capWorkspace

cat > "$D/listing_cases.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The requests of the listing group for /files, /files/list and /files/find: folders, the whole
// workspace and one folder of it, and the find by name with its 512-file cut. What the service host does
// not read as Python does (an ignore class outside its subset, an ignore file that is not UTF-8, a name
// holding U+FFFD or a code point the two lower-case differently, a time next to the epoch) is the
// daemon's.

import { CASE_SESSION, type Make, type ReadCase } from "./read_cases";

TS
move "$D/listing_cases.ts" +listingCases folderCases listAllCases findCases +oddCases +lowerCases +capCases

cat > "$D/listings.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The listing group: each workspace built, its cases run, its refusals asked once.

import { join } from "node:path";
import { scratchDir } from "../library/scratch_folders";
import { capCases, listingCases, lowerCases, oddCases } from "./listing_cases";
import {
  capWorkspace,
  listingWorkspace,
  oddWorkspace,
  unlockListing,
} from "./listing_workspaces";
import type { ReadCase } from "./read_cases";
import { runReadCase } from "./read_checks";
import { caseReadRefusals } from "./read_refusals";
import { openWorld } from "./read_world";
import { timed } from "./report";
import { put, type Fixture } from "./workspaces";

TS
move "$D/listings.ts" LISTING_REFUSALS listingWorld +caseListings
```

8. The diffs:

```
cat > "$D/diff_workspaces.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The repositories of the diff group, made with git: one with every kind of change and encoding; one
// with no commit; a plain folder; a `.git` that is no repository; a folder that holds repositories at
// each depth the scan reaches and past it; one inside another, or reached through a link; one whose
// paths git does not quote; a file written in the second its index was; and one of 2,200 changes.

import { spawnSync } from "node:child_process";
import * as fs from "node:fs";
import { mkdirSync, renameSync, symlinkSync, unlinkSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { BOM, put, utf16, type Fixture } from "./workspaces";

TS
move "$D/diff_workspaces.ts" GIT_IDENTITY git commitAll repository LATIN PIC numbered DIFF_COMMITTED diffChanges +diffRepoWorkspace +shapesWorkspaces +repositoriesWorkspace +innerWorkspaces +quotepathWorkspace +racyWorkspace +bulkWorkspace

cat > "$D/diff_cases.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The requests of the diff group: the whole workspace, one file's hunks by every form of path, and the
// paths the daemon refuses or faults on, such as a deleted file whose base is not UTF-8.

import { CASE_SESSION, type ReadCase } from "./read_cases";

TS
move "$D/diff_cases.ts" DIFF_SESSION +diffCase +pathQuery +pathCases DIFF_PATHS +repoDiffCases +shapeCases +repositoriesCases +OUTER_PATHS +SUB_PATHS

cat > "$D/diff_git_failures.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// A diff when git is missing, when it outlasts its deadline, and when the read is cancelled, which kills
// the git it started. The first two are compared with the daemon's own functions, run in Python with the
// same PATH or a shortened time limit.

import { spawnSync } from "node:child_process";
import * as fs from "node:fs";
import { mkdirSync, symlinkSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { setTimeout as sleep } from "node:timers/promises";
import { readDiff } from "../../src/service_host/git";
import { scratchDir } from "../library/scratch_folders";
import { diffRepoWorkspace } from "./diff_workspaces";
import { check, hash, row } from "./report";
import { newService, rawLink, until } from "./service_links";
import type { Fixture } from "./workspaces";

TS
move "$D/diff_git_failures.ts" PYTHON_DIFF daemonFunction hostFunction pidAlive FailureWorld +failureWorld pythonEnv pidsOf +caseGitMissingAndSlow +caseGitCancel

cat > "$D/diffs.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The diff group: what the daemon says of the first repository, then every workspace with its cases.
// Reading a repository writes no object into it and leaves no lock.

import * as fs from "node:fs";
import { join } from "node:path";
import { scratchDir } from "../library/scratch_folders";
import { daemonGet } from "./answers";
import {
  OUTER_PATHS,
  SUB_PATHS,
  diffCase,
  pathCases,
  pathQuery,
  repoDiffCases,
  repositoriesCases,
  shapeCases,
} from "./diff_cases";
import { caseGitCancel, caseGitMissingAndSlow, failureWorld } from "./diff_git_failures";
import {
  bulkWorkspace,
  diffRepoWorkspace,
  innerWorkspaces,
  quotepathWorkspace,
  racyWorkspace,
  repositoriesWorkspace,
  shapesWorkspaces,
} from "./diff_workspaces";
import type { ReadCase } from "./read_cases";
import { runReadCase } from "./read_checks";
import { caseReadRefusals } from "./read_refusals";
import { openWorld } from "./read_world";
import { check, timed } from "./report";
import { session } from "./test_daemon";
import type { Fixture } from "./workspaces";

TS
move "$D/diffs.ts" diffWorld gitObjects CHANGE checkDiffFacts +caseDiffs
```

9. The searches:

```
cat > "$D/search_workspaces.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The workspaces of the search group: line endings, encodings, long lines, word edges, case folding,
// ignored and unreadable files; and one whose text holds code points the service host leaves to the
// daemon.

import * as fs from "node:fs";
import { mkdirSync, symlinkSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { BOM, put, repoWorkspace, type Fixture } from "./workspaces";

TS
move "$D/search_workspaces.ts" SEARCH_FILES +searchWorkspace +oddSearchWorkspace +unlockSearch

cat > "$D/search_cases.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The requests of the search group for /search, GET and POST: flags, globs, cuts, patterns, every form
// of body the daemon reads, and the editor's unsaved buffers. A pattern outside the forms of
// `py_regex.ts`, a text holding U+0130, U+0131 or a code point on which Unicode 16 and 17 differ, and a
// number or a type the service host does not read are the daemon's.

import { CASE_SESSION, type ReadCase } from "./read_cases";

TS
move "$D/search_cases.ts" searchPath sget bodyText +spost +rpost +searchGetCases +searchRegexCases +searchPostCases +oddSearchCases

cat > "$D/replace_cases.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The requests of the search group for /search/replace: all matches, a file's or one, every form of a
// replacement, and the paths, flags and types the daemon refuses or reads alone.

import type { ReadCase } from "./read_cases";
import { rpost } from "./search_cases";

TS
move "$D/replace_cases.ts" +replaceCases

cat > "$D/search_large_bodies.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// A search and a replace with a 7 MB unsaved buffer, which the daemon refuses with a 413 and the service
// host answers. The answer is compared with the daemon's own functions, run in Python. A body just under
// the daemon's limit is asked of both.

import { spawnSync } from "node:child_process";
import { writeFileSync } from "node:fs";
import * as net from "node:net";
import { join } from "node:path";
import { Signal } from "../../src/shared/signals.gen";
import { scratchDir } from "../library/scratch_folders";
import { rawOf, sameAnswer, type Raw } from "./answers";
import { runReadCase } from "./read_checks";
import { ROUTE_PATH, openWorld, type ReadWorld } from "./read_world";
import { check, hash, row, timed } from "./report";
import { spost } from "./search_cases";
import { searchWorkspace, unlockSearch } from "./search_workspaces";
import { rawRead } from "./service_links";
import { local } from "./test_daemon";
import type { Fixture } from "./workspaces";

TS
move "$D/search_large_bodies.ts" DAEMON_BODY_CAP bigText daemonRefusesSize PYTHON_SEARCH daemonSearchFunction normalised checkLargeRequest +caseSearchLarge

cat > "$D/search_patterns.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The daemon's own `search_regex` and the service host's pattern over 10,000 generated patterns, flags
// and lines, every match compared. The host may refuse a pattern; it may not answer one Python refuses.

import { spawnSync } from "node:child_process";
import { join } from "node:path";
import { Unsupported } from "../../src/service_host/daemon_forms";
import { compileQuery, spansOf } from "../../src/service_host/search_pattern";
import { check, hash, noteTime, row } from "./report";

TS
move "$D/search_patterns.ts" PYTHON_PATTERNS PatternCase +caseSearchPatterns PatternTotals comparePattern

cat > "$D/searches.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The search group: both workspaces with their cases, the refusals of a POST, the large bodies, a
// cancelled search, and the generated patterns.

import { mkdirSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { setTimeout as sleep } from "node:timers/promises";
import { MessageChannel } from "node:worker_threads";
import { DaemonRequests } from "../../src/window_host/requests";
import { routedDaemon } from "../../src/window_host/routed_daemon";
import { ServiceLink } from "../../src/window_host/service_link";
import { scratchDir } from "../library/scratch_folders";
import { answerHashOf, daemonCall, rawOf, sameAnswer } from "./answers";
import type { ReadCase } from "./read_cases";
import { runReadCase } from "./read_checks";
import { caseReadRefusals } from "./read_refusals";
import { openWorld } from "./read_world";
import { replaceCases } from "./replace_cases";
import { check, row, timed } from "./report";
import {
  oddSearchCases,
  searchGetCases,
  searchPostCases,
  searchRegexCases,
} from "./search_cases";
import { caseSearchLarge } from "./search_large_bodies";
import { caseSearchPatterns } from "./search_patterns";
import { oddSearchWorkspace, searchWorkspace, unlockSearch } from "./search_workspaces";
import { hostEnd, newService, rawLink, rawRead } from "./service_links";
import { session } from "./test_daemon";
import type { Fixture } from "./workspaces";

TS
move "$D/searches.ts" searchWorld caseSearchRefusals caseSearchCancel +caseSearches
```

10. The writes:

```
cat > "$D/write_cases.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The saves of the write group, `PUT /file`: every encoding, base, path and body, and who answers each.

import { createHash } from "node:crypto";
import * as fs from "node:fs";
import { join } from "node:path";

TS
move "$D/write_cases.ts" +WriteCase WriteBody hashOfFile +asText +bodyFor +served refused delegated hashed +writeCases

cat > "$D/write_worlds.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// Three workspaces written alike, with a session and a record each: one the daemon saves into, one the
// service host, one the window host's routing. Their trees are read with modes and hashes, their records
// by the edits they hold, and every edit the service host asks the daemon to record is written down.

import { spawnSync } from "node:child_process";
import * as fs from "node:fs";
import { symlinkSync } from "node:fs";
import { join } from "node:path";
import { isDeepStrictEqual } from "node:util";
import { MessageChannel, type MessagePort as NodePort } from "node:worker_threads";
import { FileService, type TraceReport } from "../../src/service_host/files";
import {
  daemonAppender,
  type RecordAppender,
  type RecordEdit,
} from "../../src/service_host/write";
import { DaemonRequests } from "../../src/window_host/requests";
import { routedDaemon } from "../../src/window_host/routed_daemon";
import { ServiceLink } from "../../src/window_host/service_link";
import { daemonAt } from "../library/daemon_client";
import { scratchDir } from "../library/scratch_folders";
import { check, hash } from "./report";
import { hostEnd, rawLink } from "./service_links";
import { local } from "./test_daemon";
import { BOM, put, repoWorkspace, utf16, type Fixture } from "./workspaces";

TS
move "$D/write_worlds.ts" WRITE_EXTRAS +WriteWorld +treeOf writeWorkspace writeWorld +Asked countingAppender WriteSide +writeSide +WriteTrio PYTHON_RECORD +recordEdits +newTrio

cat > "$D/write_checks.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// One save sent to all three answerers, and the answers, the tags, the edits asked of the record and the
// three trees compared. The daemon writes a file with mode 0600; the service host keeps the mode a file
// has, and gives a new one 0666 under the umask.

import { isDeepStrictEqual } from "node:util";
import { WRITE_TEMP_PREFIX } from "../../src/service_host/daemon_forms";
import type { TraceReport } from "../../src/service_host/files";
import type { RecordEdit } from "../../src/service_host/write";
import { Signal } from "../../src/shared/signals.gen";
import { answerHashOf, daemonCall, rawOf, sameAnswer, type Raw } from "./answers";
import { check, noteTime, row } from "./report";
import { rawRead } from "./service_links";
import { asText, bodyFor, type WriteCase } from "./write_cases";
import { treeOf, type Asked, type WriteTrio, type WriteWorld } from "./write_worlds";

TS
move "$D/write_checks.ts" saveTarget +runWriteCase runWriteCaseTimed WriteOutcome checkWriteServed viewOf WriteRefused checkWriteDaemons

cat > "$D/write_failures.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// A save that goes wrong in the service host: a busy record, one that does not answer, a cancel before
// and after the record is asked, and a rename that fails. The file is whole or as it was.

import * as fs from "node:fs";
import { unlinkSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { setTimeout as sleep } from "node:timers/promises";
import { FileService, type TraceReport } from "../../src/service_host/files";
import {
  writeInWorkspace,
  type RecordAppend,
  type RecordAppender,
} from "../../src/service_host/write";
import { FileWrittenWritten, Signal } from "../../src/shared/signals.gen";
import { scratchDir } from "../library/scratch_folders";
import { check } from "./report";
import { rawLink } from "./service_links";

TS
move "$D/write_failures.ts" Scratch scratchWorkspace saveOf temporaries appended noSignal caseWriteBusy caseWriteSilent caseWriteCancelBefore +caseWriteFailures caseWriteRenameFails caseWriteCancelAfter

cat > "$D/writes.ts" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The write group: which requests the window host routes as a save, the cases on a record and off one,
// what the three records hold after them, the refused sessions and the failures.

import { mkdirSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { FileWrittenWritten, Signal } from "../../src/shared/signals.gen";
import { movedRequest } from "../../src/window_host/moved_routes";
import { scratchDir } from "../library/scratch_folders";
import { answerHashOf, daemonCall, rawOf, sameAnswer } from "./answers";
import { check, hash, row, timed } from "./report";
import { session } from "./test_daemon";
import { served, writeCases } from "./write_cases";
import { runWriteCase } from "./write_checks";
import { caseWriteFailures } from "./write_failures";
import { newTrio, recordEdits, writeSide } from "./write_worlds";

TS
move "$D/writes.ts" caseWrites caseWriteOffRecord caseWriteRefusals checkWriteRouting +caseWriteGroup
```

11. The two things a move changes inside a body:

```
perl -pi -e 's/\bnoteTime\(currentGroup, /noteTime(/' "$D/read_checks.ts" "$D/search_patterns.ts" "$D/write_checks.ts"
perl -pi -e 's/join\(__dirname, "\.\."\)/join(__dirname, "..", "..")/' "$D/diff_git_failures.ts" "$D/search_large_bodies.ts" "$D/search_patterns.ts" "$D/write_worlds.ts"
```

12. **`harness/file_service_parity.ts`**. Four declarations are left in it, and the file is written whole:

```
test "$(grep -oE '^(async )?(function|interface|type|const|let) \w+' "$E" | awk '{print $NF}' | LC_ALL=C sort | tr '\n' ' ')" = "SOCKET_PATH_LIMIT exitAfterFlush main runGroups "
cat > "$E" <<'TS'
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// harness/file_service_parity.ts: the file service in the service host answers what the daemon answers.
//
// A Node script, no Electron. It starts the daemon from server.py on a fresh state root and runs the
// cases of each moved route against the daemon over HTTP, the service host's file service over a port,
// and the window host's routing of the page's requests over that service. Each answerer that changes
// files has a workspace of its own, built the same way.
//
// FILE_PARITY_ONLY=watch, reads, listing, diff, search or write runs that group alone. Exit 0: every
// check held. Exit 1: a check failed. Exit 2: the run itself failed.

import { daemonSocketPath } from "../src/window_host/requests";
import { caseDiffs } from "./file_service_parity/diffs";
import { caseListings } from "./file_service_parity/listings";
import { caseReads } from "./file_service_parity/reads";
import { printVerdict, runGroup } from "./file_service_parity/report";
import { caseSearches } from "./file_service_parity/searches";
import { local } from "./file_service_parity/test_daemon";
import { checkIgnored, watchCases } from "./file_service_parity/watch_cases";
import { caseWriteGroup } from "./file_service_parity/writes";

const SOCKET_PATH_LIMIT = 104;

function exitAfterFlush(code: number): void {
  process.stderr.write("", () => process.stdout.write("", () => process.exit(code)));
}

async function runGroups(only: string | undefined, socketPath: string): Promise<void> {
  const groups: Array<[string, (socketPath: string) => Promise<void>]> = [
    ["watch", watchCases],
    ["reads", caseReads],
    ["listing", caseListings],
    ["diff", caseDiffs],
    ["search", caseSearches],
    ["write", caseWriteGroup],
  ];
  for (const [name, run] of groups)
    if (only === undefined || only === name) await runGroup(name, () => run(socketPath));
}

async function main(): Promise<number> {
  checkIgnored();
  delete process.env.SUBSTRATE_DAEMON_SOCK;
  const socketPath = daemonSocketPath({ SUBSTRATE_HOME: local.substrateHome });
  if (socketPath.length >= SOCKET_PATH_LIMIT)
    throw new Error(
      `the daemon's socket path is ${socketPath.length} bytes; a Unix socket allows ${SOCKET_PATH_LIMIT - 1}: ${socketPath}`,
    );
  try {
    await local.start();
    await runGroups(process.env.FILE_PARITY_ONLY, socketPath);
  } finally {
    await local.stop();
  }
  return printVerdict();
}

main()
  .then((code) => exitAfterFlush(code))
  .catch((err: unknown) => {
    console.error(
      `file_service_parity: FAIL (no verdict) — ${err instanceof Error ? (err.stack ?? err.message) : String(err)}`,
    );
    exitAfterFlush(2);
  });
TS
```

13. **`scripts/checks/smallest_test_set.ts`**, `selectGates`, whole. New:

```ts
function isPartOf(path: string, gate: string): boolean {
  return path === gate || path.startsWith(gate.replace(/\.ts$/, "/"));
}

function selectGates(changed: string[], base: string): string[] {
  return gateIndex
    .filter((entry) =>
      changed.some((path) => isPartOf(path, entry.path) && changesMoreThanImports(base, path)),
    )
    .map((entry) => entry.name);
}
```

14. **`src/service_host/py_regex.ts`**, in its opening text. Old:

```ts
// harness/file_service_parity.ts `caseSearchPatterns` runs the daemon's own `search_regex` and this
// module over a generated set of patterns and lines and compares every match.
```

New:

```ts
// harness/file_service_parity/search_patterns.ts runs the daemon's own `search_regex` and this module
// over a generated set of patterns and lines and compares every match.
```

15. **`WORKING_AGREEMENT.md`**. In "Node 24.22.0 and Python 3.14: search and replace", "Evidence". Old:

```
`harness/file_service_parity.ts` `caseSearchPatterns` runs
```

New:

```
`harness/file_service_parity/search_patterns.ts` `caseSearchPatterns` runs
```

In the registry, the row "The flow runner's parts". Old:

```
`window_host_requests.ts`, `file_service_parity.ts`, `trace_inherit.ts`,
```

New:

```
`window_host_requests.ts`, `file_service_parity/test_daemon.ts`, `trace_inherit.ts`,
```

Below the row "The flow runner: which flows a shakeout run walks", a new one:

```
| The parity gate: the service host's file service answers what the daemon answers | `harness/file_service_parity.ts`, the entry, and `harness/file_service_parity/` | `report.ts` holds the checks, the parity table and the times, and alone writes them; `test_daemon.ts` the server; `answers.ts`, `workspaces.ts` and `service_links.ts` what every group uses. Each group has a module that runs it (`watch_cases.ts`, `reads.ts`, `listings.ts`, `diffs.ts`, `searches.ts`, `writes.ts`) with its workspaces, cases and checks beside it. |
```

16. The format as the commit hook gives it, the opening texts wrapped at 100 columns among it, and the files known to git:

```
uv run --project ../substrate python ../substrate/scripts/wrap_comments.py "$E" "$D"/*.ts scripts/checks/smallest_test_set.ts src/service_host/py_regex.ts
npx prettier --write --log-level warn "$E" "$D"/*.ts scripts/checks/smallest_test_set.ts src/service_host/py_regex.ts
git add "$D"
```

17. The held findings follow the code. No count may grow:

```
npx eslint "$E" "$D" --suppress-rule id-length --pass-on-unpruned-suppressions
npx eslint "$E" "$D" --prune-suppressions
node -e '
const { execFileSync } = require("node:child_process");
const { readFileSync } = require("node:fs");
const count = (text) => Object.entries(JSON.parse(text)).filter(([path]) => path.startsWith("harness/file_service_parity")).flatMap(([, rules]) => Object.entries(rules)).reduce((held, [rule, { count }]) => ({ ...held, [rule]: (held[rule] ?? 0) + count }), {});
const before = count(execFileSync("git", ["show", "HEAD:eslint-suppressions.json"], { encoding: "utf8" }));
const after = count(readFileSync("eslint-suppressions.json", "utf8"));
console.log(before, after);
process.exit(Object.keys(after).every((rule) => after[rule] <= (before[rule] ?? 0)) ? 0 : 1);
'
PYTHONPATH=scripts/checks uv run --project . python - <<'PY'
from pathlib import Path

from baselines.entries import read_counts, write_baseline
from check_file_size import LIMIT, file_size
from check_names import findings

BASELINES = Path("scripts/checks/baselines")
GATE = "substrate-ui/harness/file_service_parity"
files = [Path(f"{GATE}.ts"), *(Path("substrate-ui") / path for path in sorted(Path("harness/file_service_parity").glob("*.ts")))]
assert [path.as_posix() for path in files if file_size(path) > LIMIT] == []
names = read_counts(BASELINES / "names.json")
held = sum(count for path, count in names.items() if path.startswith(GATE))
now = {path.as_posix(): len(findings(path)) for path in files if findings(path)}
assert sum(now.values()) <= held, (held, now)
write_baseline(BASELINES / "names.json", {path: count for path, count in names.items() if not path.startswith(GATE)} | now)
sizes = read_counts(BASELINES / "file_size.json")
del sizes[f"{GATE}.ts"]
write_baseline(BASELINES / "file_size.json", sizes)
PY
git diff --stat -- eslint-suppressions.json scripts/checks/baselines
```

### Content assertions

- The entry holds no case: `sh -c 'test "$(wc -l < harness/file_service_parity.ts)" -lt 100'`
- Only `report.ts` keeps a state of its own: `sh -c 'test "$(grep -lE "^(export )?let " harness/file_service_parity/*.ts)" = harness/file_service_parity/report.ts'`
- No opening text tells of sprints: `sh -c '! grep -rnEi "sprint|card [0-9]|stage [0-9]|652|713" harness/file_service_parity.ts harness/file_service_parity --include="*.ts" | grep -E ":[0-9]+:// "'`
- In the same shell, the gate says the same before and after. What differs between any two runs is taken out of both: times, details, hashes and the totals of the patterns Python was too slow for:

```
export UV_PYTHON=3.14.4 UV_PROJECT_ENVIRONMENT=/tmp/python314
npx tsx harness/file_service_parity.ts > "$kept/after" 2> "$kept/after.errors"
unset UV_PYTHON UV_PROJECT_ENVIRONMENT
said() { grep -vE '^(TIME  |  )' "$1" | sed -E -e 's/ — .*//' -e 's/^(equal   |DIFFER  )([^|]*) \| (.*) \| [^|]* \| [^|]*$/\1\2 | \3/'; }
said "$kept/before" > "$kept/before.said"; said "$kept/after" > "$kept/after.said"
test "$(grep -c '^PASS' "$kept/before.said")" -ge 3000
cmp "$kept/before.said" "$kept/after.said"
tail -n 1 "$kept/after" | grep -qx 'file_service_parity: ok'
```

- Both runs timed the same cases, in the same groups and order:

```
cmp <(sed -nE 's/^(TIME  .*) \| [0-9]+ ms$/\1/p' "$kept/before") <(sed -nE 's/^(TIME  .*) \| [0-9]+ ms$/\1/p' "$kept/after")
```

- A check that fails still fails the gate. The command plants a wrong answer in one module and takes it out again:

```
sh -c 'cp harness/file_service_parity/answers.ts "$TMPDIR/answers.kept"; perl -0pi -e "s/a\.body\.equals\(b\.body\)/!a.body.equals(b.body)/" harness/file_service_parity/answers.ts; FILE_PARITY_ONLY=reads UV_PYTHON=3.14.4 UV_PROJECT_ENVIRONMENT=/tmp/python314 npx tsx harness/file_service_parity.ts > "$TMPDIR/planted" 2>&1; code=$?; cp "$TMPDIR/answers.kept" harness/file_service_parity/answers.ts; test "$code" -eq 1 && grep -q "check(s) FAILED" "$TMPDIR/planted"'
```

- A change in a module alone selects the gate. Before the commit the entry differs from `HEAD`, and would select the gate by its own path. So the command first writes the files as they stand into a commit that no branch and no stash holds, changes one module, and asks what differs from that commit: the module, and nothing else. It puts the module back:

```
bash -c '
set -eu
module=harness/file_service_parity/answers.ts
kept=$(mktemp -d)
state=$(git stash create); state=${state:-HEAD}
cp "$module" "$kept/answers.ts"
trap "cp \"$kept/answers.ts\" \"$module\"" EXIT
printf "export const PROBE = 1;\n" >> "$module"
test "$(git diff --name-only "$state")" = "$module"
npx tsx scripts/checks/smallest_test_set.ts --base "$state" > "$kept/selected"
test "$(sed "1,/^gates:$/d" "$kept/selected")" = "  file_service_parity"
'
```

### Command exit codes

- `npm run --silent typecheck` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint harness/file_service_parity.ts harness/file_service_parity scripts/checks/smallest_test_set.ts src/service_host/py_regex.ts` returns 0
- `npx prettier --check --log-level warn harness/file_service_parity.ts harness/file_service_parity scripts/checks/smallest_test_set.ts src/service_host/py_regex.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/file_service_parity.ts harness/file_service_parity/*.ts` returns 0
- `uv run --project . python scripts/checks/check_file_size.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_gate_index.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_harness_embedded_python.py -q -p no:cacheprovider` returns 0

## observation contract

The gate is its own observation: it starts the server, asks all three answerers and compares them. The comparison above holds its 3,000 checks to the same words, order and verdict, and the planted fault shows it still fails.

## rules

- 11: a group is known to the entry by the one function that runs it.
- 14: the report prints each table in a function; the verdict calls them.
- 15: what a run has found has one module that writes it. A timing takes its group from there, so no caller passes it.
- 12: existing parts used: the functions as they stand, `read_counts`, `write_baseline`, `findings`, `file_size`.

## done criteria

No file of the gate is over 500 lines, and it says what it said.

## notes

One card carries the cut, by the rule of `CHUNKS.md`: a mechanical change that tools make whole is not cut into hand-made pieces. `move` moves text and writes none.

Both runs take about 90 seconds each, one after the other, with nothing beside them: some checks read a clock.

If `tsc` or ESLint names an import that is missing or not used, an earlier card changed which module holds the name. The builder stops there (E4).

`make`, which puts a route and a query into a case, stands five times in the case modules, and `git` runs of the fixtures are as they were: this card moves bodies and joins none.

The module `test_daemon.ts` makes the server's handle when it loads, as the file did.

`git stash create` writes a commit and changes neither the files, the index nor the list of stashes, which the worktrees share.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file cut, with what names its inside: one concept.

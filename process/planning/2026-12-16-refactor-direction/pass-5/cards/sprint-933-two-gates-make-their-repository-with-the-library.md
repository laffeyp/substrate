---
id: 933
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 933 — two gates make their repository with the library

*Committed in substrate-ui.*

## scope

`harness/shakeout/session_hunks.ts` and `harness/shakeout/sent_message_chips.ts` make and commit their git repository with `harness/library/scratch_repository.ts`, and their two copies of `git` go. `sent_message_chips.ts` also waits with `untilSettled` of `harness/library/window_reading.ts`, so its copy, `until`, goes too. Their descriptions tell no history.

## prerequisites

- 821 (changes an import of `session_hunks.ts`)
- 876

## context_files

- `../standards/python-form.md`, rules 8 and 12
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/shakeout/session_hunks.ts`, as card 821 leaves it
- `harness/shakeout/sent_message_chips.ts`
- `harness/library/scratch_repository.ts`, `git`, `initRepository`, `commitAll`
- `harness/library/window_reading.ts`, `untilSettled`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same git commands run in the same order: `init -q -b main`, the two settings of `gate`, `add -A`, `commit -q -m base`. The repositories stand at the same paths under `harness/shakeout/.scratch/` and are removed as before.
- Every check, printed line, screenshot and exit code stays; the screenshot of `sent_message_chips` still goes to `runs/packaged/sprint-452-<stamp>-<source|packaged>/`.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/session_hunks.ts`
- `harness/shakeout/sent_message_chips.ts`
- `eslint-suppressions.json`, by ESLint's own command

### Edits

1. **`harness/shakeout/session_hunks.ts`**. The comment below the two license lines goes, whole, down to the first empty line. New:

```ts
// One file's hunks through the running app. A real repository (main with src/menu.ts) is bound
// through the picker; in the session's workspace src/menu.ts is then changed and src/new.ts added,
// uncommitted (the base is the branch's own last commit). The window reads
// GET /api/session/<id>/diff?path= for both files and for a path outside the workspace, through the
// pane's own client, so each read runs the way every request does (the page, the window host, the
// service host). The answer's hunk headers must equal `git diff -U0 HEAD` (a new file: against
// nothing, `git diff --no-index`); after close, the trace must hold DIFF_READ base head with each
// read's hunk count (main writes it for the service host, main.jsonl), and the outside path a 400,
// which the service host does not answer: a relay in front of the daemon's socket saw no diff
// request but that one.
// SHAKEOUT_APP=<Substrate.app> runs the bundle.
```

The imports. Old:

```ts
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
```

New:

```ts
import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
```

Old:

```ts
import { watchDaemon } from "../library/daemon_relay";
import { readsNotAtDaemon } from "../library/service_host_route_checks";
```

New:

```ts
import { watchDaemon } from "../library/daemon_relay";
import { commitAll, git, initRepository } from "../library/scratch_repository";
import { readsNotAtDaemon } from "../library/service_host_route_checks";
```

The copy of `git` goes, with the empty line below it. Old:

```ts
const git = (cwd: string, ...args: string[]) =>
  execFileSync("git", ["-C", cwd, ...args], { encoding: "utf8" });
```

In `main`. Old:

```ts
  git(repo, "init", "-q", "-b", "main");
  git(repo, "config", "user.email", "gate@example.invalid");
  git(repo, "config", "user.name", "gate");
  writeFileSync(join(repo, "src/menu.ts"), "a\nb\nc\nd\n");
  git(repo, "add", "-A");
  git(repo, "commit", "-q", "-m", "base");
```

New:

```ts
  initRepository(repo);
  writeFileSync(join(repo, "src/menu.ts"), "a\nb\nc\nd\n");
  commitAll(repo);
```

2. **`harness/shakeout/sent_message_chips.ts`**, lines 3–6. Old:

```ts
// The sent message shows its chips (sprint 452; roadmap r13 E10.2; ADD-TO-MESSAGE-2026-11-10-r3,
// what you see; D94). A repository written here holds src/cart.ts; the deterministic driver.
// ⌥-click on cart.ts in the editor's tree adds its chip; a chip for gone.ts, a file that is not
// there, is put in the bar's store (the tree offers no missing file). "look" is sent. These agree:
```

New:

```ts
// The sent message shows its chips. A repository written here holds src/cart.ts; the deterministic
// driver. ⌥-click on cart.ts in the editor's tree adds its chip; a chip for gone.ts, a file that is
// not there, is put in the bar's store (the tree offers no missing file). "look" is sent. These
// agree:
```

The imports. Old:

```ts
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
```

New:

```ts
import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
```

Old:

```ts
import { settled, waitForApp } from "../library/window_reading";
import { windowRecords } from "../library/trace_reading";
```

New:

```ts
import { untilSettled, waitForApp } from "../library/window_reading";
import { commitAll, initRepository } from "../library/scratch_repository";
import { windowRecords } from "../library/trace_reading";
```

The copy of `git` goes. Its text is the one quoted in step 1.

The function `until` goes, whole, from `async function until<T>(` to its closing brace.

In `main`. Old:

```ts
  git(repo, "init", "-q", "-b", "main");
  git(repo, "config", "user.email", "gate@example.invalid");
  git(repo, "config", "user.name", "gate");
  writeFileSync(join(repo, "src/cart.ts"), "export const total = 1;\n");
  git(repo, "add", "-A");
  git(repo, "commit", "-q", "-m", "base");
```

New:

```ts
  initRepository(repo);
  writeFileSync(join(repo, "src/cart.ts"), "export const total = 1;\n");
  commitAll(repo);
```

3. The calls of `until`, the layout, and the held counts of short names, which fall:

```
perl -pi -e 's{\bawait until\(}{await untilSettled(}' harness/shakeout/sent_message_chips.ts
npx prettier --write --log-level warn harness/shakeout/session_hunks.ts harness/shakeout/sent_message_chips.ts
npx eslint --prune-suppressions harness/shakeout/session_hunks.ts harness/shakeout/sent_message_chips.ts
```

### Content assertions

- `sh -c '! grep -nE "execFileSync|const git =|\buntil(<T>)?\(" harness/shakeout/session_hunks.ts harness/shakeout/sent_message_chips.ts'`
- `sh -c '! grep -nE "roadmap|\(sprint|; sprint|ADD-TO-MESSAGE|D94" harness/shakeout/session_hunks.ts harness/shakeout/sent_message_chips.ts'`
- `sh -c 'test "$(grep -c "await untilSettled(" harness/shakeout/sent_message_chips.ts)" -eq 4'`

### Command exit codes

Each returns 0:

- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/shakeout/session_hunks.ts harness/shakeout/sent_message_chips.ts`
- `npx prettier --check harness/shakeout/session_hunks.ts harness/shakeout/sent_message_chips.ts eslint-suppressions.json`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/session_hunks.ts harness/shakeout/sent_message_chips.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

For the close of the pass: `npx tsx harness/run_gates.ts --names session_hunks,sent_message_chips`. Both print their line `ok` as before and exit 0.

## rules

- 8: the descriptions name no sprint and no roadmap.
- 12: the helpers exist in the library and run the same commands.

## done criteria

Neither gate declares a call of git or a wait for the page.

## notes

`initRepository` also makes the folder; here it is there already, and `mkdirSync` with `recursive` does nothing then.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] Two files, one concept.

---
id: 934
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 934 — the image's gate and the spacing's measure use the library's repository

*Committed in substrate-ui.*

## scope

`harness/shakeout/image_chip_claude.ts` and `harness/shakeout/transcript_spacing.ts` make and commit their git repository with `harness/library/scratch_repository.ts`, and their two copies of `git` go. Their descriptions tell no history.

## prerequisites

- 876

## context_files

- `../standards/python-form.md`, rules 8 and 12
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/shakeout/image_chip_claude.ts`
- `harness/shakeout/transcript_spacing.ts`
- `harness/library/scratch_repository.ts`, `initRepository`, `commitAll`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same git commands run in the same order, in the same folders under `harness/shakeout/.scratch/`.
- Every check, printed line, screenshot and exit code stays; the screenshots still go to `runs/packaged/sprint-460-…` and `runs/packaged/sprint-479-…`.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/image_chip_claude.ts`
- `harness/shakeout/transcript_spacing.ts`
- `eslint-suppressions.json`, by ESLint's own command, where a held count falls

### Edits

1. **`harness/shakeout/image_chip_claude.ts`**, lines 3–6. Old:

```ts
// An image sent as a file chip goes as an image, and Claude Code opens it (sprint 460; roadmap r13
// E10.5; ADD-TO-MESSAGE-2026-11-10-r3 rule 7). The live roster's `claude` driver (Claude Code on
// this machine). A repository written here holds src/red.png, a 64×64 PNG of one colour, built by
// this gate. After a first turn, these agree:
```

New:

```ts
// An image sent as a file chip goes as an image, and Claude Code opens it. The live roster's
// `claude` driver (Claude Code on this machine). A repository written here holds src/red.png, a
// 64×64 PNG of one colour, built by this gate. After a first turn, these agree:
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
import { launchArgs } from "../library/launch";
import { settled, waitForApp } from "../library/window_reading";
```

New:

```ts
import { launchArgs } from "../library/launch";
import { commitAll, initRepository } from "../library/scratch_repository";
import { settled, waitForApp } from "../library/window_reading";
```

The copy of `git` goes. Old:

```ts
const REPO_ROOT = join(__dirname, "..", "..");
const git = (cwd: string, ...args: string[]) =>
  execFileSync("git", ["-C", cwd, ...args], { encoding: "utf8" });
```

New:

```ts
const REPO_ROOT = join(__dirname, "..", "..");
```

In `main`. Old:

```ts
  git(repo, "init", "-q", "-b", "main");
  git(repo, "config", "user.email", "gate@example.invalid");
  git(repo, "config", "user.name", "gate");
  writeFileSync(join(repo, "src/red.png"), solidPng(64, 64, [220, 20, 20]));
  writeFileSync(join(repo, "README.md"), "a test repository\n");
  git(repo, "add", "-A");
  git(repo, "commit", "-q", "-m", "base");
```

New:

```ts
  initRepository(repo);
  writeFileSync(join(repo, "src/red.png"), solidPng(64, 64, [220, 20, 20]));
  writeFileSync(join(repo, "README.md"), "a test repository\n");
  commitAll(repo);
```

2. **`harness/shakeout/transcript_spacing.ts`**. The comment below the two license lines goes, whole, down to the first empty line. New:

```ts
// The transcript's line spacing, measured on the screen. The deterministic driver; a message long
// enough to wrap is sent. In the pane, in meta (⌘M) and in the editor's terminal (⌘⇧E), the
// message's row is cut from a screenshot, its pixel rows that hold ink are grouped into text lines,
// and the pitch between the starts of consecutive lines is 20 px ± 1 at 13 px type (1.54). The same
// is asked under the look `original` from Settings, where each place has a spacing of its own (26,
// 25.35 and 22.1 px), and under `new` again; of the code's lines in the editor (20 px new, 23 px
// original); and in the pane the message's text is at least 8 L* brighter than the reply's in both
// looks. Prints each place's pitch and lightness. SHAKEOUT_APP=<Substrate.app> runs the bundle.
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
import { launchArgs } from "../library/launch";
import { revealByWheel } from "../library/transcript_reveal";
```

New:

```ts
import { launchArgs } from "../library/launch";
import { commitAll, initRepository } from "../library/scratch_repository";
import { revealByWheel } from "../library/transcript_reveal";
```

The copy of `git` goes; its text and its place, below `REPO_ROOT`, are those quoted in step 1.

In `main`. Old:

```ts
  mkdirSync(repo, { recursive: true });
  git(repo, "init", "-q", "-b", "main");
  git(repo, "config", "user.email", "gate@example.invalid");
  git(repo, "config", "user.name", "gate");
```

New:

```ts
  initRepository(repo);
```

Old:

```ts
  git(repo, "add", "-A");
  git(repo, "commit", "-q", "-m", "base");
```

New:

```ts
  commitAll(repo);
```

3. `npx eslint --prune-suppressions harness/shakeout/image_chip_claude.ts harness/shakeout/transcript_spacing.ts`

### Content assertions

- `sh -c '! grep -nE "execFileSync|const git =|\bgit\(" harness/shakeout/image_chip_claude.ts harness/shakeout/transcript_spacing.ts'`
- `sh -c '! grep -nE "roadmap|Architect|ADD-TO-MESSAGE|[Ss]print [0-9]" harness/shakeout/image_chip_claude.ts harness/shakeout/transcript_spacing.ts'`
- `sh -c 'test "$(grep -hcE "^  (initRepository|commitAll)\(repo\);" harness/shakeout/image_chip_claude.ts harness/shakeout/transcript_spacing.ts | sort -u)" = 2'`

### Command exit codes

Each returns 0:

- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/shakeout/image_chip_claude.ts harness/shakeout/transcript_spacing.ts`
- `npx prettier --check harness/shakeout/image_chip_claude.ts harness/shakeout/transcript_spacing.ts eslint-suppressions.json`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/image_chip_claude.ts harness/shakeout/transcript_spacing.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

For the close of the pass: `npx tsx harness/run_gates.ts --names image_chip_claude`, with Claude Code logged in. It prints its line `ok` as before and exits 0. `transcript_spacing` is of kind `measurement` and is not run for a pass.

## rules

- 8: the descriptions name no sprint, no roadmap and no person.
- 12: the helpers exist in the library and run the same commands.

## done criteria

Neither file declares a call of git.

## notes

`until` of `image_chip_claude.ts` stays: it cuts the value in its failure at 600 characters, and `untilSettled` of the library does not.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] Two files, one concept.

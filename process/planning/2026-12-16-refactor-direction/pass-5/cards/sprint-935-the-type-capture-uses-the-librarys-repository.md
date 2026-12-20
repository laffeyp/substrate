---
id: 935
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 935 — the capture of the type uses the library's repository

*Committed in substrate-ui.*

## scope

`harness/shakeout/type_metrics.ts` makes and commits its git repository with `harness/library/scratch_repository.ts`, and its copy of `git` goes. Its description tells no history.

## prerequisites

- 876

## context_files

- `../standards/python-form.md`, rules 8 and 12
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/shakeout/type_metrics.ts`
- `harness/library/scratch_repository.ts`, `initRepository`, `commitAll`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same git commands run in the same order, in the same folder under `harness/shakeout/.scratch/`. Every printed line stays.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/type_metrics.ts`
- `eslint-suppressions.json`, by ESLint's own command, where a held count falls

### Edits

1. Lines 3–7. Old:

```ts
// The type as drawn (the Architect, 2026-11-11: the substrate terminal pane "looks like it's like
// 1.5 spaced"). Launches the app with the deterministic driver, sends one message, opens a file in
// the editor, and prints, for each text block, the computed font family, size, line height and
// their ratio. A capture, not a gate: it reports, it asserts nothing. SHAKEOUT_APP=<Substrate.app>
// runs the bundle.
```

New:

```ts
// The type as drawn. Launches the app with the deterministic driver, sends one message, opens a
// file in the editor, and prints, for each text block, the computed font family, size, line height
// and their ratio. A capture, not a gate: it reports, it asserts nothing.
// SHAKEOUT_APP=<Substrate.app> runs the bundle.
```

2. The imports and the copy of `git`. Old:

```ts
import { execFileSync } from "node:child_process";
import { mkdirSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { _electron as electron, type Page } from "playwright";
import { bindPaneAsUser } from "../library/binding";
import { launchArgs } from "../library/launch";
import { settled, waitForApp } from "../library/window_reading";

const git = (cwd: string, ...args: string[]) =>
  execFileSync("git", ["-C", cwd, ...args], { encoding: "utf8" });
const returned = (win: Page) =>
```

New:

```ts
import { rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { _electron as electron, type Page } from "playwright";
import { bindPaneAsUser } from "../library/binding";
import { launchArgs } from "../library/launch";
import { commitAll, initRepository } from "../library/scratch_repository";
import { settled, waitForApp } from "../library/window_reading";

const returned = (win: Page) =>
```

3. In `main`. Old:

```ts
  mkdirSync(repo, { recursive: true });
  git(repo, "init", "-q", "-b", "main");
  git(repo, "config", "user.email", "gate@example.invalid");
  git(repo, "config", "user.name", "gate");
  writeFileSync(join(repo, "main.rs"), "fn main() {\n    let total = 42;\n}\n");
  git(repo, "add", "-A");
  git(repo, "commit", "-q", "-m", "base");
```

New:

```ts
  initRepository(repo);
  writeFileSync(join(repo, "main.rs"), "fn main() {\n    let total = 42;\n}\n");
  commitAll(repo);
```

4. `npx eslint --prune-suppressions harness/shakeout/type_metrics.ts`

### Content assertions

- `sh -c '! grep -nE "execFileSync|mkdirSync|\bgit\(|Architect" harness/shakeout/type_metrics.ts'`

### Command exit codes

Each returns 0:

- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/shakeout/type_metrics.ts`
- `npx prettier --check harness/shakeout/type_metrics.ts eslint-suppressions.json`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/type_metrics.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

None at the close: `type_metrics` is of kind `measurement` and is not run for a pass. Run by hand, `npx tsx harness/shakeout/type_metrics.ts` prints its two lists, `PANE` and `EDITOR`.

## rules

- 8: the description names no person and no date.
- 12: the helpers exist in the library and run the same commands.

## done criteria

The file declares no call of git.

## notes

none

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract says why nothing runs at the close.
- [x] One file, one concept.

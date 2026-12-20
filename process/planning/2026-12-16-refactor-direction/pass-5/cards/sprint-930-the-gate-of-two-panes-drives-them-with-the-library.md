---
id: 930
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 930 — the gate of two panes drives them with the library

*Committed in substrate-ui.*

## scope

`harness/shakeout/editor_two_panes.ts` takes a pane's first turn, opens the editor and leaves it with the functions of `harness/library/pane_driving.ts`, and its own three copies go. Its description tells no history.

## prerequisites

- 876

## context_files

- `../standards/python-form.md`, rules 8 and 12
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/shakeout/editor_two_panes.ts`
- `harness/library/pane_driving.ts`, `firstTurn`, `openEditor`, `leaveEditor`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The gate takes the same steps with the same time limits, asks the same of the tabs, the text and the trace, and prints and returns what it did.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/editor_two_panes.ts`
- `eslint-suppressions.json`, by ESLint's own command

### Edits

1. Lines 3–6. Old:

```ts
// Each pane's editor keeps its own tabs (sprint 499). Before, one editor store per window held
// every pane's tabs, so pane 2's editor drew pane 1's tab names, files of another session's
// workspace that do not open there. The gate binds two panes to two real fixture folders
// (harness/fixtures/code, copied), opens files in each pane's editor, and reads after each switch:
```

New:

```ts
// Each pane's editor keeps its own tabs: pane 2's editor never draws pane 1's tab names, files of
// another session's workspace that do not open there. The gate binds two panes to two real fixture
// folders (harness/fixtures/code, copied), opens files in each pane's editor, and reads after each
// switch:
```

2. The imports. Old:

```ts
import { launchArgs } from "../library/launch";
import { settled, waitForApp } from "../library/window_reading";
```

New:

```ts
import { launchArgs } from "../library/launch";
import { firstTurn, leaveEditor, openEditor } from "../library/pane_driving";
import { settled, waitForApp } from "../library/window_reading";
```

3. The three functions `firstTurn`, `openEditor` and `leaveEditor` go, whole, each with the empty line below it: from `async function firstTurn(win: Page, pane: number): Promise<void> {` to the line above `async function open(win: Page, rel: string, root: string): Promise<void> {`.

4. The held count of short names falls: `npx eslint --prune-suppressions harness/shakeout/editor_two_panes.ts`

### Content assertions

- `sh -c '! grep -nEi "sprint|function (firstTurn|openEditor|leaveEditor)" harness/shakeout/editor_two_panes.ts'`
- `sh -c 'test "$(grep -cE "await (firstTurn|openEditor|leaveEditor)\(" harness/shakeout/editor_two_panes.ts)" -eq 7'`

### Command exit codes

Each returns 0:

- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/shakeout/editor_two_panes.ts`
- `npx prettier --check harness/shakeout/editor_two_panes.ts eslint-suppressions.json`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/editor_two_panes.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

For the close of the pass: `npx tsx harness/run_gates.ts --names editor_two_panes`. Its line `ok` names the tabs of both panes and the tab counts of `EDITOR_DRAWN`, as before, and it exits 0.

## rules

- 8: the description names no sprint.
- 12: the three functions exist in the library.

## done criteria

The gate declares no driver of a pane that the library holds.

## notes

One text differs. When the first turn does not return within 30 s, the failure reads `waitForExpression: timeout 30000 ms exceeded: …` where it read Playwright's own words for the same limit. The question asked of the page and the limit are the same.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] One file, one concept.

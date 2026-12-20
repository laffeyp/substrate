---
id: 931
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 931 — two gates click the menu with the library

*Committed in substrate-ui.*

## scope

`harness/shakeout/menu_commands.ts` and `harness/shakeout/new_window.ts` click a menu item with `clickMenuItem` of `harness/library/main_process_driving.ts`, and their two copies of it go. Their descriptions tell no history.

## prerequisites

- 876

## context_files

- `../standards/python-form.md`, rules 8 and 12
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/shakeout/menu_commands.ts`, `harness/shakeout/new_window.ts`
- `harness/library/main_process_driving.ts`, `clickMenuItem`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both gates click the same items in the same order. An item that is not there still fails with `menu item not found: <id>`. Every check, printed line and exit code stays.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/menu_commands.ts`
- `harness/shakeout/new_window.ts`
- `eslint-suppressions.json`, by ESLint's own command

### Edits

1. **`harness/shakeout/menu_commands.ts`**, lines 3–8. Old:

```ts
// The menu's Settings… and Close Pane (sprint 210; plan PLAN-2026-11-04-shell-to-react-r5.md, A12).
//
// Both items are clicked with Menu.getMenuItemById(...).click(), as electron_menu.ts does. ⌘W is
// Close Pane's accelerator; a synthetic ⌘W does not reach it (sprint 209), so the gate checks the
// item's accelerator and clicks the item. Close Pane ends the focused pane's session and removes
// the pane; on the last pane it does nothing.
```

New:

```ts
// The menu's Settings… and Close Pane.
//
// Both items are clicked with Menu.getMenuItemById(...).click(), as electron_menu.ts does. ⌘W is
// Close Pane's accelerator; a synthetic ⌘W does not reach it, so the gate checks the item's
// accelerator and clicks the item. Close Pane ends the focused pane's session and removes the pane;
// on the last pane it does nothing.
```

The imports. Old:

```ts
import { _electron as electron, type ElectronApplication, type Page } from "playwright";
```

New:

```ts
import { _electron as electron, type Page } from "playwright";
```

Old:

```ts
import { launchArgs } from "../library/launch";
import { settled, waitForApp } from "../library/window_reading";
```

New:

```ts
import { launchArgs } from "../library/launch";
import { clickMenuItem } from "../library/main_process_driving";
import { settled, waitForApp } from "../library/window_reading";
```

The function `clickMenu` goes, whole, with the empty line below it. Old:

```ts
async function clickMenu(app: ElectronApplication, id: string): Promise<void> {
  await app.evaluate(({ Menu }, itemId) => {
    const item = Menu.getApplicationMenu()?.getMenuItemById(itemId);
    if (!item) throw new Error("menu item not found: " + itemId);
    item.click();
  }, id);
}
```

2. **`harness/shakeout/new_window.ts`**, line 3. Old: `// New windows and the menu bar (UI sprint 147).` New:

```ts
// New windows and the menu bar.
```

Line 5. Old: `// Steps: read the application menu and check it against the card's table; bind window 1 and send;` New:

```ts
// Steps: read the application menu and check it against the table below; bind window 1 and send;
```

The imports. Old:

```ts
import { launchArgs } from "../library/launch";
import { waitForApp } from "../library/window_reading";
```

New:

```ts
import { launchArgs } from "../library/launch";
import { clickMenuItem } from "../library/main_process_driving";
import { waitForApp } from "../library/window_reading";
```

The function `clickMenu` goes, whole, with the empty line below it. Its text is the one quoted in step 1.

3. The calls, and the held counts, which fall:

```
perl -pi -e 's{\bclickMenu\(app, }{clickMenuItem(app, }' harness/shakeout/menu_commands.ts harness/shakeout/new_window.ts
npx prettier --write --log-level warn harness/shakeout/menu_commands.ts harness/shakeout/new_window.ts
npx eslint --prune-suppressions harness/shakeout/menu_commands.ts harness/shakeout/new_window.ts
```

### Content assertions

- `sh -c '! grep -nEi "sprint|PLAN-|\bclickMenu\b" harness/shakeout/menu_commands.ts harness/shakeout/new_window.ts'`
- `sh -c 'test "$(grep -c "clickMenuItem(app, " harness/shakeout/menu_commands.ts)" -eq 4'`
- `sh -c 'test "$(grep -c "clickMenuItem(app, " harness/shakeout/new_window.ts)" -eq 3'`

### Command exit codes

Each returns 0:

- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/shakeout/menu_commands.ts harness/shakeout/new_window.ts`
- `npx prettier --check harness/shakeout/menu_commands.ts harness/shakeout/new_window.ts eslint-suppressions.json`
- `npm run --silent cycles`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/menu_commands.ts harness/shakeout/new_window.ts`
- `uv run --project . python scripts/checks/check_names.py`
- `uv run --project . python scripts/checks/check_dead_code.py`
- `uv run --project . python scripts/checks/check_gate_index.py`
- `env -u SUBSTRATE_TEST_DESKTOP npx tsx harness/shakeout/new_window.ts`, which prints its one `SKIP` line and opens nothing

## observation contract

For the close of the pass: `npx tsx harness/run_gates.ts --names menu_commands`, and `SUBSTRATE_TEST_DESKTOP=1 npx tsx harness/run_gates.ts --names new_window` on the visible desktop. Both print their line `ok` as before and exit 0.

## rules

- 8: the descriptions name no sprint and no plan.
- 12: `clickMenuItem` exists in the library.

## done criteria

Neither gate declares a click of the menu.

## notes

`paneCount` of `menu_commands.ts` counts the panes that are drawn; `paneCount` of the library counts every pane. They answer different questions, and both stay.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] Two files, one concept.

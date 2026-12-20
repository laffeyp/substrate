# Sprint 746 — what the top bar's controls do

```yaml
---
id: 746
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: the seven actions of the top bar's controls, and their handing over to the bar after each commit, leave `web/app/App.tsx` for the class `TopBarControls` in `web/window/top_bar_controls.ts`.

## prerequisites

- 745

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/App.tsx`, as card 745 leaves it
- `web/window/top_bar.ts`, `web/window/top_bar_cards.ts`, `web/window/view_changes.ts`, `web/window/app_state.ts`, `web/window/pane_registry.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- After each commit the bar holds the actions of the pane that is focused then. When `App` unmounts, the bar's actions do nothing.

## artifact contract

### Files created

`web/window/top_bar_controls.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// What the top bar's controls do to the focused pane: rename it, open its cards, open a page, go to
// the meta view and back. App gives the bar the actions of the pane that has the focus.

import { ViewChangedCause } from "../vocabulary/signals.gen";
import { paneTitle, patchPane, type AppHost, type AppPane } from "./app_state";
import { Surface } from "./open_view";
import { controllerOf } from "./pane_registry";
import { setTopBarActions, type TopBarActions } from "./top_bar";
import type { TopBarCards } from "./top_bar_cards";
import type { ViewChanges } from "./view_changes";

export class TopBarControls {
  private readonly host: AppHost;
  private readonly cards: TopBarCards;
  private readonly viewChanges: ViewChanges;
  private takeBack: (() => void) | null = null;

  constructor(host: AppHost, cards: TopBarCards, viewChanges: ViewChanges) {
    this.host = host;
    this.cards = cards;
    this.viewChanges = viewChanges;
  }

  actOn(pane: AppPane): void {
    this.release();
    this.takeBack = setTopBarActions(this.actionsOf(pane));
  }

  release(): void {
    this.takeBack?.();
  }

  private actionsOf(pane: AppPane): TopBarActions {
    return {
      startEdit: () =>
        patchPane(this.host, pane.id, {
          editing: true,
          nameVal: paneTitle(this.host.state, pane),
        }),
      finishEdit: (name) => this.rename(name),
      toggleModelCard: () => this.cards.toggleModel(pane.id),
      toggleWsCard: () => this.cards.toggleWorkspace(pane.id),
      openRecords: () => this.viewChanges.togglePage(Surface.Records, ViewChangedCause.BUTTON),
      openStudio: () => this.viewChanges.togglePage(Surface.Studio, ViewChangedCause.BUTTON),
      toggleReveal: () => this.viewChanges.toggleMetaFromTopBar(),
    };
  }

  private rename(name: string | null): void {
    const { focused } = this.host.state;
    patchPane(this.host, focused, { editing: false });
    if (name) void controllerOf(focused)?.manifest.nameSession(name);
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the fields `topBarActs` and `offTopBarActs` and the method `finishEdit`. After the field `topBarCards` add `private readonly topBarControls = new TopBarControls(this, this.topBarCards, this.viewChanges);`.
2. In `computeViews` delete the assignment `this.topBarActs = { ... };`, whole, the last statement of the method.
3. In `publish` the lines

```tsx
    if (this.topBarVals && this.topBarActs) {
      topBar.set(this.topBarVals);
      this.offTopBarActs?.();
      this.offTopBarActs = setTopBarActions({
        ...this.topBarActs,
        finishEdit: (name) => this.finishEdit(name),
      });
    }
```

become

```tsx
    if (this.topBarVals) topBar.set(this.topBarVals);
    this.topBarControls.actOn(fp);
```

4. In `componentWillUnmount`, `this.offTopBarActs?.();` becomes `this.topBarControls.release();`.
5. Imports: the import `import { setTopBarActions, topBar, type TopBarActions, type TopBarState } from "../window/top_bar";` becomes `import { topBar, type TopBarState } from "../window/top_bar";`. After the import of `TopBarCards` add `import { TopBarControls } from "../window/top_bar_controls";`.

Settings the move takes with it:

6. `.dependency-cruiser-known-violations.json`: add, last in the list:

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/top_bar_controls.ts",
    "unresolvedTo": "../window/top_bar_controls",
    "dependencyTypes": [
      "local",
      "import"
    ],
    "rule": {
      "severity": "error",
      "name": "window-only-from-entry"
    }
  }
```

7. `scripts/baselines/entries/window-app.json`: if `scripts/check_file_size.py` says the value of `"substrate-ui/web/app/App.tsx"` is too high, it becomes the size it prints, about 1640.

### Content assertions

- `grep -q "export class TopBarControls" web/window/top_bar_controls.ts`
- `sh -c '! grep -nE "topBarActs|offTopBarActs|finishEdit|setTopBarActions" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/top_bar_controls.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/top_bar_controls.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/window/__tests__/top_bar.spec.ts`

## observation contract

At the close of the pass: the gates `naming_sessions`, `one_top_bar`, `action_signals`, `page_signals` and `view_signals`.

## done criteria

`App` makes one call after each commit, and the bar's actions are in `TopBarControls`.

## notes

`nameSession` gives a promise that the old line left unheld (one finding of `no-floating-promises`); `void` says that it is, and nothing else changes. It ends in its own handling of a refused name, in `web/controller/input/manifest_edit.ts`.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

# Sprint 745 — what the top bar shows

```yaml
---
id: 745
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Function: `App.topBarView`, which works out the top bar's 25 fields from the window's state and changes nothing, leaves `web/app/App.tsx` for `web/window/top_bar_view.ts`, with the label it reads through `App.driverLabelOf`.

## prerequisites

- 744

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/app/App.tsx`, as card 744 leaves it
- `web/window/top_bar.ts`, `web/window/run_initials/model_rows.ts`, `web/window/open_view.ts`, `web/window/app_state.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- Each field answers what it answers today for every state.

## artifact contract

### Files created

`web/window/top_bar_view.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// What the top bar shows for the focused pane: its status dot, its name and the open page, its
// driver and workspace with their cards, and the look of the page and view buttons.

import { paneDriverOf } from "../app/derive/app_inputs";
import type { PaneView } from "../controller";
import { LENGTH_DEFAULT, TONE_DEFAULT } from "../vocabulary/controls.gen";
import { PaneDrawnConnection } from "../vocabulary/signals.gen";
import { paneTitle, type AppPane, type AppState } from "./app_state";
import { metaBase, pageOf, Surface, type Page, type ViewState } from "./open_view";
import { chipLabel, driverLabel } from "./run_initials/model_rows";
import { workspaceCard, type TopBarState } from "./top_bar";

const LIT = "#e2e5e9";
const PLAIN = "#9aa0a8";
const NO_CONNECTION = "#4a4e55";

const DOT: Record<PaneDrawnConnection, string> = {
  [PaneDrawnConnection.IDLE]: NO_CONNECTION,
  [PaneDrawnConnection.CONNECTING]: "#82a5c8",
  [PaneDrawnConnection.CONNECTED]: "#7fb3b8",
  [PaneDrawnConnection.RECONNECTING]: "#c9a05a",
  [PaneDrawnConnection.CLOSED]: "#c26058",
};

const PAGE_CRUMB: Record<Page, string> = {
  [Surface.Records]: " › records",
  [Surface.Assay]: " › assays",
  [Surface.Studio]: " › studio",
};

type DriverFields = Pick<TopBarState, "showDriverChip" | "driverName" | "model" | "modelVersion">;
type RevealFields = Pick<TopBarState, "revealLabel" | "revealColor" | "revealBg">;

function driverFields(
  pane: AppPane,
  snapshot: PaneView | undefined,
  page: Page | null,
): DriverFields {
  const driver = paneDriverOf(pane, snapshot) || "";
  const label = driverLabel(driver, snapshot?.cliVersions ?? null, snapshot?.driverVersion ?? {});
  const version = label.slice(driver.toLowerCase().length).trim();
  return {
    showDriverChip: !page && !!driver,
    driverName: chipLabel(driver, label),
    model: driver || "—",
    modelVersion: /^auto\b/.test(version)
      ? `Auto — chosen by ${driver}, which does not report the model`
      : version || "default",
  };
}

function workspaceLabel(pane: AppPane, snapshot: PaneView | undefined): string {
  if (pane.unbound) return "⌥ —";
  if (pane.runRoot)
    return "⌥ " + (snapshot?.workspacePath || "—").replace(/^\/Users\/[^/]+/, "~");
  if (pane.shape === "worktree") return "⌥ substrate/" + (pane.name || "main");
  return "⌥ " + (pane.ws || "sandbox");
}

function revealFields(open: ViewState, page: Page | null): RevealFields {
  const isEditor = open.view === "editor";
  const isLit = (metaBase(open) || isEditor) && !page;
  return {
    revealLabel: isEditor ? "⌘⇧E pane" : metaBase(open) ? "panes" : "meta",
    revealColor: isLit ? "#212327" : PLAIN,
    revealBg: isLit ? "#82a5c8" : "#3d434c",
  };
}

export function topBarView(
  state: AppState,
  pane: AppPane,
  snapshot: PaneView | undefined,
): TopBarState {
  const page = pageOf(state.vs);
  const dot = snapshot ? DOT[snapshot.connection] : NO_CONNECTION;
  return {
    dotBg: dot,
    dot,
    crumb: paneTitle(state, pane) + (page ? PAGE_CRUMB[page] : ""),
    editing: pane.editing,
    nameVal: pane.nameVal,
    showChips: !page,
    ...driverFields(pane, snapshot, page),
    modelCardOpen: state.ddFor === pane.id,
    ...controlFields(snapshot),
    wsLabel: workspaceLabel(pane, snapshot),
    wsCardOpen: state.wsFor === pane.id,
    ...workspaceCard({
      unbound: pane.unbound,
      ws: pane.ws || "",
      shape: pane.shape || "",
      name: pane.name,
      workspacePath: snapshot?.workspacePath ?? null,
    }),
    escHint: page ? "esc — back" : "",
    recordsColor: page === Surface.Records ? LIT : PLAIN,
    studioColor: page === Surface.Studio ? LIT : PLAIN,
    ...revealFields(state.vs, page),
  };
}

function controlFields(
  snapshot: PaneView | undefined,
): Pick<TopBarState, "guidance" | "length" | "tone"> {
  return {
    guidance: snapshot?.bundleSlug || "auto",
    length: snapshot?.length || LENGTH_DEFAULT,
    tone: snapshot?.tone || TONE_DEFAULT,
  };
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the methods `topBarView` and `driverLabelOf`.
2. In `computeViews`, `this.topBarVals = this.topBarView(fp, fsnap);` becomes `this.topBarVals = topBarView(state, fp, fsnap);`.
3. Imports: delete `import { workspaceCard } from "../window/top_bar";`; take `chipLabel` and `driverLabel` out of the import of `"../window/run_initials/model_rows"`. After the import of `TopBarCards` add `import { topBarView } from "../window/top_bar_view";`.

Settings the move takes with it:

4. `.dependency-cruiser-known-violations.json`: add, last in the list:

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/top_bar_view.ts",
    "unresolvedTo": "../window/top_bar_view",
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

5. `scripts/baselines/entries/window-app.json`: the value of `"substrate-ui/web/app/App.tsx"` becomes the size `scripts/check_file_size.py` prints, about 1670.

### Content assertions

- `grep -q "export function topBarView" web/window/top_bar_view.ts`
- `sh -c '! grep -nE "driverLabelOf|private topBarView|chipLabel|workspaceCard" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/top_bar_view.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/top_bar_view.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/window/__tests__/top_bar.spec.ts web/window/run_initials/__tests__/model_rows.spec.ts`

## observation contract

At the close of the pass: the gates `one_top_bar`, `workspace_card`, `model_chip_indicator`, `driver_chip_on_resume` and `view_signals`.

## done criteria

`App` asks `topBarView` for the bar's fields and works out none itself.

## notes

`workspaceCard` answers `workspace`, `shape` and `branch`, the three fields the old text copied one by one. The old status dot compared the connection with strings (four findings of `no-unsafe-enum-comparison`); the table is keyed by the enum.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

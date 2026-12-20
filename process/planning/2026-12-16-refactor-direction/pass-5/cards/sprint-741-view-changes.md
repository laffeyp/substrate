# Sprint 741 — changes of the open view

```yaml
---
id: 741
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: what changes the open view, with the cause each change is recorded under, leaves `web/app/App.tsx` for the class `ViewChanges` in `web/window/view_changes.ts`. It holds the cause (`App.viewCause`), the toggles of meta, the editor and a page, and the writing of `VIEW_CHANGED`.

## prerequisites

- 740

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/app/App.tsx`, as card 740 leaves it
- `web/window/open_view.ts`, `web/window/app_state.ts`, `web/window/pane_registry.ts`
- `web/editor/editor_layout.ts`, `toggleMetaPane`

## signal contract

### Emits

none new — behavior-preserving. `VIEW_CHANGED` and `EDITOR_KEY_REFUSED` are written at the same moments with the same payloads.

### Consumes

- the files above

### Invariants

- A change's cause is set before the state changes, is written at most once, and is forgotten after each commit.

## artifact contract

### Files created

`web/window/view_changes.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// What changes the window's open view, and the cause each change is recorded under. A change names
// its cause first; after the commit App asks for it to be written, and it is forgotten.

import { toggleMetaPane } from "../editor/editor_layout";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import { EditorKeyRefusedReason, Signal, ViewChangedCause } from "../vocabulary/signals.gen";
import { paneOf, showsPicker, snapshotOf, type AppHost, type AppState } from "./app_state";
import {
  closePage,
  metaBase,
  show,
  Surface,
  toggleEditor,
  toggleMeta,
  togglePage,
  type Base,
  type Page,
} from "./open_view";
import { paneRegistry } from "./pane_registry";

export class ViewChanges {
  private readonly host: AppHost;
  private cause: ViewChangedCause | null = null;

  constructor(host: AppHost) {
    this.host = host;
  }

  causedBy(cause: ViewChangedCause): void {
    this.cause = cause;
  }

  show(base: Base, cause: ViewChangedCause): void {
    this.cause = cause;
    this.host.setState({ vs: show(base) });
  }

  toggleMeta(cause: ViewChangedCause): void {
    const { state } = this.host;
    if (state.vs.view === "editor") {
      toggleMetaPane(state.focused);
      return;
    }
    if (!metaBase(state.vs) && showsPicker(state, state.focused)) return;
    this.switchMeta(cause);
  }

  toggleMetaFromTopBar(): void {
    const { state } = this.host;
    if (state.vs.view === "editor") {
      this.show("panes", ViewChangedCause.BUTTON);
      return;
    }
    if (!metaBase(state.vs) && paneOf(state, state.focused)?.unbound) return;
    this.switchMeta(ViewChangedCause.BUTTON);
  }

  toggleEditor(cause: ViewChangedCause, key: string): void {
    const { state } = this.host;
    if (state.vs.view !== "editor" && !snapshotOf(state, state.focused)?.sessionId) {
      emitSignal(
        Signal.EDITOR_KEY_REFUSED,
        { key, reason: EditorKeyRefusedReason.NO_SESSION },
        { pane_id: state.focused },
      );
      return;
    }
    this.cause = cause;
    this.host.setState((current) => ({ vs: toggleEditor(current.vs) }));
  }

  togglePage(page: Page, cause: ViewChangedCause): void {
    this.cause = cause;
    this.host.setState((current) => ({ vs: togglePage(current.vs, page) }));
    if (page !== Surface.Records) return;
    const registry = paneRegistry();
    registry?.loadLiveSessions().catch(() => undefined);
    registry?.loadRecentWorkspaces().catch(() => undefined);
  }

  closePage(cause: ViewChangedCause): void {
    this.cause = cause;
    this.host.setState((current) => ({ vs: closePage(current.vs) }));
  }

  noteChange(before: AppState, now: AppState): void {
    const cause = this.cause;
    this.cause = null;
    if (!cause || before.vs.view === now.vs.view) return;
    emitSignal(Signal.VIEW_CHANGED, { from: before.vs.view, to: now.vs.view, cause });
  }

  private switchMeta(cause: ViewChangedCause): void {
    this.cause = cause;
    this.host.setState((current) => ({ vs: toggleMeta(current.vs) }));
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the field `private viewCause: ViewChangedCause | null = null;`. After the field `private lastAppInputs: AppInputs | null = null;` add `private readonly viewChanges = new ViewChanges(this);`.
2. Delete the methods `toggleEditor`, `toggleMeta` and `toggleSurface`.
3. Replace:

| Where | Old text | New text |
| --- | --- | --- |
| `split` | `this.viewCause = ViewChangedCause.SPLIT;` | `this.viewChanges.causedBy(ViewChangedCause.SPLIT);` |
| `componentDidMount`, the language case | `this.viewCause = ViewChangedCause.LANGUAGE;` | `this.viewChanges.causedBy(ViewChangedCause.LANGUAGE);` |
| `componentDidMount`, `setOpenSession` | `this.viewCause = ViewChangedCause.RECORDS_OPEN;` | `this.viewChanges.causedBy(ViewChangedCause.RECORDS_OPEN);` |
| `onCommand`, `onKey` | `this.toggleMeta(` | `this.viewChanges.toggleMeta(` |
| `onCommand`, `onKey`, `computeViews` | `this.toggleSurface(` | `this.viewChanges.togglePage(` |
| `onCommand`, `onKey` | `this.toggleEditor(` | `this.viewChanges.toggleEditor(` |
| `onCommand`, `leave-editor` | `this.viewCause = ViewChangedCause.KEY;` and the next line `this.setState({ vs: show("panes") });` | `this.viewChanges.show("panes", ViewChangedCause.KEY);` |
| `onKey`, `close-surface` | `this.viewCause = ViewChangedCause.CLOSE;` and the next line `this.setState((st) => ({ vs: closePage(st.vs) }));` | `this.viewChanges.closePage(ViewChangedCause.CLOSE);` |
| `didUpdate`, the design tool's `view` | `this.viewCause = ViewChangedCause.TWEAK;` and the next line `this.setState({ vs: show(pv === "revealed" ? "meta" : "panes") });` | `this.viewChanges.show(pv === "revealed" ? "meta" : "panes", ViewChangedCause.TWEAK);` |
| `noteEditor` | `this.viewCause = ViewChangedCause.CLOSE;` and the next line `this.setState({ vs: show("panes") });` | `this.viewChanges.show("panes", ViewChangedCause.CLOSE);` |

4. In `didUpdate` the lines

```tsx
    if (prevState.vs.view !== this.state.vs.view && this.viewCause)
      emitSignal(Signal.VIEW_CHANGED, {
        from: prevState.vs.view,
        to: this.state.vs.view,
        cause: this.viewCause,
      });
    this.viewCause = null;
```

become `    this.viewChanges.noteChange(prevState, this.state);`.

5. In `computeViews` the whole member `toggleReveal: () => { ... },` becomes `toggleReveal: () => this.viewChanges.toggleMetaFromTopBar(),`.
6. Imports: delete `toggleEditor`, `toggleMeta`, `togglePage` and `type Page` from the import of `"../window/open_view"`, and `toggleMetaPane` from the import of `"../editor/editor_layout"`. After the import from `"../window/pane_registry"` add `import { ViewChanges } from "../window/view_changes";`.

Settings the move takes with it:

7. `.dependency-cruiser-known-violations.json`: add, last in the list:

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/view_changes.ts",
    "unresolvedTo": "../window/view_changes",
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

8. `scripts/baselines/entries/window-app.json`: if `scripts/check_file_size.py` says the value of `"substrate-ui/web/app/App.tsx"` is too high, it becomes the size it prints, about 2030.

### Content assertions

- `grep -q "export class ViewChanges" web/window/view_changes.ts`
- `sh -c '! grep -nE "viewCause|toggleSurface|Signal.VIEW_CHANGED" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/view_changes.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/view_changes.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent signals`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/window/__tests__/open_view.spec.ts`

## observation contract

At the close of the pass: the gates `view_signals`, `split_returns_to_panes`, `editor_view`, `editor_meta_pane`, `escape_order`, `one_top_bar` and `records_keys`.

## done criteria

Every change of the open view that `App` makes goes through `ViewChanges`, but for the three that change other fields in the same step: a split, a language reveal and the opening of a session from the records page. Those name their cause with `causedBy`.

## notes

The top bar's button and the key refuse the meta view by different questions today: the button asks only whether the pane is unbound, the key also whether it has a session. Both questions are kept, in `toggleMetaFromTopBar` and `toggleMeta`.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

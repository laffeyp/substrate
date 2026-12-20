# Sprint 757 — the controllers' snapshots, taken into the window's state

```yaml
---
id: 757
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: `applyShell`, the closure of `App.componentDidMount` that takes the last snapshot of each pane's controller into the state, leaves `web/app/App.tsx` for the class `PaneSnapshots` in `web/window/pane_snapshots.ts`, with the three fields it alone uses (`lastAppInputs`, `langTicks`, `urlSessions`).

## prerequisites

- 756

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/App.tsx`, as card 756 leaves it
- `web/app/derive/app_inputs.ts`, `web/app/state/shell.ts`
- `web/views/meta_state.ts`, `web/window/view_changes.ts`, `web/window/app_state.ts`

## signal contract

### Emits

none new — behavior-preserving. `/language` still changes the lens and selects the last shift's seq before the view changes.

### Consumes

- the files above

### Invariants

- A snapshot that changes nothing the window draws changes no state.
- The address names the focused pane's session, and is rewritten only when that changes.

## artifact contract

### Files created

`web/window/pane_snapshots.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// Takes the snapshots the boot script mirrors (web/app/state/shell.ts) into the window's state,
// when something the window draws has changed. For the focused pane it also opens the language lens
// when /language asks for it, and keeps the session's id in the window's address.

import { appInputs, sameAppInputs, type AppInputs } from "../app/derive/app_inputs";
import { shell } from "../app/state/shell";
import type { PaneView } from "../controller";
import { GraphMode, selectSeq, setMode } from "../views/meta_state";
import { SeqSelectedHow, ViewChangedCause } from "../vocabulary/signals.gen";
import type { AppHost } from "./app_state";
import { show } from "./open_view";
import type { ViewChanges } from "./view_changes";

function openLanguageLens(paneId: number, snapshot: PaneView): void {
  setMode(GraphMode.Language, paneId, snapshot.sessionId);
  const last = snapshot.language?.shifts.at(-1);
  if (last) selectSeq(last.source_seq, paneId, SeqSelectedHow.LANGUAGE_OPEN);
}

function nameSessionInAddress(sessionId: string | null): void {
  const address = new URL(window.location.href);
  if (sessionId) address.searchParams.set("session", sessionId);
  else address.searchParams.delete("session");
  window.history.replaceState({}, "", address.toString());
}

export class PaneSnapshots {
  private readonly host: AppHost;
  private readonly viewChanges: ViewChanges;
  private lastInputs: AppInputs | null = null;
  private readonly languageTicks = new Map<number, number>();
  private readonly addressed = new Map<number, string | null>();

  constructor(host: AppHost, viewChanges: ViewChanges) {
    this.host = host;
    this.viewChanges = viewChanges;
  }

  apply(): void {
    const { snapshots, changedPane } = shell.getSnapshot();
    if (changedPane === null) return;
    const { focused, panes } = this.host.state;
    const inputs = appInputs(snapshots, focused, panes);
    if (this.lastInputs && sameAppInputs(this.lastInputs, inputs)) return;
    this.lastInputs = inputs;
    const snapshot = snapshots[changedPane];
    const isFocused = changedPane === focused;
    const asksLanguage = this.takeLanguageTick(changedPane, snapshot) && isFocused;
    const controllerSnapshots = { ...snapshots };
    if (asksLanguage) {
      openLanguageLens(changedPane, snapshot);
      this.viewChanges.causedBy(ViewChangedCause.LANGUAGE);
      this.host.setState({ controllerSnapshots, vs: show("meta") });
    } else this.host.setState({ controllerSnapshots });
    if (isFocused) this.address(changedPane, snapshot.sessionId);
  }

  private takeLanguageTick(paneId: number, snapshot: PaneView): boolean {
    const tick = snapshot.languageOpenTick ?? 0;
    const isNew = tick > (this.languageTicks.get(paneId) ?? 0);
    this.languageTicks.set(paneId, tick);
    return isNew;
  }

  private address(paneId: number, sessionId: string | null): void {
    if (sessionId === (this.addressed.get(paneId) ?? null)) return;
    this.addressed.set(paneId, sessionId);
    nameSessionInAddress(sessionId);
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the fields `langTicks`, `urlSessions` and `lastAppInputs`. After the field `paneGrid` add `private readonly paneSnapshots = new PaneSnapshots(this, this.viewChanges);`.
2. In `componentDidMount` delete the constant `applyShell`, whole. The lines

```tsx
    this.offs.push(shell.subscribe(applyShell));
    applyShell();
```

become

```tsx
    this.offs.push(shell.subscribe(() => this.paneSnapshots.apply()));
    this.paneSnapshots.apply();
```

3. Imports: delete the import from `"./derive/app_inputs"`, whole, and take `show` out of the import of `"../window/open_view"`. Before the import of `TopBarCards` add `import { PaneSnapshots } from "../window/pane_snapshots";`.

Settings the move takes with it:

4. `.dependency-cruiser-known-violations.json`: add, last in the list:

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/pane_snapshots.ts",
    "unresolvedTo": "../window/pane_snapshots",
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

5. `scripts/baselines/entries/window-app.json`: if `scripts/check_file_size.py` says the value of `"substrate-ui/web/app/App.tsx"` is too high, it becomes the size it prints, about 625.

### Content assertions

- `grep -q "export class PaneSnapshots" web/window/pane_snapshots.ts`
- `sh -c '! grep -nE "applyShell|appInputs|langTicks|urlSessions|replaceState" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/pane_snapshots.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/pane_snapshots.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/app/__tests__/app_inputs.spec.ts`

## observation contract

At the close of the pass: the gates `language_lens_turns`, `language_lens_views`, `view_signals`, `lens_signals`, `attach_existing`, `resume_ended_session` and `drawing_thread_free`.

## done criteria

`App` subscribes `PaneSnapshots` to the shell store and holds nothing of what it remembers.

## notes

The pane's tick was set between the lens's opening and the change of state; it is now set just before the lens opens. Nothing between the two reads it: `setMode` and `selectSeq` write the meta store, whose listener in `App` sets `metaSplit`.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

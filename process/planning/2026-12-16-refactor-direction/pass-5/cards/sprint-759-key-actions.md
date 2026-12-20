# Sprint 759 — the window's keys, carried out

```yaml
---
id: 759
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: `App.onKey`, 190 lines that gather where the focus is, ask `windowKey` which action a key takes, record it as `KEY_ROUTED` and carry it out, leaves `web/app/App.tsx` for the class `KeyActions` in `web/window/key_actions.ts`, with one table entry for each kind of action (rule 13, Strategy). `web/window/window_keys.ts` still decides which action a key takes.

## prerequisites

- 758

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/App.tsx`, as card 758 leaves it
- `web/window/window_keys.ts`
- `web/window/view_changes.ts`, `top_bar_cards.ts`, `pane_grid.ts`, `run_initials/pane_picker.ts`, `app_state.ts`
- `web/views/language_keys.ts`, `web/views/language_view.ts`, `web/app/state/stream.ts`

## signal contract

### Emits

none new — behavior-preserving. `KEY_ROUTED` is written before its action runs, for the same keys, with the same name, action and target.

### Consumes

- the files above

### Invariants

- Each kind of `KeyAction` has an entry; the compiler fails if one is missing.
- Nine kinds see to the event's default themselves, as they do today; every other kind prevents it before it runs.

## artifact contract

### Files created

`web/window/key_actions.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// Carries out the window's keys. It gathers where the focus is and what is open, asks windowKey
// (web/window/window_keys.ts) which action the key takes, records the key, and runs the action.

import { stream } from "../app/state/stream";
import { toggleToolOutputMode } from "../display_settings/tool_output_mode";
import { foldColumn } from "../editor/editor_layout";
import { editorFor } from "../editor/editor_pane_state";
import { openQuick } from "../editor/QuickOpen";
import { addSelection } from "../editor/selection_chip";
import { splitGroup } from "../editor/tabs";
import { openSearch } from "../editor/WorkspaceSearch";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import { closeMenu, menuKey, menuOpen } from "../surface/context_menu";
import { closeFind, find, toggleFind } from "../surface/find";
import {
  setRevealRate,
  setRevealRateThinking,
  settings,
  toggleThinkingOpen,
} from "../surface/viewer_settings";
import { languageKey, selectedTurn } from "../views/language_keys";
import { buildLanguageLayout, type LanguageLayout } from "../views/language_view";
import { language, setLanguageLane } from "../views/language_view_state";
import { GraphMode, meta, selectSeq, setMode } from "../views/meta_state";
import { jumpToLive, pauseReveal } from "../views/transcript/text_reveal";
import {
  ContextMenuClosedOutcome,
  DialogClosedOutcome,
  EditorColumnFoldedCause,
  EditorGroupOpenedHow,
  KeyRoutedTarget,
  PaneDrawnConnection,
  SeqSelectedHow,
  Signal,
  ToolOutputModeSetCause,
  TopBarCardSetCause,
  ViewChangedCause,
} from "../vocabulary/signals.gen";
import { showsPicker, snapshotOf, type AppHost, type AppState } from "./app_state";
import { closeDialog, dialogOpen, openSettings } from "./dialog_state";
import { metaBase, pageOf, Surface } from "./open_view";
import { recordsKey } from "./pages/records_page";
import type { PaneGrid } from "./pane_grid";
import { controllerOf } from "./pane_registry";
import type { PanePicker } from "./run_initials/pane_picker";
import type { TopBarCards } from "./top_bar_cards";
import type { ViewChanges } from "./view_changes";
import { ARROWS, windowKey, type KeyAction, type KeyContext } from "./window_keys";

export interface KeyParts {
  viewChanges: ViewChanges;
  topBarCards: TopBarCards;
  paneGrid: PaneGrid;
  panePicker: PanePicker;
}

interface Press {
  event: KeyboardEvent;
  name: string;
  lens: LanguageLayout | null;
}

type ActionKind = KeyAction["kind"];
type ActionOf<Kind extends ActionKind> = Extract<KeyAction, { kind: Kind }>;
type ActionRuns = { [Kind in ActionKind]: (action: ActionOf<Kind>, press: Press) => void };
type EditorFocus = Pick<
  KeyContext,
  "editor" | "vimCode" | "editorTerminal" | "editorTree" | "editorCode"
>;

const MODIFIER_KEYS = ["Meta", "Control", "Alt", "Shift"];
const REVEAL_RATE_STEP = 10;

const SEES_TO_DEFAULT: ReadonlySet<ActionKind> = new Set<ActionKind>([
  "records",
  "picker",
  "language",
  "menu",
  "close-menu",
  "close-find",
  "close-dialog",
  "close-cards",
  "close-surface",
]);

const KEY_TARGET: Partial<Record<ActionKind, KeyRoutedTarget>> = {
  records: KeyRoutedTarget.RECORDS,
  picker: KeyRoutedTarget.PICKER,
  language: KeyRoutedTarget.LANGUAGE,
  "fold-editor": KeyRoutedTarget.EDITOR,
  "editor-split": KeyRoutedTarget.EDITOR,
  "editor-find": KeyRoutedTarget.EDITOR,
  "editor-search": KeyRoutedTarget.EDITOR,
  "tree-find": KeyRoutedTarget.EDITOR,
  "quick-open": KeyRoutedTarget.EDITOR,
  "add-selection": KeyRoutedTarget.EDITOR,
};

const isBox = (target: EventTarget | null): boolean =>
  target instanceof HTMLElement &&
  (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable);

const isCode = (target: EventTarget | null): boolean =>
  target instanceof HTMLElement && target.hasAttribute("data-editor-code");

const isInside = (target: EventTarget | null, selector: string): boolean =>
  target instanceof HTMLElement && !!target.closest(selector);

const hasCaretOnly = (target: EventTarget | null): boolean =>
  (target instanceof HTMLInputElement || target instanceof HTMLTextAreaElement) &&
  target.selectionStart === target.selectionEnd;

function keyName(event: KeyboardEvent): string {
  const isLetter = event.altKey && /^Key[A-Z]$/.test(event.code);
  return [
    event.metaKey && "Meta",
    event.ctrlKey && "Control",
    event.altKey && "Alt",
    event.shiftKey && "Shift",
    isLetter ? event.code.slice(3) : event.key,
  ]
    .filter(Boolean)
    .join("+");
}

function isRecorded(event: KeyboardEvent, action: KeyAction | null): boolean {
  if (ARROWS.includes(event.key) || event.key === "Escape") return true;
  if (action?.kind === "add-selection") return true;
  return (event.metaKey || event.ctrlKey) && !MODIFIER_KEYS.includes(event.key);
}

function targetOf(event: KeyboardEvent, action: KeyAction | null): KeyRoutedTarget {
  if (action) return KEY_TARGET[action.kind] ?? KeyRoutedTarget.WINDOW;
  if (isCode(event.target)) return KeyRoutedTarget.EDITOR;
  return isBox(event.target) ? KeyRoutedTarget.BOX : KeyRoutedTarget.NONE;
}

function editorFocus(isEditor: boolean): EditorFocus {
  const focused = document.activeElement;
  const isInCode = isEditor && isCode(focused);
  return {
    editor: isEditor,
    vimCode: isInCode && settings.getSnapshot().binding === "vim",
    editorTerminal:
      isEditor && isInside(focused, '[data-editor-area="bottom"], [data-editor-sill]'),
    editorTree: isEditor && isInside(focused, "[data-editor-tree]"),
    editorCode: isInCode,
  };
}

function isRunning(state: AppState): boolean {
  const snapshot = snapshotOf(state, state.focused);
  return (
    !!snapshot?.sessionId &&
    snapshot.connection === PaneDrawnConnection.CONNECTED &&
    !snapshot.parkReason &&
    !snapshot.endedReason
  );
}

function languageLens(state: AppState): LanguageLayout | null {
  const shown = meta.getSnapshot();
  if (!metaBase(state.vs) || shown.mode !== GraphMode.Language || pageOf(state.vs)) return null;
  const chosen = language.getSnapshot();
  const record = stream.getSnapshot();
  return buildLanguageLayout(record.language, {
    stream: chosen.stream,
    selTurn: selectedTurn(record.envelopes, shown.sel),
    lane: chosen.lane,
    view: chosen.view,
  });
}

function unfold(paneId: number, column: "left" | "right"): void {
  if (editorFor(paneId).getSnapshot().folded[column])
    foldColumn(column, false, EditorColumnFoldedCause.KEY, paneId);
}

function openEditorFind(paneId: number, field: "query" | "replace"): void {
  unfold(paneId, "right");
  const editor = editorFor(paneId);
  editor.set({ findFocus: editor.getSnapshot().findFocus + 1 });
  requestAnimationFrame(() => {
    const box = document.querySelector<HTMLInputElement>(`[data-find-input="${field}"]`);
    box?.focus();
    box?.select();
  });
}

function openTreeFind(paneId: number): void {
  unfold(paneId, "left");
  const editor = editorFor(paneId);
  editor.set({ leftTab: "files", treeFindFocus: editor.getSnapshot().treeFindFocus + 1 });
}

function changeRevealRate({ dir, channel }: ActionOf<"reveal-rate">): void {
  const { revealRate, revealRateThinking } = settings.getSnapshot();
  const change = dir === "up" ? REVEAL_RATE_STEP : -REVEAL_RATE_STEP;
  if (channel === "thinking") setRevealRateThinking(revealRateThinking + change);
  else setRevealRate(revealRate + change);
}

export class KeyActions {
  private readonly host: AppHost;
  private readonly parts: KeyParts;
  private readonly runs: ActionRuns = {
    records: (_, { event }) => void recordsKey(event),
    picker: (_, { event }) => this.pressPicker(event),
    language: (_, press) => this.pressLanguage(press),
    menu: (_, { event }) => {
      event.preventDefault();
      menuKey(event.key);
    },
    "close-menu": (_, { event }) => {
      event.preventDefault();
      closeMenu(ContextMenuClosedOutcome.ESCAPE);
    },
    "close-find": () => closeFind(),
    "close-dialog": () => closeDialog(DialogClosedOutcome.ESCAPE),
    "close-cards": () => this.parts.topBarCards.close(TopBarCardSetCause.ESCAPE),
    "close-surface": () => this.parts.viewChanges.closePage(ViewChangedCause.CLOSE),
    "toggle-meta": () => this.parts.viewChanges.toggleMeta(ViewChangedCause.KEY),
    "toggle-editor": (_, { name }) =>
      this.parts.viewChanges.toggleEditor(ViewChangedCause.KEY, name),
    "toggle-assays": () => this.parts.viewChanges.togglePage(Surface.Assay, ViewChangedCause.KEY),
    "toggle-tools": () => void toggleToolOutputMode(ToolOutputModeSetCause.KEY),
    "toggle-thinking": () => toggleThinkingOpen(),
    "toggle-find": () => toggleFind(),
    settings: () => openSettings(),
    split: ({ dir }) => this.parts.paneGrid.split(dir),
    "editor-split": ({ dir }, { name }) =>
      splitGroup(this.focused(), dir, EditorGroupOpenedHow.KEY, name),
    "fold-editor": ({ column }) => {
      const { folded } = editorFor(this.focused()).getSnapshot();
      foldColumn(column, !folded[column], EditorColumnFoldedCause.KEY, this.focused());
    },
    "editor-find": ({ field }) => openEditorFind(this.focused(), field),
    "editor-search": () => openSearch(this.focused()),
    "tree-find": () => openTreeFind(this.focused()),
    "quick-open": () => openQuick(),
    "add-selection": () => addSelection(this.focused()),
    "reveal-rate": (action) => changeRevealRate(action),
    "reveal-flow": ({ op }) => {
      if (op === "hold") pauseReveal(String(this.focused()));
      else jumpToLive(String(this.focused()));
    },
    interrupt: ({ tier }) => {
      controllerOf(this.focused())
        ?.input.interruptTurn(tier)
        .catch(() => undefined);
    },
  };

  constructor(host: AppHost, parts: KeyParts) {
    this.host = host;
    this.parts = parts;
  }

  press(event: KeyboardEvent): void {
    const lens = languageLens(this.host.state);
    const action = windowKey(event, this.context(event, lens));
    const name = keyName(event);
    if (isRecorded(event, action))
      emitSignal(Signal.KEY_ROUTED, {
        key: name,
        action: action ? action.kind : "none",
        target: targetOf(event, action),
      });
    if (!action) return;
    if (!SEES_TO_DEFAULT.has(action.kind)) event.preventDefault();
    const run = this.runs[action.kind] as (action: KeyAction, press: Press) => void;
    run(action, { event, name, lens });
  }

  private focused(): number {
    return this.host.state.focused;
  }

  private context(event: KeyboardEvent, lens: LanguageLayout | null): KeyContext {
    const { state } = this.host;
    const focused = document.activeElement;
    return {
      typing: isBox(focused),
      targetTyping: isBox(event.target),
      caretOnly: hasCaretOnly(focused),
      surface: pageOf(state.vs),
      revealed: metaBase(state.vs),
      ...editorFocus(state.vs.view === "editor"),
      pickerFocused: showsPicker(state, state.focused),
      languageTurns: !!lens?.turns.length,
      findOpen: find.getSnapshot().open,
      dialogOpen: dialogOpen(),
      cardOpen: this.parts.topBarCards.isOpen(),
      running: isRunning(state),
      menuOpen: menuOpen(),
    };
  }

  private pressPicker(event: KeyboardEvent): void {
    const paneId = this.focused();
    document.querySelector<HTMLElement>(`[data-ws-input="${paneId}"]`)?.focus();
    this.parts.panePicker.press(paneId, event);
  }

  private pressLanguage({ event, lens }: Press): void {
    if (!lens) return;
    const paneId = this.focused();
    const step = languageKey(
      lens.turns,
      lens.lanes.length,
      meta.getSnapshot().sel,
      language.getSnapshot().lane,
      event.key,
    );
    if (!step) return;
    event.preventDefault();
    if ("sel" in step) selectSeq(step.sel, paneId, SeqSelectedHow.LANGUAGE_KEY);
    else if ("lane" in step) setLanguageLane(step.lane, paneId);
    else
      setMode(
        GraphMode.Stream,
        paneId,
        snapshotOf(this.host.state, paneId)?.sessionId ?? null,
      );
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the method `onKey` and the constants `MODIFIER_KEYS`, `KEY_TARGET` and `REVEAL_RATE_STEP`. After the field `commands` add

```tsx
  private readonly keyActions = new KeyActions(this, {
    viewChanges: this.viewChanges,
    topBarCards: this.topBarCards,
    paneGrid: this.paneGrid,
    panePicker: this.panePicker,
  });
```

2. In `componentDidMount`, `this.listen(window, "keydown", ((e: KeyboardEvent) => this.onKey(e)) as EventListener);` becomes `this.listen(window, "keydown", ((ev: KeyboardEvent) => this.keyActions.press(ev)) as EventListener);`.
3. Imports: delete, whole, the imports from `"../display_settings/tool_output_mode"`, `"../views/language_view"`, `"../views/transcript/text_reveal"`, `"../views/language_view_state"`, `"../views/language_keys"`, `"../window/window_keys"`, `"../editor/editor_layout"`, `"../editor/WorkspaceSearch"`, `"../editor/QuickOpen"`, `"../editor/selection_chip"`, `"../editor/tabs"` and `"../surface/context_menu"`. The others become:

| Module | What stays |
| --- | --- |
| `"../surface/viewer_settings"` | `fontSize`, `loadSettings`, `settings` |
| `"../window/dialog_state"` | `openEndSession` |
| `"../editor/editor_pane_state"` | `editor as editorStore` |
| `"../surface/find"` | `find`, `findQuery` |
| `"../window/pages/records_page"` | `setOpenSession` |
| `"../views/meta_state"` | `meta` |
| `"../window/open_view"` | `closePage`, `editorBase`, `metaBase`, `pageOf`, `START` |
| `"../window/pane_registry"` | `paneRegistry` |
| `"../window/app_state"` | all but `showsPicker` |
| `"../vocabulary/signals.gen"` | `PaneBoundHow`, `ViewChangedCause` |

   The import of `emit` from `"../instrumentation/signal_emitter"` is deleted. Before the import of `PaneGrid` add `import { KeyActions } from "../window/key_actions";`.

Settings the move takes with it:

4. `.dependency-cruiser-known-violations.json`: in the object whose `"to"` is `web/window/window_keys.ts`, `"to"` becomes `"web/window/key_actions.ts"` and `"unresolvedTo"` becomes `"../window/key_actions"`.
5. `scripts/baselines/entries/window-app.json`: the value of `"substrate-ui/web/app/App.tsx"` becomes `null`.

### Content assertions

- `grep -q "export class KeyActions" web/window/key_actions.ts`
- `sh -c '! grep -nE "onKey|windowKey|emitSignal|KEY_TARGET" web/app/App.tsx'`
- `sh -c 'test $(wc -l < web/app/App.tsx) -lt 500'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/key_actions.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/key_actions.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent signals`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/window/__tests__/window_keys.spec.ts`

## observation contract

At the close of the pass: the gates `key_signals`, `escape_order`, `copy_key`, `reveal_keys`, `records_keys`, `language_lens_turns`, `editor_keys`, `editor_find`, `editor_tree_find`, `editor_folds`, `editor_groups`, `editor_quick_open`, `editor_search`, `editor_context_menu_escape`, `editor_escape_interrupt` and `editor_selection_chips`.

## done criteria

`App` hands each key to `KeyActions`, `App.tsx` is under 500 lines, and no function of `key_actions.ts` passes the complexity limit of 10 that `onKey` broke at 85.

## notes

`KEY_TARGET` named `window` for three kinds; `targetOf` gives `window` to every kind it does not name, so the three lines are left out. The lens and the stream's envelopes are read from the store `stream`, which `App` fills after every commit with the same object `onKey` read.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

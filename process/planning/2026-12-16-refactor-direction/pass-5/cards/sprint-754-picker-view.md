# Sprint 754 — what the picker shows

```yaml
---
id: 754
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Function: `App.pickerView`, which works out the fields that `RunInitialsForm` draws for an unbound pane, leaves `web/app/App.tsx` for `web/window/run_initials/picker_view.ts`, with one function for the model column, one for the control lines and one for the layout at the pane's width.

## prerequisites

- 753

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/app/App.tsx`, as card 753 leaves it
- `web/app/state/picker.ts`, `web/window/RunInitialsForm.tsx`
- `web/window/run_initials/control_lines.ts`, `picker_actions.ts`, `model_column.ts`, `workspace_column.ts`, `picker_keys.ts`, `workspace_rows.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- Each field of `PickerView` answers what it answers today for every pane and width.

## artifact contract

### Files created

`web/window/run_initials/picker_view.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// What a pane's picker shows: the workspace column, the model column, the GUIDANCE, LENGTH and TONE
// lines, and the hint in the path box. A column or line is lit while it is the one the keys work,
// and grey until the one before it is done. In a narrow pane the columns stand one over the other.

import type { ChoiceRowView, ModelRowView, PickerView } from "../../app/state/picker";
import { PaneDrawnPickerLine, PickerFolderDisarmedCause } from "../../vocabulary/signals.gen";
import type { AppPane } from "../app_state";
import {
  GUIDANCE_OPTIONS,
  LENGTH_DEFAULT_AT,
  LENGTH_OPTIONS,
  TONE_DEFAULT_AT,
  TONE_OPTIONS,
  type ChoiceOption,
  type ValueOption,
} from "./control_lines";
import { litModelRow, type ModelColumnRow } from "./model_column";
import type { PickerActions } from "./picker_actions";
import type { PickerKey } from "./picker_keys";
import type { WorkspaceColumnRow } from "./workspace_column";
import { within } from "./workspace_rows";

type LineView = PickerView["lines"][number];
type LayoutFields = Pick<
  PickerView,
  | "pickerDir"
  | "modelBorderL"
  | "modelBorderT"
  | "modelInnerPos"
  | "modelScrollBottom"
  | "modelMaxH"
  | "guidancePos"
>;

export interface PickerParts {
  workspaceRows: WorkspaceColumnRow[];
  modelRows: ModelColumnRow[];
  paneWidth: number;
  actions: PickerActions;
  onKey: (event: PickerKey) => void;
}

interface ValueLine {
  key: PaneDrawnPickerLine.LENGTH | PaneDrawnPickerLine.TONE;
  head: string;
  bottom: string;
  options: ValueOption[];
  at: number;
  chosen: string | undefined;
  pick: (option: ValueOption) => void;
}

const NARROW = 480;
const LIT = "#e2e5e9";
const LIVE = "#b9bec5";
const HEAD = "#62676f";
const GREY = "#4a4e55";
const LIT_ROW = "#2e3138";
const EDGE = "1px solid rgba(255,255,255,.08)";

const HINT: Record<PaneDrawnPickerLine, string> = {
  [PaneDrawnPickerLine.WS]: "↑↓ moves · ⇧↵ opens · ↵ picks the folder",
  [PaneDrawnPickerLine.MODEL]: "↑↓ moves · ⇧↵ opens · ↵ picks the model · esc back",
  [PaneDrawnPickerLine.GUIDANCE]: "← → moves · ↵ picks the guidance · esc back to models",
  [PaneDrawnPickerLine.LENGTH]: "← → moves · ↵ picks the length · esc back to guidance",
  [PaneDrawnPickerLine.TONE]:
    "← → moves · ↵ picks the tone and starts · esc back to length",
};

const isOpen = (pane: AppPane, line: PaneDrawnPickerLine): boolean =>
  !!pane.armed && pane.pickerHalf === line;

function layoutFields(isNarrow: boolean): LayoutFields {
  if (isNarrow)
    return {
      pickerDir: "column",
      modelBorderL: "none",
      modelBorderT: EDGE,
      modelInnerPos: "static",
      modelScrollBottom: "auto",
      modelMaxH: "140px",
      guidancePos: "static",
    };
  return {
    pickerDir: "row",
    modelBorderL: EDGE,
    modelBorderT: "none",
    modelInnerPos: "absolute",
    modelScrollBottom: "93px",
    modelMaxH: "none",
    guidancePos: "absolute",
  };
}

function greyModelRow(row: ModelColumnRow): ModelRowView {
  return {
    ...row,
    color: GREY,
    bg: "transparent",
    cursor: "default",
    pick: () => undefined,
    toggleExpand: () => undefined,
    liveRow: false,
    greyRow: true,
    lit: "0",
  };
}

function modelRowViews(pane: AppPane, rows: ModelColumnRow[]): ModelRowView[] {
  if (!pane.armed) return rows.map(greyModelRow);
  const litAt = isOpen(pane, PaneDrawnPickerLine.MODEL) ? litModelRow(pane, rows) : -1;
  return rows.map((row, at) =>
    at === litAt ? { ...row, color: LIT, bg: LIT_ROW, lit: "1" } : row,
  );
}

function choiceRow(
  option: ChoiceOption,
  look: { isLive: boolean; isLit: boolean; isPicked: boolean },
  pick: () => void,
): ChoiceRowView {
  return {
    label: option.label,
    meta: option.meta,
    lit: look.isLit ? "1" : "0",
    live: look.isLive,
    grey: !look.isLive,
    color: look.isLit || look.isPicked ? LIT : LIVE,
    greyColor: look.isPicked ? LIT : GREY,
    bg: look.isLit ? LIT_ROW : "transparent",
    pick,
  };
}

function guidanceLine(pane: AppPane, isNarrow: boolean, actions: PickerActions): LineView {
  const isLive = isOpen(pane, PaneDrawnPickerLine.GUIDANCE);
  const isDone = isOpen(pane, PaneDrawnPickerLine.LENGTH) || isOpen(pane, PaneDrawnPickerLine.TONE);
  const at = pane.guidanceSel ?? 0;
  const liveNote = GUIDANCE_OPTIONS[within(at, GUIDANCE_OPTIONS.length)].meta;
  return {
    key: PaneDrawnPickerLine.GUIDANCE,
    head: "GUIDANCE",
    bottom: isNarrow ? "0" : "62px",
    headColor: isLive ? HEAD : GREY,
    rows: GUIDANCE_OPTIONS.map((option, index) =>
      choiceRow(
        option,
        {
          isLive,
          isLit: isLive && index === at,
          isPicked: isDone && (pane.guidance ?? null) === option.level,
        },
        () => actions.pickGuidance(pane.id, option),
      ),
    ),
    noteClass: isLive ? "" : "tx-hint",
    noteColor: isLive ? HEAD : "var(--tx-hint)",
    note: isLive ? liveNote : isDone ? "" : "pick a model first",
  };
}

function valueLine(pane: AppPane, line: ValueLine): LineView {
  const isLive = isOpen(pane, line.key);
  const at = within(line.at, line.options.length);
  return {
    key: line.key,
    head: line.head,
    bottom: line.bottom,
    headColor: isLive ? HEAD : GREY,
    rows: line.options.map((option, index) =>
      choiceRow(
        option,
        {
          isLive,
          isLit: isLive && index === at,
          isPicked: !isLive && line.chosen === option.value,
        },
        () => line.pick(option),
      ),
    ),
    noteClass: "",
    noteColor: HEAD,
    note: isLive ? line.options[at].meta : "",
  };
}

function controlLines(pane: AppPane, isNarrow: boolean, actions: PickerActions): LineView[] {
  return [
    guidanceLine(pane, isNarrow, actions),
    valueLine(pane, {
      key: PaneDrawnPickerLine.LENGTH,
      head: "LENGTH",
      bottom: isNarrow ? "0" : "31px",
      options: LENGTH_OPTIONS,
      at: pane.lengthSel ?? LENGTH_DEFAULT_AT,
      chosen: pane.length,
      pick: (option) => actions.pickLength(pane.id, option),
    }),
    valueLine(pane, {
      key: PaneDrawnPickerLine.TONE,
      head: "TONE",
      bottom: "0",
      options: TONE_OPTIONS,
      at: pane.toneSel ?? TONE_DEFAULT_AT,
      chosen: pane.tone,
      pick: (option) => actions.pickTone(pane.id, option),
    }),
  ];
}

export function pickerView(pane: AppPane, parts: PickerParts): PickerView {
  const { workspaceRows, actions } = parts;
  const isNarrow = parts.paneWidth < NARROW;
  const underColumns = isNarrow ? 0 : 93;
  return {
    ...layoutFields(isNarrow),
    wsListH: (9.5 * 2.1 + workspaceRows.length * 11.5 * 2.1 + underColumns).toFixed(2) + "px",
    onWsListClick: (event) => {
      const pressed = (event as { target?: EventTarget | null } | undefined)?.target;
      const isOnRow = pressed instanceof Element && !!pressed.closest("[data-ws-lit]");
      if (pane.armed && !isOnRow) actions.disarm(pane.id, PickerFolderDisarmedCause.LIST_CLICK);
    },
    wsRows: workspaceRows,
    modelArmed: pane.armed ? "1" : "0",
    modelHeadColor: pane.armed ? HEAD : GREY,
    modelRows: modelRowViews(pane, parts.modelRows),
    lines: controlLines(pane, isNarrow, actions),
    wsQ: pane.wsQ,
    wsPlaceholder: HINT[pane.armed ? pane.pickerHalf : PaneDrawnPickerLine.WS],
    onWsQ: (event) => actions.typePath(pane.id, event.target.value),
    onWsKey: (event) => parts.onKey(event as PickerKey),
  };
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the method `pickerView` and the type `PickerHalf`.
2. In `computeViews` the statement

```tsx
    this.pickerViews = Object.fromEntries(
      state.panes.filter((p) => p.unbound).map((p) => [p.id, this.pickerView(p, fsnap, paneW)]),
    );
```

becomes

```tsx
    this.pickerViews = Object.fromEntries(
      state.panes
        .filter((pane) => pane.unbound)
        .map((pane) => [
          pane.id,
          pickerView(pane, {
            workspaceRows: this.workspaceColumn.rows(pane, fsnap?.recentWorkspaces ?? []),
            modelRows: this.modelColumn.rows(pane, fsnap),
            paneWidth: paneW,
            actions: this.pickerActions,
            onKey: (event) => this.pickerKeys.press(pane.id, event),
          }),
        ]),
    );
```

3. Imports: delete the type import `import type { PaneView } from "../controller";` (card 752 leaves only `PaneView` in it) and the import from `"../window/run_initials/control_lines"`, whole; the import from `"./state/picker"` becomes `import { picker, type PickerView } from "./state/picker";`; the import from `"../window/run_initials/model_column"` becomes `import { ModelColumn } from "../window/run_initials/model_column";`; the import from `"../window/run_initials/picker_keys"` becomes `import { PickerKeys } from "../window/run_initials/picker_keys";`, and after it comes `import { pickerView } from "../window/run_initials/picker_view";`. Take `PaneDrawnPickerLine` and `PickerFolderDisarmedCause` out of the import of `"../vocabulary/signals.gen"`.

Settings the move takes with it:

4. `.dependency-cruiser-known-violations.json`: in the object whose `"to"` is `web/window/run_initials/control_lines.ts`, `"to"` becomes `"web/window/run_initials/picker_view.ts"` and `"unresolvedTo"` becomes `"../window/run_initials/picker_view"` (card 755 takes it away).
5. `scripts/baselines/entries/window-app.json`: the value of `"substrate-ui/web/app/App.tsx"` becomes the size `scripts/check_file_size.py` prints, about 930.

### Content assertions

- `grep -q "export function pickerView" web/window/run_initials/picker_view.ts`
- `sh -c '! grep -nE "private pickerView[[:space:]]*[(]|PickerHalf|wsPlaceholder|GUIDANCE_OPTIONS" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/run_initials/picker_view.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/run_initials/picker_view.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`

No spec covers what the picker shows.

## observation contract

At the close of the pass: the gates `ws_column_opens_down`, `ws_input_caret`, `length_tone_rows`, `model_half_starts_session` and `choose_folder_starts_session`.

## done criteria

`App` works out no field of the picker, and each function of `picker_view.ts` is within the complexity limit of 10 that the method broke at 30.

## notes

A live model row is the column's row as it stands: `ModelColumn` already gives it the pointer, the live colours and an unlit ground. The hint of an unarmed pane is the workspace column's whatever line it last had open, as before.

Build correction, 2026-12-20 (E5): the absence assertion matches the removed `pickerView` method, not the preserved `pickerViews` field.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

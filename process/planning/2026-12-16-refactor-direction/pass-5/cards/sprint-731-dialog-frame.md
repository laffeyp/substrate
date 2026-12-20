# Sprint 731 — the frame every dialog stands in

```yaml
---
id: 731
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Function: the backdrop, the panel and the two ways a dialog closes leave `web/window/Dialogs.tsx` for a component of their own, `web/window/DialogFrame.tsx`, which the three dialogs use. What is drawn does not change.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/window/Dialogs.tsx`
- `web/window/dialog_state.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- `web/window/Dialogs.tsx`, `web/window/dialog_state.ts`

### Invariants

- The elements, their attributes, their styles and their order stay as they are. A click on the backdrop still closes with `cancelled`; a click in the panel still reaches nothing behind it.

## artifact contract

### Files created

`web/window/DialogFrame.tsx`, whole:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The frame every dialog stands in: the dimmed window behind it, its panel, the look of its cancel
// button, and the two ways it closes.

import * as React from "react";
import { closeDialog } from "./dialog_state";
import { DialogClosedOutcome } from "../vocabulary/signals.gen";

const backdrop: React.CSSProperties = {
  position: "fixed",
  inset: 0,
  zIndex: 50,
  background: "rgba(13,16,19,.55)",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
};
const panel: React.CSSProperties = {
  width: 560,
  background: "#26292e",
  border: "1px solid rgba(255,255,255,.09)",
  borderRadius: 10,
  boxShadow: "0 18px 48px rgba(0,0,0,.5)",
  padding: "18px 22px 20px",
  display: "flex",
  flexDirection: "column",
};

export const cancelButton: React.CSSProperties = {
  color: "#9aa0a8",
  border: "1px solid rgba(255,255,255,.09)",
  borderRadius: 5,
  padding: "4px 14px",
  cursor: "pointer",
};

export const cancelDialog = () => closeDialog(DialogClosedOutcome.CANCELLED);
export const confirmDialog = () => closeDialog(DialogClosedOutcome.CONFIRMED);

export function DialogFrame({
  style,
  children,
}: {
  style: React.CSSProperties;
  children: React.ReactNode;
}): React.ReactElement {
  return (
    <div onClick={cancelDialog} style={backdrop}>
      <div onClick={(event) => event.stopPropagation()} style={{ ...panel, ...style }}>
        {children}
      </div>
    </div>
  );
}
```

### Files modified

`web/window/Dialogs.tsx` (line numbers at `d2914853`):

1. Line 11, `import { closeDialog, dialogs } from "./dialog_state";` becomes

```tsx
import { cancelButton, cancelDialog, confirmDialog, DialogFrame } from "./DialogFrame";
import { dialogs } from "./dialog_state";
```

2. Line 40, `import { DialogClosedOutcome, PaneDrawnConnection } from "../vocabulary/signals.gen";` becomes `import { PaneDrawnConnection } from "../vocabulary/signals.gen";`.
3. Delete the constants `backdrop` and `panel` (lines 53–71), `cancel` (lines 88–94), and `swallow`, `cancelDialog` and `confirmDialog` (lines 104–106).
4. In `SettingsDialog`, lines 154–158

```tsx
    <div onClick={cancelDialog} style={backdrop}>
      <div
        onClick={swallow}
        style={{ ...panel, gap: 14, fontSize: 12, maxHeight: "85vh", overflowY: "auto" }}
      >
```

become

```tsx
    <DialogFrame style={{ gap: 14, fontSize: 12, maxHeight: "85vh", overflowY: "auto" }}>
```

and its last two closing tags, lines 534–535 (`      </div>` and `    </div>`), become `    </DialogFrame>`. On line 530 `...cancel` becomes `...cancelButton`.

5. In `ExportDialog`, lines 541–542

```tsx
    <div onClick={cancelDialog} style={backdrop}>
      <div onClick={swallow} style={{ ...panel, gap: 12, fontSize: 12 }}>
```

become `    <DialogFrame style={{ gap: 12, fontSize: 12 }}>`, and its last two closing tags, lines 616–617, become `    </DialogFrame>`.

6. In `EndSessionDialog`, lines 643–644

```tsx
    <div onClick={cancelDialog} style={backdrop}>
      <div onClick={swallow} style={{ ...panel, gap: 12 }}>
```

become `    <DialogFrame style={{ gap: 12 }}>`, and its last two closing tags, lines 671–672, become `    </DialogFrame>`. On line 651 `style={cancel}` becomes `style={cancelButton}`.

Prettier sets the indentation of what stands inside the frame.

### Content assertions

- `grep -q "export function DialogFrame" web/window/DialogFrame.tsx`
- `sh -c '! grep -nE "backdrop|swallow|closeDialog" web/window/Dialogs.tsx'`
- `sh -c 'test $(grep -c "<DialogFrame " web/window/Dialogs.tsx) -eq 3'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/DialogFrame.tsx web/window/Dialogs.tsx`
- `npx eslint web/window/DialogFrame.tsx web/window/Dialogs.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`

No spec mounts a dialog.

## observation contract

At the close of the pass: the gates `dialogs`, `terminal_type`, `menu_commands` and `escape_order`.

## done criteria

The three dialogs draw inside one `DialogFrame`, and the frame's styles and closings are written once.

## notes

Existing parts used (rule 12): `closeDialog` of `dialog_state.ts`. `ExportDialog` writes the cancel button's five style values out by hand; that text is left as it is.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

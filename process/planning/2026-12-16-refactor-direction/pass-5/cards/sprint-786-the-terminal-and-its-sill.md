---
id: 786
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 786 — the terminal and its sill

## scope

In substrate-ui, the editor's substrate terminal and the sill it folds to move from `EditorArea` to `web/editor/EditorTerminal.tsx`, as the components `EditorTerminal` and `EditorSill`. `EditorArea` still decides where the terminal stands and whether it is folded.

## prerequisites

- 785 (changes `EditorArea.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/EditorArea.tsx`
- `web/editor/EditorColumn.tsx`
- `web/surface/appearance/look.ts`
- `web/surface/appearance/terminal_typography.ts`
- `eslint-suppressions.json`, the entry of `web/editor/EditorArea.tsx`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A character typed on the sill goes to the end of the pane's input, unfolds the terminal with the cause `KEY`, and the next frame puts the caret at the end of the input bar. A key with ⌘, ⌃ or ⌥, or one that is not a single character, passes through.
- The order under the terminal's head stays: the find bar, the transcript, the session's line, the background tasks, the input bar.
- `data-editor-area="bottom"` with `data-editor-dock`, `data-editor-sill`, `data-editor-terminal-head`, `data-vm-transcript-mount` and `data-vm-atom-root` stay as they are.

## artifact contract

### Files created

- `web/editor/EditorTerminal.tsx`

### Files modified

- `web/editor/EditorArea.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/EditorTerminal.tsx`**, the whole file:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The editor's substrate terminal: the pane's transcript, its activity line, its background tasks
// and its input bar, docked under the centre or at its right; and the sill it folds to, where a
// typed character opens it again.

import * as React from "react";
import { DIVIDER, GLYPH, LABEL } from "./EditorColumn";
import { foldColumn } from "./editor_layout";
import type { EditorState } from "./editor_pane_state";
import { LOOK, transcriptVars, type Look, type Scheme } from "../surface/appearance/look";
import { transcriptTypeStyle, type TerminalType } from "../surface/appearance/terminal_typography";
import { ADD_HINT } from "../surface/control_notes";
import { setFindScope } from "../surface/find";
import { FindBar } from "../surface/FindBar";
import { InputBar } from "../surface/input/InputBar";
import { paneInput, setText } from "../surface/input/input_draft";
import { BackgroundTaskRows } from "../views/BackgroundTaskRows";
import { SessionBarLine } from "../views/SessionBarLine";
import { TranscriptView } from "../views/transcript/TranscriptView";
import { EditorColumnFoldedCause } from "../vocabulary/signals.gen";

function typeIntoInputBar(paneId: number, character: string): void {
  setText(paneId, paneInput(paneId).text + character);
  foldColumn("bottom", false, EditorColumnFoldedCause.KEY, paneId);
  requestAnimationFrame(() => {
    const box = document.querySelector<HTMLTextAreaElement>(
      '[data-editor-area="bottom"] textarea[data-input-bar]',
    );
    if (box) {
      box.focus();
      box.setSelectionRange(box.value.length, box.value.length);
    }
  });
}

export function EditorSill({
  paneId,
  look,
  parked,
}: {
  paneId: number;
  look: Look;
  parked: boolean;
}): React.ReactElement {
  return (
    <div
      data-editor-sill="1"
      onKeyDownCapture={(event) => {
        if (event.metaKey || event.ctrlKey || event.altKey || event.key.length !== 1) return;
        event.preventDefault();
        typeIntoInputBar(paneId, event.key);
      }}
      style={{
        flex: "none",
        display: "flex",
        alignItems: "center",
        gap: 12,
        padding: "0 12px",
        borderTop: DIVIDER,
        background: LOOK[look].ground,
      }}
    >
      <div style={{ flex: 1, minWidth: 0 }}>
        <InputBar paneId={paneId} compact />
      </div>
      <span
        data-editor-fold="bottom"
        onClick={() => foldColumn("bottom", false, EditorColumnFoldedCause.RAIL, paneId)}
        style={{ ...GLYPH, fontSize: 10.5 }}
      >
        ▴ history{parked ? <span style={{ color: "#82a5c8" }}> · ◐ parked</span> : null}
      </span>
    </div>
  );
}

export function EditorTerminal({
  paneId,
  fontSize,
  dock,
  size,
  look,
  scheme,
  terminalType,
}: {
  paneId: number;
  fontSize: number;
  dock: EditorState["dock"];
  size: number;
  look: Look;
  scheme: Scheme;
  terminalType: TerminalType;
}): React.ReactElement {
  return (
    <div
      data-editor-area="bottom"
      data-editor-dock={dock}
      style={
        dock === "bottom"
          ? {
              height: size,
              flex: "none",
              display: "flex",
              flexDirection: "column",
              borderTop: DIVIDER,
              background: LOOK[look].ground,
              minHeight: 0,
            }
          : {
              flex: `0 1 ${size}px`,
              minWidth: 0,
              display: "flex",
              flexDirection: "column",
              borderLeft: DIVIDER,
              background: LOOK[look].ground,
              minHeight: 0,
            }
      }
    >
      <div
        data-editor-terminal-head="1"
        title={ADD_HINT}
        style={{ flex: "none", padding: "6px 16px 2px", display: "flex", ...LABEL }}
      >
        SUBSTRATE TERMINAL
        <span style={{ flex: 1 }} />
        <span
          data-editor-fold="bottom"
          title="fold the terminal (⌘J)"
          onClick={() => foldColumn("bottom", true, EditorColumnFoldedCause.RAIL, paneId)}
          style={GLYPH}
        >
          ▾
        </span>
      </div>
      <div style={{ flex: "none" }}>
        <FindBar view="meta" />
      </div>
      <div
        onClick={() => setFindScope("transcript")}
        style={{
          flex: 1,
          overflowY: "auto",
          overflowX: "hidden",
          padding: "2px 16px",
          minWidth: 0,
          minHeight: 0,
          ...transcriptTypeStyle(fontSize, LOOK[look].terminalLineHeight),
          ...transcriptVars(LOOK[look], scheme, terminalType),
        }}
      >
        <div data-vm-transcript-mount="editor" data-pane-id={String(paneId)}>
          <div data-vm-atom-root="editor" data-pane-id={String(paneId)}>
            <TranscriptView paneId={paneId} view="reveal" />
          </div>
        </div>
      </div>
      <div style={{ flex: "none" }}>
        <SessionBarLine paneId={paneId} view="meta" />
      </div>
      <div style={{ flex: "none" }}>
        <BackgroundTaskRows paneId={paneId} view="meta" />
      </div>
      <div style={{ flex: "none", padding: "4px 16px 10px" }}>
        <InputBar paneId={paneId} />
      </div>
    </div>
  );
}
```

**`web/editor/EditorArea.tsx`**, the imports. Delete these lines:

```tsx
import { TranscriptView } from "../views/transcript/TranscriptView";
import { transcriptTypeStyle } from "../surface/appearance/terminal_typography";
import { SessionBarLine } from "../views/SessionBarLine";
import { BackgroundTaskRows } from "../views/BackgroundTaskRows";
import { FindBar } from "../surface/FindBar";
import { InputBar } from "../surface/input/InputBar";
import { paneInput, setText } from "../surface/input/input_draft";
import { setFindScope } from "../surface/find";
import { foldColumn } from "./editor_layout";
import { ADD_HINT } from "../surface/control_notes";
import { EditorColumnFoldedCause } from "../vocabulary/signals.gen";
```

**`web/editor/EditorArea.tsx`**, two imports. Old:

```tsx
import { LOOK, transcriptVars } from "../surface/appearance/look";
```

New:

```tsx
import { LOOK } from "../surface/appearance/look";
```

Old:

```tsx
import { DIVIDER, GLYPH, Handle, LABEL, Rail, SUNK, TAB_ROW } from "./EditorColumn";
```

New:

```tsx
import { Handle, Rail, SUNK, TAB_ROW } from "./EditorColumn";
import { EditorSill, EditorTerminal } from "./EditorTerminal";
```

**`web/editor/EditorArea.tsx`**, in `EditorArea`: replace everything from `const sill = (` to the end of `terminal`, which is the line `  );` directly before `const startCol = swapped`, with:

```tsx
  const terminal = (
    <EditorTerminal
      paneId={paneId}
      fontSize={fontSize}
      dock={dock}
      size={dock === "bottom" ? sizes.bottom : sizes.side}
      look={look}
      scheme={scheme}
      terminalType={terminalType}
    />
  );
```

**`web/editor/EditorArea.tsx`**, in the centre column. Old:

```tsx
        {folded.bottom ? sill : dock === "bottom" ? terminal : null}
```

New:

```tsx
        {folded.bottom ? (
          <EditorSill paneId={paneId} look={look} parked={parked} />
        ) : dock === "bottom" ? (
          terminal
        ) : null}
```

**`eslint-suppressions.json`**, the entry of `web/editor/EditorArea.tsx`. Old:

```json
  "web/editor/EditorArea.tsx": {
    "@typescript-eslint/no-unnecessary-type-assertion": {
      "count": 1
    },
    "@typescript-eslint/unbound-method": {
      "count": 12
    },
    "complexity": {
      "count": 1
    },
    "id-length": {
      "count": 1
    }
  },
```

New:

```json
  "web/editor/EditorArea.tsx": {
    "@typescript-eslint/unbound-method": {
      "count": 12
    },
    "complexity": {
      "count": 1
    }
  },
```

Then `npx prettier --write web/editor/EditorTerminal.tsx web/editor/EditorArea.tsx`, and stage the files.

### Content assertions

- `grep -nE "^export function (EditorSill|EditorTerminal)\(" web/editor/EditorTerminal.tsx`
- `sh -c '! grep -nE "InputBar|TranscriptView|data-editor-sill|foldColumn" web/editor/EditorArea.tsx'`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/EditorTerminal.tsx web/editor/EditorArea.tsx` returns 0
- `npx prettier --check web/editor/EditorTerminal.tsx web/editor/EditorArea.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/column_sizes.spec.ts web/surface/input/__tests__/input_draft.spec.ts` returns 0

## observation contract

The window gates run at the close of the pass: `editor_view` reads the terminal and its line, `editor_folds` folds it to the sill and types there, `editor_layout` docks it at the right, `editor_resize` drags its edge, `editor_ground` reads its background, `reveal_keys` its keys.

## done criteria

The terminal and its sill are drawn by `EditorTerminal.tsx`.

## notes

- Existing parts used: the frame of `EditorColumn.tsx`, `foldColumn`, and the transcript, bars and input of `views/` and `surface/` that the component drew before.
- The style of the transcript's box needs no assertion: ESLint reported the old one as unnecessary, and a small file with the same spread typechecks (recorded in the deck).
- Neither component has an effect of its own. Folding still replaces the one by the other, so the transcript and the input bar mount anew, as today.
- The setting does not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gates of the close.
- [x] At most two files modified, one concept.

---
id: 785
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 785 — the right column

## scope

In substrate-ui, what `inspectorColumn` draws when the right column is not folded moves from `EditorArea` to the component `RightColumn` in `web/editor/RightColumn.tsx`: the head that names the inspector's file or the meta pane's record, and the inspector or the meta pane under it. `EditorArea` still chooses between the rail and the column.

## prerequisites

- 784 (changes `EditorArea.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/EditorArea.tsx`
- `web/editor/EditorColumn.tsx`
- `web/editor/Inspector.tsx`
- `eslint-suppressions.json`, the entry of `web/editor/EditorArea.tsx`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The column is 400 px wide under the meta pane and the dragged width under the inspector.
- The record's name is the session's name, or the first seven characters of its id without `s_`.

## artifact contract

### Files created

- `web/editor/RightColumn.tsx`

### Files modified

- `web/editor/EditorArea.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/RightColumn.tsx`**, the whole file:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The editor's right column when it is not folded: the inspector under the shown file's name, or
// the meta pane under the session's name and its count of events.

import * as React from "react";
import { DIVIDER, GLYPH, SUNK, TAB_ROW } from "./EditorColumn";
import { Inspector } from "./Inspector";
import { foldColumn } from "./editor_layout";
import type { EditorState } from "./editor_pane_state";
import { MetaView } from "../views/MetaView";
import { EditorColumnFoldedCause } from "../vocabulary/signals.gen";

const TITLE: React.CSSProperties = { fontSize: 9.5, letterSpacing: ".12em", color: "#9aa0a8" };

function MetaHead({
  sessionId,
  sessionName,
  eventCount,
}: {
  sessionId: string;
  sessionName: string | null;
  eventCount: number;
}): React.ReactElement {
  return (
    <>
      <span style={TITLE}>META</span>
      <span
        data-record-name="1"
        title={sessionId}
        style={{
          fontSize: 10.5,
          color: "#62676f",
          overflow: "hidden",
          textOverflow: "ellipsis",
          minWidth: 0,
        }}
      >
        {sessionName || sessionId.replace(/^s_/, "").slice(0, 7)}
      </span>
      <span data-record-head="1" style={{ fontSize: 10.5, color: "#62676f", flex: "none" }}>
        · {eventCount} events
      </span>
    </>
  );
}

function InspectorHead({ file }: { file: string | null }): React.ReactElement {
  return (
    <>
      <span style={TITLE}>INSPECTOR</span>
      {file ? (
        <span
          data-inspector-file="1"
          style={{
            fontSize: 10.5,
            color: "#62676f",
            overflow: "hidden",
            textOverflow: "ellipsis",
          }}
        >
          {file.slice(file.lastIndexOf("/") + 1)}
        </span>
      ) : null}
    </>
  );
}

export function RightColumn({
  paneId,
  sessionId,
  sessionName,
  eventCount,
  workspace,
  showing,
  file,
  width,
  start,
}: {
  paneId: number;
  sessionId: string;
  sessionName: string | null;
  eventCount: number;
  workspace: string | null;
  showing: EditorState["showing"];
  file: string | null;
  width: number;
  start: boolean;
}): React.ReactElement {
  const metaOpen = showing === "meta";
  return (
    <div
      data-editor-area="right"
      data-showing={showing}
      style={{
        flex: metaOpen ? "0 1 400px" : `0 1 ${width}px`,
        minWidth: 0,
        overflow: "hidden",
        display: "flex",
        flexDirection: "column",
        background: SUNK,
        [start ? "borderRight" : "borderLeft"]: DIVIDER,
        minHeight: 0,
        position: "relative",
      }}
    >
      <div
        style={{
          height: TAB_ROW,
          flex: "none",
          display: "flex",
          alignItems: "center",
          padding: "0 14px",
          gap: 8,
          borderBottom: "1px solid rgba(255,255,255,.055)",
          whiteSpace: "nowrap",
        }}
      >
        {metaOpen ? (
          <MetaHead sessionId={sessionId} sessionName={sessionName} eventCount={eventCount} />
        ) : (
          <InspectorHead file={file} />
        )}
        <span style={{ flex: 1 }} />
        <span
          data-editor-fold="right"
          title={`fold the ${metaOpen ? "meta pane" : "inspector"} (⌥⌘R)`}
          onClick={() => foldColumn("right", true, EditorColumnFoldedCause.RAIL, paneId)}
          style={GLYPH}
        >
          {start ? "◂" : "▸"}
        </span>
      </div>
      {metaOpen ? (
        <div style={{ flex: 1, display: "flex", minHeight: 0 }}>
          <MetaView paneId={paneId} gutter={false} />
        </div>
      ) : (
        <Inspector paneId={paneId} workspace={workspace} />
      )}
    </div>
  );
}
```

**`web/editor/EditorArea.tsx`**, the imports. Old:

```tsx
import { Inspector } from "./Inspector";
import { MetaView } from "../views/MetaView";
```

New:

```tsx
import { RightColumn } from "./RightColumn";
```

The import of `./EditorColumn` does not change: the terminal and the groups still use every name in it.

**`web/editor/EditorArea.tsx`**, in `EditorArea`: replace everything from `const metaOpen = ed.showing === "meta";` to the end of `inspectorColumn`, which is the line `    );` directly before `const sill = (`, with:

```tsx
  const inspectorColumn = (start: boolean) =>
    folded.right ? (
      <Rail
        column="right"
        label={ed.showing === "meta" ? "META" : "INSPECTOR"}
        start={start}
        paneId={paneId}
      />
    ) : (
      <RightColumn
        paneId={paneId}
        sessionId={sessionId}
        sessionName={snap?.sessionName ?? null}
        eventCount={snap?.envelopeCount ?? 0}
        workspace={workspace}
        showing={ed.showing}
        file={ed.active}
        width={sizes.right}
        start={start}
      />
    );
```

**`eslint-suppressions.json`**, in the entry of `web/editor/EditorArea.tsx`. Old:

```json
    "complexity": {
      "count": 2
    },
```

New:

```json
    "complexity": {
      "count": 1
    },
```

Then `npx prettier --write web/editor/RightColumn.tsx web/editor/EditorArea.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function RightColumn({" web/editor/RightColumn.tsx`
- `sh -c '! grep -nE "MetaView|<Inspector|data-record-name|metaOpen" web/editor/EditorArea.tsx'`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/RightColumn.tsx web/editor/EditorArea.tsx` returns 0
- `npx prettier --check web/editor/RightColumn.tsx web/editor/EditorArea.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/editor_pane_state.spec.ts` returns 0

## observation contract

The window gates run at the close of the pass: `editor_inspector` reads the inspector and its head, `editor_meta_pane` the meta pane, its record's name and its count, `editor_folds` and `editor_layout` the fold and the swap.

## done criteria

The right column is drawn by `RightColumn`, and `EditorArea.tsx` imports neither the inspector nor the meta pane.

## notes

- Existing parts used: the frame of `EditorColumn.tsx`, `Inspector`, `MetaView`, `foldColumn`.
- The complexity finding that stays is `EditorArea` itself, the component that arranges the areas.
- `RightColumn` has no effect of its own.
- The setting does not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gates of the close.
- [x] At most two files modified, one concept.

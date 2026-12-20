---
id: 784
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 784 — the left column

## scope

In substrate-ui, what `filesColumn` draws when the left column is not folded moves from `EditorArea` to the component `LeftColumn` in `web/editor/LeftColumn.tsx`: the tab row, the files tree, the search, the open files, the activity and the line at the foot. `workspaceFoot` and the colour `SELECT`, which only it uses, go with it. `EditorArea` still chooses between the rail and the column.

## prerequisites

- 783 (changes `EditorArea.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/EditorArea.tsx`
- `web/editor/EditorColumn.tsx`
- `web/editor/OpenAndActivityTabs.tsx`
- `web/editor/editor_pane_state.ts`
- `eslint-suppressions.json`, the entry of `web/editor/EditorArea.tsx`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The tree and the search stay mounted whichever tab is shown, hidden by `display`, and keyed by the session, so a tab switch keeps their state.
- The open and the activity tabs are mounted only while shown.
- Every `data-editor-*` attribute and title stays as it is.

## artifact contract

### Files created

- `web/editor/LeftColumn.tsx`

### Files modified

- `web/editor/EditorArea.tsx`
- `eslint-suppressions.json`, `scripts/baselines/entries/window-editor-area.json` (settings)

### Edits

**`web/editor/LeftColumn.tsx`**, the whole file:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The editor's left column when it is not folded: its tab row, the files tree, the search, the open
// files or the session's activity, and the line at its foot.

import * as React from "react";
import { DIVIDER, GLYPH, SUNK, TAB_ROW } from "./EditorColumn";
import { FileTree } from "./FileTree";
import { ActivityTab, OpenTab } from "./OpenAndActivityTabs";
import { SearchTab } from "./WorkspaceSearch";
import { foldColumn } from "./editor_layout";
import { editorFor, type EditorState } from "./editor_pane_state";
import { EditorColumnFoldedCause } from "../vocabulary/signals.gen";

type LeftTab = EditorState["leftTab"];

const SELECT = "#2e3138";
const TABS: readonly { tab: LeftTab; title?: string }[] = [
  { tab: "files" },
  { tab: "search", title: "search the workspace (⌘⇧F)" },
  { tab: "open", title: "the files open in the editor" },
  { tab: "activity", title: "every file the session touched, newest first" },
];
const FOOT: React.CSSProperties = {
  flex: "none",
  padding: "6px 12px 8px",
  borderTop: DIVIDER,
  whiteSpace: "nowrap",
  overflow: "hidden",
  textOverflow: "ellipsis",
};

const tabStyle = (lit: boolean): React.CSSProperties => ({
  padding: "1px 5px",
  borderRadius: 4,
  fontSize: 10.5,
  whiteSpace: "nowrap",
  cursor: "pointer",
  ...(lit ? { background: SELECT, color: "#d7dade" } : { color: "#62676f" }),
});

function workspaceFoot(path: string | null, shape: string | null): string {
  const where = (path || "").replace(/^\/Users\/[^/]+/, "~");
  return [where, shape].filter(Boolean).join(" · ");
}

function TabRow({
  paneId,
  shown,
  start,
}: {
  paneId: number;
  shown: LeftTab;
  start: boolean;
}): React.ReactElement {
  const editor = editorFor(paneId);
  return (
    <div
      style={{
        height: TAB_ROW,
        flex: "none",
        display: "flex",
        alignItems: "center",
        padding: "0 6px",
        gap: 0,
        borderBottom: "1px solid rgba(255,255,255,.055)",
        whiteSpace: "nowrap",
        minWidth: 0,
      }}
    >
      {TABS.map(({ tab, title }) => (
        <span
          key={tab}
          data-editor-left-tab={tab}
          data-on={tab === shown ? "1" : "0"}
          title={title}
          onClick={() => editor.set({ leftTab: tab })}
          style={tabStyle(tab === shown)}
        >
          {tab}
        </span>
      ))}
      <span style={{ flex: 1 }} />
      <span
        data-editor-fold="left"
        title={`fold the ${shown} (⌥⌘L)`}
        onClick={() => foldColumn("left", true, EditorColumnFoldedCause.RAIL, paneId)}
        style={{ ...GLYPH, padding: "0 0 0 4px" }}
      >
        {start ? "◂" : "▸"}
      </span>
    </div>
  );
}

export function LeftColumn({
  paneId,
  sessionId,
  workspace,
  shape,
  tab,
  width,
  start,
}: {
  paneId: number;
  sessionId: string;
  workspace: string | null;
  shape: string | null;
  tab: LeftTab;
  width: number;
  start: boolean;
}): React.ReactElement {
  return (
    <div
      data-editor-area="left"
      data-left-tab={tab}
      style={{
        flex: `0 1 ${width}px`,
        minWidth: 0,
        overflow: "hidden",
        display: "flex",
        flexDirection: "column",
        background: SUNK,
        [start ? "borderRight" : "borderLeft"]: DIVIDER,
        minHeight: 0,
      }}
    >
      <TabRow paneId={paneId} shown={tab} start={start} />
      <div
        data-editor-tree="1"
        style={{
          flex: 1,
          overflow: "auto",
          minHeight: 0,
          display: tab === "files" ? undefined : "none",
        }}
      >
        <FileTree key={sessionId} sessionId={sessionId} paneId={paneId} />
      </div>
      <div
        style={{
          flex: 1,
          minHeight: 0,
          minWidth: 0,
          flexDirection: "column",
          display: tab === "search" ? "flex" : "none",
        }}
      >
        <SearchTab key={sessionId} sessionId={sessionId} paneId={paneId} />
      </div>
      {tab === "open" && <OpenTab />}
      {tab === "activity" && <ActivityTab paneId={paneId} workspace={workspace} />}
      {tab === "search" ? (
        <div data-editor-search-keys="1" style={{ ...FOOT, fontSize: 10, color: "#4a4e55" }}>
          ⌘⇧F · ↵ next · ⌘⇧↵ replace all
        </div>
      ) : (
        <div
          data-editor-workspace="1"
          title={workspace || ""}
          style={{ ...FOOT, fontSize: 10.5, color: "#62676f" }}
        >
          {workspaceFoot(workspace, shape)}
        </div>
      )}
    </div>
  );
}
```

**`web/editor/EditorArea.tsx`**, the imports. Old:

```tsx
import { FileTree } from "./FileTree";
import { SearchTab } from "./WorkspaceSearch";
import { ActivityTab, OpenTab } from "./OpenAndActivityTabs";
```

New:

```tsx
import { LeftColumn } from "./LeftColumn";
```

**`web/editor/EditorArea.tsx`**: delete `const SELECT = "#2e3138";` and the whole function `workspaceFoot`, each with the blank line after it.

**`web/editor/EditorArea.tsx`**, in `EditorArea`: replace everything from `const tab = ed.leftTab;` to the end of `filesColumn`, which is the line `    );` directly before `const metaOpen = ed.showing === "meta";`, with:

```tsx
  const filesColumn = (start: boolean) =>
    folded.left ? (
      <Rail column="left" label={ed.leftTab.toUpperCase()} start={start} paneId={paneId} />
    ) : (
      <LeftColumn
        paneId={paneId}
        sessionId={sessionId}
        workspace={workspace}
        shape={shape}
        tab={ed.leftTab}
        width={sizes.left}
        start={start}
      />
    );
```

`EditorArea` no longer uses the store itself, but for its subscription: `const editor = editorFor(paneId);` stays.

**`eslint-suppressions.json`**, in the entry of `web/editor/EditorArea.tsx`. Old:

```json
    "complexity": {
      "count": 3
    },
    "id-length": {
      "count": 1
    }
```

New:

```json
    "complexity": {
      "count": 2
    },
    "id-length": {
      "count": 1
    }
```

**`scripts/baselines/entries/window-editor-area.json`**. Old:

```json
    "substrate-ui/web/editor/EditorArea.tsx": 570
```

New:

```json
    "substrate-ui/web/editor/EditorArea.tsx": null
```

Then `npx prettier --write web/editor/LeftColumn.tsx web/editor/EditorArea.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function LeftColumn({" web/editor/LeftColumn.tsx`
- `sh -c '! grep -nE "FileTree|SearchTab|workspaceFoot|data-editor-left-tab" web/editor/EditorArea.tsx'`
- `sh -c 'test $(wc -l < web/editor/EditorArea.tsx) -lt 500'`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/LeftColumn.tsx web/editor/EditorArea.tsx` returns 0
- `npx prettier --check web/editor/LeftColumn.tsx web/editor/EditorArea.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/editor_pane_state.spec.ts web/editor/__tests__/column_sizes.spec.ts` returns 0

## observation contract

The window gates run at the close of the pass: `editor_left_tabs` shows each tab, `editor_view` and `editor_tree` read the column and its foot, `editor_layout` swaps the sides, `editor_search` reads the search tab.

## done criteria

The left column is drawn by `LeftColumn`, and `EditorArea.tsx` is under 500 lines.

## notes

- Existing parts used: `SUNK`, `DIVIDER`, `GLYPH` and `TAB_ROW` of `EditorColumn.tsx`, `FileTree`, `SearchTab`, `OpenTab`, `ActivityTab`, `foldColumn`, `editorFor`.
- The four tabs were written out four times; they are one row over `TABS` (rule 13).
- `LeftColumn` has no effect of its own, so the effects below it run in the order they do today. The component is named for `data-editor-area="left"` and the header's words, "the left column".
- The settings do not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gates of the close.
- [x] At most two files modified, one concept.

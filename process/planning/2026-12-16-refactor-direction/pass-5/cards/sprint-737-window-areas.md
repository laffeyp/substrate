# Sprint 737 — the window's areas, drawn by one component

```yaml
---
id: 737
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Function: what `App.render` draws becomes the component `WindowAreas` in `web/window/WindowAreas.tsx`, with the meta view and the pages as components of their own in the same file. `App` hands it the open view, the focused pane and the sizes. The note of an area's render error, `App.onBoundaryError`, goes with it.

## prerequisites

- 736 (the settings files stand as it leaves them)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/app/App.tsx`
- `web/window/ErrorBoundary.tsx`, `web/window/open_view.ts`
- `.dependency-cruiser.cjs`, the rule `window-only-from-entry`

## signal contract

### Emits

none — behavior-preserving. `WINDOW_FAULTED` from a boundary keeps its payload, `where: "ErrorBoundary"` among it.

### Consumes

- the files above

### Invariants

- The elements, attributes, styles and their order stay, and so do the keys of the transcript, the meta view and the editor, which make each anew when the focused pane changes.
- Each page keeps its own boundary, so one page's error does not show on another.

## artifact contract

### Files created

`web/window/WindowAreas.tsx`, whole:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The window's areas in their places: the top bar, then the panes, the meta view, the editor or a
// page, then the footer, with the dialogs, the context menu and the first-run window over them. An
// error in one area is caught at its edge, and the others go on.

import * as React from "react";
import { EditorArea } from "../editor/EditorArea";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import { LOOK, transcriptVars } from "../surface/appearance/look";
import { transcriptTypeStyle } from "../surface/appearance/terminal_typography";
import { setFindScope } from "../surface/find";
import { FindBar } from "../surface/FindBar";
import { InputBar } from "../surface/input/InputBar";
import { fontSize, settings } from "../surface/viewer_settings";
import { BackgroundTaskRows } from "../views/BackgroundTaskRows";
import { MetaView } from "../views/MetaView";
import { SessionBarLine } from "../views/SessionBarLine";
import { TranscriptView } from "../views/transcript/TranscriptView";
import { Signal, WindowFaultedSource } from "../vocabulary/signals.gen";
import { ContextMenu } from "./ContextMenu";
import { Dialogs } from "./Dialogs";
import { ErrorBoundary } from "./ErrorBoundary";
import { FirstRun } from "./FirstRun";
import { Footer } from "./Footer";
import { pageOf, Surface, type Page, type ViewState } from "./open_view";
import { AssayPage } from "./pages/AssayPage";
import { RecordsPage } from "./pages/RecordsPage";
import { StudioPage } from "./pages/StudioPage";
import { PanesView } from "./PanesView";
import { TopBar } from "./TopBar";
import "./window.css";

function noteFault(area: string, error: Error): void {
  emitSignal(Signal.WINDOW_FAULTED, {
    error_type: error?.name || "non-error",
    source: WindowFaultedSource.ERROR,
    where: "ErrorBoundary",
    area,
  });
}

function Area({
  name,
  children,
}: {
  name: string;
  children: React.ReactNode;
}): React.ReactElement {
  return (
    <ErrorBoundary area={name} onError={noteFault}>
      {children}
    </ErrorBoundary>
  );
}

function MetaTranscript({
  paneId,
  transcriptSize,
}: {
  paneId: number;
  transcriptSize: number;
}): React.ReactElement {
  const { look, scheme, terminalType } = settings.getSnapshot();
  return (
    <div
      onClick={() => setFindScope("transcript")}
      style={{
        flex: 1,
        overflowY: "auto",
        overflowX: "hidden",
        padding: "20px 26px",
        minWidth: 0,
        ...transcriptTypeStyle(transcriptSize, LOOK[look].metaLineHeight),
        ...transcriptVars(LOOK[look], scheme, terminalType),
      }}
    >
      <Area name="transcript">
        <div key={paneId} data-vm-transcript-mount="reveal" data-pane-id={String(paneId)}>
          <div data-vm-atom-root="reveal" data-pane-id={String(paneId)}>
            <TranscriptView paneId={paneId} view="reveal" />
          </div>
        </div>
      </Area>
    </div>
  );
}

function MetaArea({
  paneId,
  split,
  transcriptSize,
}: {
  paneId: number;
  split: number;
  transcriptSize: number;
}): React.ReactElement {
  return (
    <div style={{ flex: 1, display: "flex", flexDirection: "column", minHeight: 0 }}>
      <div style={{ flex: 1, display: "flex", minHeight: 0, position: "relative" }}>
        <div
          style={{
            flex: split.toFixed(3) + " 1 0%",
            display: "flex",
            flexDirection: "column",
            minWidth: 0,
            background: "#212327",
          }}
        >
          <div data-view="meta" data-pane-id={String(paneId)} style={{ flex: "none" }}>
            <FindBar view="meta" />
          </div>
          <MetaTranscript paneId={paneId} transcriptSize={transcriptSize} />
          <div data-view="meta" data-pane-id={String(paneId)} style={{ flex: "none" }}>
            <SessionBarLine paneId={paneId} view="meta" />
          </div>
          <div data-view="meta" data-pane-id={String(paneId)} style={{ flex: "none" }}>
            <BackgroundTaskRows paneId={paneId} view="meta" />
          </div>
          <div
            data-view="meta"
            data-pane-id={String(paneId)}
            style={{ flex: "none", padding: "12px 26px 18px" }}
          >
            <InputBar paneId={paneId} />
          </div>
        </div>
        <Area name="meta">
          <MetaView key={paneId} paneId={paneId} />
        </Area>
      </div>
    </div>
  );
}

function OpenPage({ page }: { page: Page | null }): React.ReactElement {
  return (
    <>
      {page === Surface.Records && (
        <Area name="records">
          <div
            data-app-mount="records"
            style={{ flex: 1, overflow: "auto", background: "#212327", padding: "22px 22px" }}
          >
            <RecordsPage />
          </div>
        </Area>
      )}
      {page === Surface.Assay && (
        <Area name="assays">
          <div
            data-app-mount="assays"
            style={{ flex: 1, overflow: "auto", background: "#212327", padding: "20px 40px" }}
          >
            <AssayPage />
          </div>
        </Area>
      )}
      {page === Surface.Studio && (
        <Area name="studio">
          <StudioPage />
        </Area>
      )}
    </>
  );
}

export function WindowAreas({
  open,
  paneId,
  sessionId,
  workspace,
  shape,
  metaSplit,
  defaultFontSize,
}: {
  open: ViewState;
  paneId: number;
  sessionId: string;
  workspace: string | null;
  shape: string | null;
  metaSplit: number;
  defaultFontSize: number;
}): React.ReactElement {
  const transcriptSize = fontSize(defaultFontSize);
  return (
    <div
      style={{
        height: "100vh",
        display: "flex",
        flexDirection: "column",
        background: "#212327",
        color: "#b9bec5",
        fontFamily: "ui-monospace,'SF Mono',Menlo,Consolas,monospace",
        fontSize: 13,
        overflow: "hidden",
      }}
    >
      <div style={{ flex: "none", minWidth: 0 }}>
        <TopBar />
      </div>
      {open.view === "panes" && <PanesView />}
      {open.view === "meta" && (
        <MetaArea paneId={paneId} split={metaSplit} transcriptSize={transcriptSize} />
      )}
      {open.view === "editor" && (
        <Area name="editor">
          <EditorArea
            key={paneId}
            paneId={paneId}
            fontSize={transcriptSize}
            sessionId={sessionId}
            workspace={workspace}
            shape={shape}
          />
        </Area>
      )}
      <OpenPage page={pageOf(open)} />
      <div style={{ flex: "none" }}>
        <Footer />
      </div>
      <Dialogs defaultFontSize={defaultFontSize} />
      <ContextMenu />
      <FirstRun />
    </div>
  );
}
```

### Files modified

`web/app/App.tsx` (line numbers at `d2914853`):

1. Delete the member `onBoundaryError`, lines 1292–1299.
2. Replace the method `render`, lines 2112–2246, with

```tsx
  override render(): React.ReactElement {
    const state = this.state;
    const pane = this.pane(state.focused) ?? state.panes[0];
    const snapshot = this.snap(pane.id);
    return (
      <WindowAreas
        open={state.vs}
        paneId={pane.id}
        sessionId={snapshot?.sessionId ?? ""}
        workspace={snapshot?.workspacePath ?? (pane.ws || null)}
        shape={pane.shape || null}
        metaSplit={state.metaSplit}
        defaultFontSize={this.props.transcriptFontSize ?? 13}
      />
    );
  }
```

3. Delete the imports of `TranscriptView` (line 35), `LOOK, transcriptVars` (37), `transcriptTypeStyle` (38), `SessionBarLine` (126), `BackgroundTaskRows` (127), `AssayPage` (128), `EditorArea` (129), `Dialogs`, `FindBar`, `FirstRun`, `Footer`, `InputBar`, `MetaView`, `PanesView`, `RecordsPage`, `StudioPage`, `TopBar`, `ContextMenu`, `ErrorBoundary` (142–153) and `"../window/window.css"` (155). `import { closeMenu, menuKey, menuOpen } from "../surface/context_menu";` (154) stays.
4. On line 67 take `setFindScope` out of the import from `"../surface/find"`; on line 191 take `WindowFaultedSource` out of the import from `"../vocabulary/signals.gen"`.
5. Where the deleted `"../window/window.css"` stood add `import { WindowAreas } from "../window/WindowAreas";`.

Settings the move takes with it:

6. `.dependency-cruiser-known-violations.json`: delete the eleven objects whose `"to"` is `web/window/ContextMenu.tsx`, `web/window/Dialogs.tsx`, `web/window/ErrorBoundary.tsx`, `web/window/FirstRun.tsx`, `web/window/Footer.tsx`, `web/window/pages/AssayPage.tsx`, `web/window/pages/RecordsPage.tsx`, `web/window/pages/StudioPage.tsx`, `web/window/PanesView.tsx`, `web/window/TopBar.tsx` and `web/window/window.css`, and add, last in the list:

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/WindowAreas.tsx",
    "unresolvedTo": "../window/WindowAreas",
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

7. `scripts/baselines/entries/window-app.json`: under `"file_size"` add `"substrate-ui/web/app/App.tsx"` with the size `scripts/check_file_size.py` prints, about 2180.

### Content assertions

- `grep -q "export function WindowAreas" web/window/WindowAreas.tsx`
- `sh -c '! grep -nE "onBoundaryError|<ErrorBoundary|<TopBar( |$)|window.css" web/app/App.tsx'` (the type `TopBarActions` stays)
- `python3 -c "import json; known = json.load(open('.dependency-cruiser-known-violations.json')); assert len(known) == 10, len(known)"`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/WindowAreas.tsx web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/WindowAreas.tsx web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent signals`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/window/__tests__/open_view.spec.ts`

No spec mounts `App`.

## observation contract

At the close of the pass: the gates `one_top_bar`, `view_signals`, `split_returns_to_panes`, `transcript_root_kept`, `find_counts_transcript`, `terminal_type`, `editor_view`, `fault_signals`, `page_signals` and `window_trace_characterization`.

## done criteria

`App.render` returns one element, and every area is drawn by `WindowAreas`.

## notes

`App` subscribes to the settings and draws again when they change, so `WindowAreas` and `MetaTranscript` read them at each draw as `render` did. The old style object carried `as React.CSSProperties`, which eslint counted as unneeded (`no-unnecessary-type-assertion`, line 2155); it is left out.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

# Sprint 734 — Studio's canvas in its own file

```yaml
---
id: 734
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Function: the node graph that `StudioPage` draws when its `canvas` tab is lit becomes the component `StudioCanvas` in `web/window/pages/StudioCanvas.tsx`. The page keeps the drag, because the listeners it puts on the window stand for as long as the page does.

## prerequisites

- 733

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/window/pages/StudioPage.tsx` and `web/window/pages/studio_canvas.ts`, as card 733 leaves them
- `web/window/pages/studio_page.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- The elements, styles, texts and their order stay. A press on a card still starts its drag and prevents the default.

## artifact contract

### Files created

`web/window/pages/StudioCanvas.tsx`, whole:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// Studio's node graph: a card for each Producer, the edges and labels of the Triggers and Routes
// that join them, and the slots the Routes fill. Where each stands is
// web/window/pages/studio_canvas.ts.

import * as React from "react";
import {
  canvasGeometry,
  cardPlace,
  type CanvasEdge,
  type CanvasLabel,
  type CanvasSlot,
  type Point,
} from "./studio_canvas";
import type { StudioProducer, StudioState } from "./studio_page";

function Edges({ edges }: { edges: CanvasEdge[] }): React.ReactElement {
  return (
    <svg
      viewBox="0 0 960 420"
      preserveAspectRatio="none"
      style={{
        position: "absolute",
        inset: 0,
        width: 960,
        height: 420,
        pointerEvents: "none",
      }}
    >
      {edges.map((edge, index) => (
        <path
          key={index}
          d={edge.path}
          stroke={edge.stroke}
          strokeWidth="1.5"
          fill="none"
          strokeDasharray={edge.dash}
        />
      ))}
    </svg>
  );
}

function EdgeLabel({ label }: { label: CanvasLabel }): React.ReactElement {
  return (
    <div
      style={{
        position: "absolute",
        left: label.x,
        top: label.y,
        color: label.fill,
        fontSize: 10,
        background: "rgba(26,28,32,.88)",
        borderRadius: 4,
        padding: "1px 6px",
        pointerEvents: "none",
        whiteSpace: "nowrap",
      }}
    >
      {label.text}
    </div>
  );
}

function ProducerCard({
  producer,
  place,
  onGrab,
}: {
  producer: StudioProducer;
  place: Point;
  onGrab: (name: string) => void;
}): React.ReactElement {
  return (
    <div
      onMouseDown={(event) => {
        event.preventDefault();
        onGrab(producer.name);
      }}
      style={{
        position: "absolute",
        left: place.x,
        top: place.y,
        background: "#26292e",
        border: `1px solid ${producer.initial ? "#82a5c8" : "rgba(255,255,255,.12)"}`,
        borderRadius: 8,
        padding: "8px 12px",
        cursor: "grab",
        userSelect: "none",
        minWidth: 110,
        pointerEvents: "auto",
      }}
    >
      <div style={{ color: "#e2e5e9", fontWeight: 600 }}>{producer.name}</div>
      <div style={{ color: "#82a5c8", fontSize: 11 }}>emits {producer.emits || "—"}</div>
      {producer.initial && <div style={{ color: "#62676f", fontSize: 10 }}>▸ initial</div>}
    </div>
  );
}

function RouteSlot({ slot }: { slot: CanvasSlot }): React.ReactElement {
  return (
    <div
      style={{
        position: "absolute",
        left: slot.x,
        top: slot.y,
        background: "rgba(160,143,201,.12)",
        border: "1px dashed #a08fc9",
        borderRadius: 6,
        padding: "5px 9px",
        color: "#a08fc9",
        fontSize: 11,
      }}
    >
      slot: {slot.slot}
    </div>
  );
}

export function StudioCanvas({
  state,
  onGrab,
}: {
  state: StudioState;
  onGrab: (name: string) => void;
}): React.ReactElement {
  const { edges, labels, slots } = canvasGeometry(state);
  return (
    <div style={{ flex: 1, overflow: "auto", padding: "14px 40px 8px" }}>
      <div style={{ fontSize: 11, color: "#62676f", marginBottom: 8 }}>
        node-graph — drag the Producer cards; solid edges are Triggers; dashed edges feed a Route's
        named slot
      </div>
      <div
        style={{
          position: "relative",
          height: 420,
          border: "1px solid rgba(255,255,255,.07)",
          borderRadius: 8,
          background: "#1a1c20",
          overflow: "hidden",
          width: 960,
        }}
      >
        <Edges edges={edges} />
        {labels.map((label, index) => (
          <EdgeLabel key={index} label={label} />
        ))}
        {state.prods.map((producer, index) => (
          <ProducerCard
            key={index}
            producer={producer}
            place={cardPlace(state, producer.name, index)}
            onGrab={onGrab}
          />
        ))}
        {slots.map((slot, index) => (
          <RouteSlot key={index} slot={slot} />
        ))}
      </div>
    </div>
  );
}
```

### Files modified

`web/window/pages/StudioPage.tsx`:

1. The import `import { canvasGeometry, cardPlace } from "./studio_canvas";` becomes `import { StudioCanvas } from "./StudioCanvas";`.
2. Delete the line `const geo = canvasGeometry(st);` in `StudioPage`.
3. The whole block that opens `{st.studioView === "canvas" && (` and closes with its `)}`, after the form's block and before the run bar's `<div`, becomes

```tsx
        {st.studioView === "canvas" && (
          <StudioCanvas
            state={st}
            onGrab={(name) => {
              drag.current = name;
            }}
          />
        )}
```

`scripts/baselines/entries/window-app.json` (a setting the move takes with it): the value of `"substrate-ui/web/window/pages/StudioPage.tsx"` becomes the size `scripts/check_file_size.py` prints, about 516. If the size is 500 or less, the value is `null`.

### Content assertions

- `grep -q "export function StudioCanvas" web/window/pages/StudioCanvas.tsx`
- `sh -c '! grep -nE "<svg|canvasGeometry|onMouseDown" web/window/pages/StudioPage.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/pages/StudioCanvas.tsx web/window/pages/StudioPage.tsx`
- `npx eslint --prune-suppressions web/window/pages/StudioPage.tsx`
- `npx eslint web/window/pages/StudioCanvas.tsx web/window/pages/StudioPage.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`

No spec covers Studio.

## observation contract

At the close of the pass: the gate `studio_page`.

## done criteria

`StudioPage` draws `StudioCanvas` and holds none of its markup.

## notes

The geometry was worked out on every draw of the page, the form's too; it is now worked out when the canvas is drawn. It has no effect but its answer.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gate.
- [x] Two files, one concept.

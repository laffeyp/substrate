# Sprint 733 — where Studio's canvas puts its edges, labels and slots

```yaml
---
id: 733
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Function: `canvasGeometry`, which works out the canvas's edges, labels and slots from Studio's state and draws nothing, leaves `web/window/pages/StudioPage.tsx` for `web/window/pages/studio_canvas.ts` (rule 18: logic apart from what draws it). Each edge, label and slot keeps its numbers and its text.

## prerequisites

- 732 (it makes `scripts/baselines/entries/window-app.json`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/window/pages/StudioPage.tsx`
- `web/window/pages/studio_page.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- For every state the function answers what it answers today: the triggers' edges first, then the routes', a card with no place of its own at `120 + (its index % 3) * 260, 300`.

## artifact contract

### Files created

`web/window/pages/studio_canvas.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// Where Studio's canvas puts its drawings, worked out from the topology being authored: an edge and
// a label for each Trigger and each Route that joins two Producers, and the slot each Route fills.

import type { StudioRoute, StudioState, StudioTrigger } from "./studio_page";

export interface Point {
  x: number;
  y: number;
}
export interface CanvasEdge {
  path: string;
  stroke: string;
  dash: string;
}
export interface CanvasLabel extends Point {
  fill: string;
  text: string;
}
export interface CanvasSlot extends Point {
  slot: string;
}
interface Link {
  edge: CanvasEdge;
  label: CanvasLabel;
}

const TRIGGER_STROKE = "#62676f";
const ROUTE_STROKE = "#a08fc9";

export function cardPlace(state: StudioState, name: string, index: number): Point {
  return state.cardPos[name] || { x: 120 + (index % 3) * 260, y: 300 };
}

function producerPlace(state: StudioState, name: string): Point {
  const index = state.prods.findIndex((producer) => producer.name === name);
  return cardPlace(state, name, Math.max(index, 0));
}

function producerOf(state: StudioState, kind: string): string | null {
  const producer = state.prods.find((candidate) =>
    candidate.emits
      .split(",")
      .map((emitted) => emitted.trim())
      .includes(kind),
  );
  return producer ? producer.name : null;
}

const hasProducer = (state: StudioState, name: string): boolean =>
  state.prods.some((producer) => producer.name === name);

const targetOf = (route: StudioRoute): string => route.slot.split(".")[0];

function triggerLink(state: StudioState, trigger: StudioTrigger): Link | null {
  const view = state.sviews.find((candidate) => candidate.name === trigger.view);
  const counted = view ? /of\s+(\w+)/.exec(view.def) : null;
  const source = counted ? producerOf(state, counted[1]) : null;
  if (!source || !hasProducer(state, trigger.starts)) return null;
  const from = producerPlace(state, source);
  const to = producerPlace(state, trigger.starts);
  const fromY = from.y + 26;
  const toY = to.y + 26;
  return {
    edge: {
      path: `M ${from.x + 140} ${fromY} C ${from.x + 210} ${fromY} ${to.x - 70} ${toY} ${to.x} ${toY}`,
      stroke: TRIGGER_STROKE,
      dash: "",
    },
    label: {
      x: (from.x + to.x) / 2 - 55,
      y: (from.y + to.y) / 2 + 16,
      fill: "#c9a0b8",
      text: `${trigger.id} · ${trigger.view} ≥ ${trigger.n}`,
    },
  };
}

function routeLink(state: StudioState, route: StudioRoute): Link | null {
  const source = producerOf(state, route.kind);
  const target = targetOf(route);
  if (!source || !hasProducer(state, target)) return null;
  const from = producerPlace(state, source);
  const to = producerPlace(state, target);
  const start = `${from.x + 140} ${from.y + 10}`;
  const bends = `${from.x + 240} ${from.y - 40} ${to.x - 60} ${to.y - 30}`;
  return {
    edge: {
      path: `M ${start} C ${bends} ${to.x + 150} ${to.y + 4}`,
      stroke: ROUTE_STROKE,
      dash: "4 3",
    },
    label: {
      x: (from.x + to.x) / 2 - 55,
      y: Math.max(6, Math.min(from.y, to.y) - 42),
      fill: ROUTE_STROKE,
      text: `${route.id} · ${route.kind} → ${route.slot}`,
    },
  };
}

function routeSlot(state: StudioState, route: StudioRoute): CanvasSlot | null {
  const target = targetOf(route);
  if (!hasProducer(state, target)) return null;
  const place = producerPlace(state, target);
  return { slot: route.slot.split(".")[1] || route.slot, x: place.x + 150, y: place.y - 2 };
}

export function canvasGeometry(state: StudioState): {
  edges: CanvasEdge[];
  labels: CanvasLabel[];
  slots: CanvasSlot[];
} {
  const links = [
    ...state.trigs.map((trigger) => triggerLink(state, trigger)),
    ...state.sroutes.map((route) => routeLink(state, route)),
  ].filter((link) => link !== null);
  return {
    edges: links.map((link) => link.edge),
    labels: links.map((link) => link.label),
    slots: state.sroutes
      .map((route) => routeSlot(state, route))
      .filter((slot) => slot !== null),
  };
}
```

### Files modified

`web/window/pages/StudioPage.tsx` (line numbers at `d2914853`):

1. Delete lines 67–169: the types `Edge` and `Label` and the function `canvasGeometry`.
2. Before the import from `"./studio_page"` add `import { canvasGeometry, cardPlace } from "./studio_canvas";`.
3. In the canvas, line 544, `d={ed.d}` becomes `d={ed.path}`.
4. Line 572, `const pos = st.cardPos[p.name] || { x: 120 + (i % 3) * 260, y: 300 };` becomes `const pos = cardPlace(st, p.name, i);`.

`scripts/baselines/entries/window-app.json` (a setting the move takes with it): under `"file_size"` add `"substrate-ui/web/window/pages/StudioPage.tsx"` with the size `scripts/check_file_size.py` prints for it, about 617.

### Content assertions

- `grep -q "export function canvasGeometry" web/window/pages/studio_canvas.ts`
- `sh -c '! grep -nE "function canvasGeometry|srcOfKind|posOf" web/window/pages/StudioPage.tsx'`
- `sh -c '! grep -nE "react|document|window\." web/window/pages/studio_canvas.ts'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/pages/studio_canvas.ts web/window/pages/StudioPage.tsx`
- `npx eslint --prune-suppressions web/window/pages/StudioPage.tsx`
- `npx eslint web/window/pages/studio_canvas.ts web/window/pages/StudioPage.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`

No spec covers Studio.

## observation contract

At the close of the pass: the gate `studio_page`.

## done criteria

Studio's page draws the geometry that `studio_canvas.ts` works out, and no arithmetic of an edge is left in the page.

## notes

The old code wrapped `emits`, `def` and `slot` in `String(...)`; `StudioProducer`, `StudioView` and `StudioRoute` type all three as strings, and only `updItem` writes them, from an input's text. `studio_canvas.ts` is to `StudioCanvas.tsx` (card 734) what `studio_page.ts` is to `StudioPage.tsx`.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gate.
- [x] Two files, one concept.

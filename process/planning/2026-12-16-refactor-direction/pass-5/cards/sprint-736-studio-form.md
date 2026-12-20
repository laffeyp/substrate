# Sprint 736 — Studio's form in its own file

```yaml
---
id: 736
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Function: what `StudioPage` draws when its `form` tab is lit becomes the component `StudioForm` in `web/window/pages/StudioForm.tsx`, one component for each list of parts and one for the TerminationPolicy. `StudioPage.tsx` falls to under 500 lines: the page's header, its tabs, its drag and its run bar.

## prerequisites

- 735

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/window/pages/StudioPage.tsx` and `web/window/pages/StudioInput.tsx`, as card 735 leaves them
- `web/window/pages/studio_page.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- The elements, styles, texts and their order stay, and each control writes the field it writes today.

## artifact contract

### Files created

`web/window/pages/StudioForm.tsx`, whole:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// Studio's form: the topology's name, its Producers, Views, Triggers and Routes as lists to add to
// and take from, and its TerminationPolicy.

import * as React from "react";
import { StudioInput } from "./StudioInput";
import { rmItem, studio, updItem, type StudioState } from "./studio_page";

const heading: React.CSSProperties = {
  fontSize: 10,
  letterSpacing: ".12em",
  color: "#62676f",
  margin: "16px 0 6px",
};
const row: React.CSSProperties = { display: "flex", gap: 8, alignItems: "center", marginBottom: 6 };
const wrappingRow: React.CSSProperties = { ...row, flexWrap: "wrap" };
const note: React.CSSProperties = { fontSize: 11, color: "#62676f" };
const spacedNote: React.CSSProperties = { ...note, marginTop: 5 };
const quiet: React.CSSProperties = { color: "#62676f" };

const TERMINATION_KINDS = [
  "quiescence_with_watchdog",
  "all_completed",
  "threshold_count",
  "cancel_all_others",
  "any_of",
  "all_of",
];

interface SectionProps {
  state: StudioState;
}

function ListHeading({
  title,
  adds,
  onAdd,
}: {
  title: string;
  adds: string;
  onAdd: () => void;
}): React.ReactElement {
  return (
    <div style={heading}>
      {title}{" "}
      <span
        onClick={onAdd}
        style={{
          color: "#82a5c8",
          border: "1px solid rgba(255,255,255,.09)",
          borderRadius: 4,
          padding: "0 7px",
          letterSpacing: 0,
          cursor: "pointer",
        }}
      >
        + {adds}
      </span>
    </div>
  );
}

function RemoveButton({ onRemove }: { onRemove: () => void }): React.ReactElement {
  return (
    <span
      onClick={onRemove}
      style={{
        color: "#62676f",
        border: "1px solid rgba(255,255,255,.09)",
        borderRadius: 4,
        padding: "0 7px",
        cursor: "pointer",
      }}
    >
      ✕
    </span>
  );
}

function InitialToggle({
  isInitial,
  onToggle,
}: {
  isInitial: boolean;
  onToggle: () => void;
}): React.ReactElement {
  return (
    <span
      onClick={onToggle}
      style={{
        cursor: "pointer",
        color: "#9aa0a8",
        fontSize: 11,
        display: "flex",
        gap: 5,
        alignItems: "center",
      }}
    >
      <span
        style={{
          width: 11,
          height: 11,
          border: `1px solid ${isInitial ? "#82a5c8" : "#4a4e55"}`,
          borderRadius: 2,
          background: isInitial ? "#82a5c8" : "transparent",
          display: "inline-block",
        }}
      />
      initial
    </span>
  );
}

function ProducersSection({ state }: SectionProps): React.ReactElement {
  const addProducer = () =>
    studio.set({
      prods: [
        ...state.prods,
        { name: "producer_" + (state.prods.length + 1), initial: false, emits: "" },
      ],
    });
  const toggleInitial = (index: number) =>
    studio.set({
      prods: state.prods.map((producer, at) =>
        at === index ? { ...producer, initial: !producer.initial } : producer,
      ),
    });
  return (
    <>
      <ListHeading title="PRODUCERS" adds="producer" onAdd={addProducer} />
      {state.prods.map((producer, index) => (
        <div key={index} style={row}>
          <StudioInput
            value={producer.name}
            onChange={(name) => updItem("prods", index, "name", name)}
            style={{ width: 130 }}
          />
          <InitialToggle isInitial={producer.initial} onToggle={() => toggleInitial(index)} />
          <span style={quiet}>emits</span>
          <StudioInput
            value={producer.emits}
            onChange={(emits) => updItem("prods", index, "emits", emits)}
            style={{ minWidth: 180, color: "#9aa0a8" }}
          />
          <RemoveButton onRemove={() => rmItem("prods", index)} />
        </div>
      ))}
      <div style={note}>
        a Producer brings a computation; "initial" Producers run on the run's opening cohort. emits
        = comma-separated event kinds.
      </div>
    </>
  );
}

function ViewsSection({ state }: SectionProps): React.ReactElement {
  const addView = () =>
    studio.set({
      sviews: [
        ...state.sviews,
        { name: "view_" + (state.sviews.length + 1), def: "KindCount(of )" },
      ],
    });
  return (
    <>
      <ListHeading title="VIEWS" adds="view" onAdd={addView} />
      {state.sviews.map((view, index) => (
        <div key={index} style={row}>
          <StudioInput
            value={view.name}
            onChange={(name) => updItem("sviews", index, "name", name)}
            style={{ width: 130, color: "#88b0d0" }}
          />
          <span style={quiet}>=</span>
          <StudioInput
            value={view.def}
            onChange={(definition) => updItem("sviews", index, "def", definition)}
            style={{ minWidth: 210, color: "#9aa0a8" }}
          />
          <RemoveButton onRemove={() => rmItem("sviews", index)} />
        </div>
      ))}
      <div style={spacedNote}>
        a View is a running projection of the Bus a Predicate reads. KindCount(of) counts a kind;
        KindBuffer(of) buffers it.
      </div>
    </>
  );
}

function TriggersSection({ state }: SectionProps): React.ReactElement {
  const addTrigger = () =>
    studio.set({
      trigs: [
        ...state.trigs,
        { id: "trigger_" + (state.trigs.length + 1), view: "", op: "≥", n: "1", starts: "" },
      ],
    });
  return (
    <>
      <ListHeading title="TRIGGERS" adds="trigger" onAdd={addTrigger} />
      {state.trigs.map((trigger, index) => (
        <div key={index} style={wrappingRow}>
          <StudioInput
            value={trigger.id}
            onChange={(id) => updItem("trigs", index, "id", id)}
            style={{ width: 130, color: "#c9a0b8" }}
          />
          <span style={quiet}>when</span>
          <StudioInput
            value={trigger.view}
            onChange={(view) => updItem("trigs", index, "view", view)}
            style={{ width: 130, color: "#88b0d0" }}
          />
          <span style={{ color: "#9aa0a8" }}>≥</span>
          <StudioInput
            value={trigger.n}
            onChange={(count) => updItem("trigs", index, "n", count)}
            style={{ width: 44 }}
          />
          <span style={quiet}>→ starts</span>
          <StudioInput
            value={trigger.starts}
            onChange={(starts) => updItem("trigs", index, "starts", starts)}
            style={{ width: 120 }}
          />
          <RemoveButton onRemove={() => rmItem("trigs", index)} />
        </div>
      ))}
      <div style={spacedNote}>
        a Trigger starts a Producer when its Predicate over a View matures. predicate: View
        &lt;op&gt; n — leave the View blank for always.
      </div>
    </>
  );
}

function RoutesSection({ state }: SectionProps): React.ReactElement {
  const addRoute = () =>
    studio.set({
      sroutes: [
        ...state.sroutes,
        { id: "route_" + (state.sroutes.length + 1), kind: "", slot: "" },
      ],
    });
  return (
    <>
      <ListHeading title="ROUTES" adds="route" onAdd={addRoute} />
      {state.sroutes.map((route, index) => (
        <div key={index} style={wrappingRow}>
          <StudioInput
            value={route.id}
            onChange={(id) => updItem("sroutes", index, "id", id)}
            style={{ width: 130, color: "#a08fc9" }}
          />
          <span style={quiet}>stages</span>
          <StudioInput
            value={route.kind}
            onChange={(kind) => updItem("sroutes", index, "kind", kind)}
            style={{ width: 110, color: "#9aa0a8" }}
          />
          <span style={quiet}>→ slot</span>
          <StudioInput
            value={route.slot}
            onChange={(slot) => updItem("sroutes", index, "slot", slot)}
            style={{ width: 140, color: "#a08fc9" }}
          />
          <RemoveButton onRemove={() => rmItem("sroutes", index)} />
        </div>
      ))}
      <div style={spacedNote}>
        a Route stages an event of a kind into a future Producer's named input slot — carrying data
        into instances the Trigger will create.
      </div>
    </>
  );
}

function TerminationSection({ state }: SectionProps): React.ReactElement {
  return (
    <>
      <div style={heading}>TERMINATION POLICY</div>
      <div style={{ display: "flex", gap: 6, flexWrap: "wrap", alignItems: "center" }}>
        {TERMINATION_KINDS.map((kind) => (
          <span
            key={kind}
            onClick={() => studio.set({ termKind: kind })}
            style={{
              cursor: "pointer",
              padding: "3px 10px",
              borderRadius: 4,
              fontSize: 11.5,
              color: state.termKind === kind ? "#a08fc9" : "#62676f",
              background: state.termKind === kind ? "#2e3138" : "transparent",
            }}
          >
            {kind}
          </span>
        ))}
      </div>
      {state.termKind === "threshold_count" && (
        <div style={{ display: "flex", gap: 8, alignItems: "center", marginTop: 8 }}>
          <span style={quiet}>kind</span>
          <StudioInput
            value={state.termOf}
            onChange={(termOf) => studio.set({ termOf })}
            style={{ width: 120 }}
          />
          <span style={quiet}>n</span>
          <StudioInput
            value={state.termN}
            onChange={(termN) => studio.set({ termN })}
            style={{ width: 44 }}
          />
          <span style={{ color: "#62676f", fontSize: 11 }}>
            · any_of / all_of compose member policies
          </span>
        </div>
      )}
    </>
  );
}

export function StudioForm({ state }: SectionProps): React.ReactElement {
  return (
    <div style={{ flex: 1, overflow: "auto", padding: "14px 40px 8px" }}>
      <div style={{ maxWidth: 880, fontSize: 12 }}>
        <div style={{ ...heading, margin: "8px 0 6px" }}>TOPOLOGY NAME</div>
        <StudioInput
          value={state.topoName}
          onChange={(topoName) => studio.set({ topoName })}
          style={{ minWidth: 240 }}
        />
        <ProducersSection state={state} />
        <ViewsSection state={state} />
        <TriggersSection state={state} />
        <RoutesSection state={state} />
        <TerminationSection state={state} />
      </div>
    </div>
  );
}
```

### Files modified

`web/window/pages/StudioPage.tsx`:

1. The whole block that opens `{st.studioView === "form" && (` and closes with its `)}`, before the canvas's block, becomes `{st.studioView === "form" && <StudioForm state={st} />}`.
2. Delete the constants `input`, `heading`, `add`, `rm`, `row`, `note` and `TERM_KINDS`. `set` stays.
3. After the import of `StudioCanvas` add `import { StudioForm } from "./StudioForm";`.
4. The import from `"./studio_page"` becomes `import { doBuild, doValidate, dragCard, studio, type StudioState } from "./studio_page";`.
5. The description at the top, lines 3–8, becomes

```tsx
// Studio, the page a topology is to be authored on: its header, the form or the canvas, and the run
// bar under them. The page is inert: everything under the header is dimmed and takes no pointer. Its
// state and actions are web/window/pages/studio_page.ts.
```

Settings the move takes with it, in `scripts/baselines/entries/window-app.json`: under `"file_size"`, `"substrate-ui/web/window/pages/StudioPage.tsx"` becomes `null`; under `"names"` add `"substrate-ui/web/window/pages/StudioPage.tsx": 1`.

### Content assertions

- `grep -q "export function StudioForm" web/window/pages/StudioForm.tsx`
- `sh -c '! grep -nE "TERMINATION POLICY|TERM_KINDS|updItem|<input" web/window/pages/StudioPage.tsx'`
- `sh -c 'test $(wc -l < web/window/pages/StudioPage.tsx) -lt 500'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/pages/StudioForm.tsx web/window/pages/StudioPage.tsx`
- `npx eslint --prune-suppressions web/window/pages/StudioPage.tsx`
- `npx eslint web/window/pages/StudioForm.tsx web/window/pages/StudioPage.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`

No spec covers Studio.

## observation contract

At the close of the pass: the gate `studio_page`.

## done criteria

`StudioPage.tsx` is under 500 lines and draws `StudioForm`, `StudioCanvas` and its run bar.

## notes

Existing parts used (rule 12): `studio`, `updItem` and `rmItem` of `studio_page.ts`, and `StudioInput`. The two findings of `unbound-method` that stay in `eslint-suppressions.json` for `StudioPage.tsx` are the arguments of its `useSyncExternalStore`.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gate.
- [x] Two files, one concept.

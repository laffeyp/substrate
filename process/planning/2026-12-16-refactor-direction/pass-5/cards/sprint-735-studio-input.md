# Sprint 735 — Studio's text box

```yaml
---
id: 735
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Function: the text box that Studio's form and its run bar both draw becomes the component `StudioInput` in `web/window/pages/StudioInput.tsx`. This card moves the run bar's two boxes, `seed` and `model`, onto it; card 736 moves the form's.

## prerequisites

- 734

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/window/pages/StudioPage.tsx`, as card 734 leaves it

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the file above

### Invariants

- Each box keeps its value, its width and its look.

## artifact contract

### Files created

`web/window/pages/StudioInput.tsx`, whole:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The text box Studio's form and its run bar are filled in with.

import * as React from "react";

const box: React.CSSProperties = {
  background: "#1a1c20",
  border: "1px solid rgba(255,255,255,.07)",
  borderRadius: 5,
  padding: "5px 11px",
  color: "#e2e5e9",
  fontFamily: "inherit",
  fontSize: 12,
  outline: "none",
};

export function StudioInput({
  value,
  style,
  onChange,
}: {
  value: string;
  style: React.CSSProperties;
  onChange: (value: string) => void;
}): React.ReactElement {
  return (
    <input
      value={value}
      onChange={(event) => onChange(event.target.value)}
      style={{ ...box, ...style }}
    />
  );
}
```

### Files modified

`web/window/pages/StudioPage.tsx`:

1. After the import of `StudioCanvas` add `import { StudioInput } from "./StudioInput";`.
2. In the run bar, after the text `seed`,

```tsx
          <input
            value={st.seed}
            onChange={(ev) => set({ seed: ev.target.value })}
            style={{ ...input, width: 44 }}
          />
```

becomes

```tsx
          <StudioInput value={st.seed} onChange={(seed) => set({ seed })} style={{ width: 44 }} />
```

3. After the text `model`,

```tsx
          <input
            value={st.model}
            onChange={(ev) => set({ model: ev.target.value })}
            style={{ ...input, width: 100 }}
          />
```

becomes

```tsx
          <StudioInput value={st.model} onChange={(model) => set({ model })} style={{ width: 100 }} />
```

The constant `input` stays for the form until card 736.

### Content assertions

- `grep -q "export function StudioInput" web/window/pages/StudioInput.tsx`
- `sh -c 'test $(grep -c "<StudioInput" web/window/pages/StudioPage.tsx) -eq 2'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/pages/StudioInput.tsx web/window/pages/StudioPage.tsx`
- `npx eslint --prune-suppressions web/window/pages/StudioPage.tsx`
- `npx eslint web/window/pages/StudioInput.tsx web/window/pages/StudioPage.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`

No spec covers Studio. If `check_file_size.py` says `StudioPage.tsx` is no longer over 500, its value in `scripts/baselines/entries/window-app.json` becomes `null`.

## observation contract

At the close of the pass: the gate `studio_page`.

## done criteria

The run bar's two boxes are `StudioInput`.

## notes

none

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gate.
- [x] Two files, one concept.

# Sprint 747 — the choices of the picker's control lines

```yaml
---
id: 747
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Move: the choices the picker offers on its GUIDANCE, LENGTH and TONE lines, with where the last two start, leave `web/app/App.tsx` for `web/window/run_initials/control_lines.ts`. The picker's actions, its keys and its drawing read them, and each of the three leaves `App` in a card of its own.

## prerequisites

- 746

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/app/App.tsx`, as card 746 leaves it
- `web/surface/control_notes.ts`, `web/vocabulary/controls.gen.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- The choices, their order, their labels and their notes stay.

## artifact contract

### Files created

`web/window/run_initials/control_lines.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The choices on the pane picker's GUIDANCE, LENGTH and TONE lines, each with its note, and the place
// on the LENGTH and TONE lines where the light starts.

import {
  GUIDANCE_AUTO_META,
  GUIDANCE_META,
  LENGTH_META,
  TONE_META,
} from "../../surface/control_notes";
import {
  GUIDANCE_LEVEL_BUNDLES,
  LENGTH_DEFAULT,
  LengthPosition,
  TONE_DEFAULT,
  TonePosition,
} from "../../vocabulary/controls.gen";

export interface ChoiceOption {
  label: string;
  meta: string;
}
export interface GuidanceOption extends ChoiceOption {
  level: string | null;
  bundle: string | null;
}
export interface ValueOption extends ChoiceOption {
  value: string;
}
export type SelKey = "guidanceSel" | "lengthSel" | "toneSel";

export const GUIDANCE_OPTIONS: GuidanceOption[] = [
  { level: null, bundle: null, label: "auto", meta: GUIDANCE_AUTO_META },
  ...Object.entries(GUIDANCE_LEVEL_BUNDLES).map(([level, bundle]) => ({
    level,
    bundle,
    label: level,
    meta: GUIDANCE_META[level] || "",
  })),
];
export const LENGTH_OPTIONS: ValueOption[] = Object.values(LengthPosition).map((value) => ({
  value,
  label: value,
  meta: LENGTH_META[value] || "",
}));
export const TONE_OPTIONS: ValueOption[] = Object.values(TonePosition).map((value) => ({
  value,
  label: value,
  meta: TONE_META[value] || "",
}));

const placeOf = (options: ValueOption[], value: string): number =>
  options.findIndex((option) => option.value === value);

export const LENGTH_DEFAULT_AT = placeOf(LENGTH_OPTIONS, LENGTH_DEFAULT);
export const TONE_DEFAULT_AT = placeOf(TONE_OPTIONS, TONE_DEFAULT);
```

### Files modified

`web/app/App.tsx`:

1. Delete the interfaces `ChoiceOption`, `GuidanceOption` and `ValueOption`, the constants `GUIDANCE_OPTIONS`, `LENGTH_OPTIONS`, `TONE_OPTIONS`, `LENGTH_DEFAULT_AT` and `TONE_DEFAULT_AT`, and the type `SelKey`.
2. Delete the import from `"../vocabulary/controls.gen"`, whole, and the import from `"../surface/control_notes"`, whole.
3. Before the import from `"../window/run_initials/workspace_rows"` add

```tsx
import {
  GUIDANCE_OPTIONS,
  LENGTH_DEFAULT_AT,
  LENGTH_OPTIONS,
  TONE_DEFAULT_AT,
  TONE_OPTIONS,
  type ChoiceOption,
  type GuidanceOption,
  type SelKey,
  type ValueOption,
} from "../window/run_initials/control_lines";
```

Settings the move takes with it:

4. `.dependency-cruiser-known-violations.json`: add, last in the list (card 754 takes it away):

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/run_initials/control_lines.ts",
    "unresolvedTo": "../window/run_initials/control_lines",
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

5. `scripts/baselines/entries/window-app.json`: if `scripts/check_file_size.py` says the value of `"substrate-ui/web/app/App.tsx"` is too high, it becomes the size it prints, about 1610.

### Content assertions

- `grep -q "export const GUIDANCE_OPTIONS" web/window/run_initials/control_lines.ts`
- `sh -c '! grep -nE "GUIDANCE_LEVEL_BUNDLES|const (LENGTH|TONE|GUIDANCE)_|control_notes" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/run_initials/control_lines.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/run_initials/control_lines.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`

No spec covers the choices.

## observation contract

At the close of the pass: the gates `length_tone_rows` and `choose_folder_starts_session`.

## done criteria

The choices are declared once, beside the picker's rows.

## notes

"Control lines" is the name `workspace_rows.ts` already gives the three.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

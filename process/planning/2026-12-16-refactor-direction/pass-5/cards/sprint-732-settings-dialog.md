# Sprint 732 — the settings dialog in its own file

```yaml
---
id: 732
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Function: `SettingsDialog` leaves `web/window/Dialogs.tsx` for `web/window/SettingsDialog.tsx`, one component for each of its four sections. The row of choices the old file wrote out nine times is one component, and so is the slider it wrote out three times. `Dialogs.tsx` falls to under 500 lines.

## prerequisites

- 731

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/window/Dialogs.tsx` and `web/window/DialogFrame.tsx`, as card 731 leaves them
- `web/surface/viewer_settings.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- Every element keeps its place, its `data-*` attributes, its style values and its text. The theme row still carries no `data-*` attribute.

## artifact contract

### Files created

`web/window/SettingsDialog.tsx`, whole:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The settings dialog: appearance, the terminal's type, the reveal of a reply, and the editor. Each
// control writes the viewer's settings (web/surface/viewer_settings.ts) as it is used.

import * as React from "react";
import { useSyncExternalStore } from "react";
import { cancelButton, cancelDialog, DialogFrame } from "./DialogFrame";
import {
  BINDINGS,
  denseTerminalType,
  fontSize,
  pickBinding,
  pickLook,
  pickRevealPolicy,
  pickRevealUnit,
  pickScheme,
  pickSelectionMatches,
  pickTheme,
  pickToolView,
  resetTerminalType,
  REVEAL_OFFSET_CAP_MAX,
  REVEAL_POLICIES,
  REVEAL_RATE_MAX,
  REVEAL_UNITS,
  setRevealOffsetCap,
  setRevealRate,
  setRevealRateThinking,
  setTerminalType,
  settings,
  stepFont,
  THEMES,
  type SettingsState,
} from "../surface/viewer_settings";
import { LOOKS, SCHEMES } from "../surface/appearance/look";
import { TERM_ALIGNS, TERM_SLIDERS } from "../surface/appearance/terminal_typography";
import { TOOL_VIEWS } from "../display_settings/tool_view";

const label: React.CSSProperties = { color: "#62676f", width: 130 };
const stepper: React.CSSProperties = {
  cursor: "pointer",
  color: "#9aa0a8",
  border: "1px solid rgba(255,255,255,.09)",
  borderRadius: 4,
  padding: "0 9px",
};
const keycap: React.CSSProperties = {
  marginLeft: "auto",
  color: "#9aa0a8",
  background: "#1a1c20",
  border: "1px solid rgba(255,255,255,.08)",
  borderRadius: 4,
  padding: "0 7px",
};
const sectionHead: React.CSSProperties = {
  fontSize: 9,
  letterSpacing: ".14em",
  color: "#4a4e55",
  marginBottom: -6,
};
const choiceGroup: React.CSSProperties = {
  display: "flex",
  border: "1px solid rgba(255,255,255,.09)",
  borderRadius: 5,
  overflow: "hidden",
};

const WINDOW_KEYS: readonly [string, string][] = [
  ["meta / panes", "⌘M"],
  ["split right / down", "⌘D · ⌘⇧D"],
  ["all tool output, open or closed", "⌘E"],
  ["find in focused lens", "⌘F"],
  ["full-line divider drag", "⌥ drag"],
];
const MATCH_CHOICES = ["on", "off"] as const;

function SectionHead({ section, title }: { section: string; title: string }): React.ReactElement {
  return (
    <div data-settings-section={section} style={sectionHead}>
      {title}
    </div>
  );
}

function SettingRow({
  name,
  children,
}: {
  name: string;
  children: React.ReactNode;
}): React.ReactElement {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
      <span style={label}>{name}</span>
      {children}
    </div>
  );
}

function ChoiceRow<T extends string>({
  name,
  options,
  chosen,
  attribute,
  onPick,
}: {
  name: string;
  options: readonly T[];
  chosen: T | null;
  attribute?: string;
  onPick: (option: T) => void;
}): React.ReactElement {
  return (
    <SettingRow name={name}>
      <span style={choiceGroup}>
        {options.map((option) => {
          const isLit = option === chosen;
          const marks = attribute ? { [attribute]: option, "data-lit": isLit ? "1" : "0" } : {};
          return (
            <span
              key={option}
              {...marks}
              onClick={() => onPick(option)}
              style={{
                padding: "3px 12px",
                cursor: "pointer",
                color: isLit ? "#e2e5e9" : "#62676f",
                background: isLit ? "#2e3138" : "transparent",
              }}
            >
              {option}
            </span>
          );
        })}
      </span>
    </SettingRow>
  );
}

interface SliderProps {
  name: string;
  family: "term" | "reveal";
  control: string;
  range: { min: number; max: number; step: number };
  value: number;
  text: string;
  isSet: boolean;
  textWidth: number;
  onChange: (value: number) => void;
}

function SliderRow(props: SliderProps): React.ReactElement {
  const { family, control, range } = props;
  return (
    <SettingRow name={props.name}>
      <input
        type="range"
        {...{ [`data-${family}-control`]: control }}
        min={range.min}
        max={range.max}
        step={range.step}
        value={props.value}
        onChange={(event) => props.onChange(Number(event.target.value))}
        style={{ width: 170, accentColor: "#82a5c8" }}
      />
      <span
        {...{ [`data-${family}-value`]: control }}
        style={{
          color: props.isSet ? "#e2e5e9" : "#4a4e55",
          minWidth: props.textWidth,
          fontSize: 11,
        }}
      >
        {props.text}
      </span>
    </SettingRow>
  );
}

function RevealRateRow({
  name,
  control,
  rate,
  unit,
  onChange,
}: {
  name: string;
  control: string;
  rate: number;
  unit: string;
  onChange: (rate: number) => void;
}): React.ReactElement {
  return (
    <SliderRow
      name={name}
      family="reveal"
      control={control}
      range={{ min: 0, max: REVEAL_RATE_MAX, step: 1 }}
      value={rate}
      text={rate === 0 ? "instant" : `${rate} ${unit}s / sec`}
      isSet={rate !== 0}
      textWidth={90}
      onChange={onChange}
    />
  );
}

function AppearanceSection({
  state,
  defaultFontSize,
}: {
  state: SettingsState;
  defaultFontSize: number;
}): React.ReactElement {
  return (
    <>
      <SectionHead section="appearance" title="APPEARANCE" />
      <ChoiceRow name="appearance" options={THEMES} chosen={state.theme} onPick={pickTheme} />
      <ChoiceRow
        name="look"
        options={LOOKS}
        chosen={state.look}
        attribute="data-setting-look"
        onPick={pickLook}
      />
      <ChoiceRow
        name="code colours"
        options={SCHEMES}
        chosen={state.scheme}
        attribute="data-setting-scheme"
        onPick={pickScheme}
      />
      <ChoiceRow
        name="tool output"
        options={TOOL_VIEWS}
        chosen={state.toolView}
        attribute="data-setting-tool-view"
        onPick={pickToolView}
      />
      {state.settingsNote ? (
        <div style={{ color: "#62676f", fontSize: 11, margin: "-8px 0 0 144px" }}>
          {state.settingsNote}
        </div>
      ) : null}
      <SettingRow name="type size">
        <span onClick={() => stepFont(-1, defaultFontSize)} style={stepper}>
          −
        </span>
        <span style={{ color: "#e2e5e9" }}>{fontSize(defaultFontSize) + "px"}</span>
        <span onClick={() => stepFont(1, defaultFontSize)} style={stepper}>
          +
        </span>
      </SettingRow>
    </>
  );
}

function TerminalTypeSection({ state }: { state: SettingsState }): React.ReactElement {
  return (
    <>
      <SectionHead section="terminal-type" title="TERMINAL TYPE" />
      {TERM_SLIDERS.map((slider) => {
        const value = state.terminalType[slider.key];
        return (
          <SliderRow
            key={slider.key}
            name={slider.label}
            family="term"
            control={slider.key}
            range={slider}
            value={value ?? slider.display}
            text={value == null ? "default" : String(value)}
            isSet={value != null}
            textWidth={54}
            onChange={(next) => setTerminalType({ [slider.key]: next })}
          />
        );
      })}
      <ChoiceRow
        name="alignment"
        options={TERM_ALIGNS}
        chosen={state.terminalType.align}
        attribute="data-term-align"
        onPick={(align) => setTerminalType({ align })}
      />
      <SettingRow name="presets">
        <span
          data-term-preset="dense"
          onClick={denseTerminalType}
          style={{ ...stepper, padding: "2px 12px" }}
        >
          dense
        </span>
        <span
          data-term-reset
          onClick={resetTerminalType}
          style={{ ...stepper, padding: "2px 12px" }}
        >
          reset to default
        </span>
      </SettingRow>
    </>
  );
}

function RevealSection({ state }: { state: SettingsState }): React.ReactElement {
  return (
    <>
      <SectionHead section="reveal" title="REVEAL" />
      <ChoiceRow
        name="display policy"
        options={REVEAL_POLICIES}
        chosen={state.revealPolicy}
        attribute="data-setting-reveal-policy"
        onPick={pickRevealPolicy}
      />
      {state.revealPolicy === "offset" ? (
        <SliderRow
          name="offset cap"
          family="reveal"
          control="offset-cap"
          range={{ min: 1, max: REVEAL_OFFSET_CAP_MAX, step: 1 }}
          value={state.revealOffsetCap}
          text={`${state.revealOffsetCap} chars`}
          isSet
          textWidth={90}
          onChange={setRevealOffsetCap}
        />
      ) : null}
      <RevealRateRow
        name="reply rate"
        control="reply"
        rate={state.revealRate}
        unit={state.revealUnit}
        onChange={setRevealRate}
      />
      <RevealRateRow
        name="reasoning rate"
        control="reasoning"
        rate={state.revealRateThinking}
        unit={state.revealUnit}
        onChange={setRevealRateThinking}
      />
      <ChoiceRow
        name="step unit"
        options={REVEAL_UNITS}
        chosen={state.revealUnit}
        attribute="data-setting-reveal-unit"
        onPick={pickRevealUnit}
      />
    </>
  );
}

function EditorSection({ state }: { state: SettingsState }): React.ReactElement {
  return (
    <>
      <SectionHead section="editor" title="EDITOR" />
      <ChoiceRow
        name="editor keys"
        options={BINDINGS}
        chosen={state.binding}
        attribute="data-setting-binding"
        onPick={pickBinding}
      />
      <ChoiceRow
        name="match highlight"
        options={MATCH_CHOICES}
        chosen={state.selectionMatches ? "on" : "off"}
        attribute="data-setting-matches"
        onPick={(choice) => pickSelectionMatches(choice === "on")}
      />
    </>
  );
}

function WindowKeysRow(): React.ReactElement {
  return (
    <div style={{ display: "flex", alignItems: "flex-start", gap: 14 }}>
      <span style={{ ...label, paddingTop: 2 }}>bindings</span>
      <div style={{ display: "flex", flexDirection: "column", gap: 5, flex: 1, fontSize: 11.5 }}>
        {WINDOW_KEYS.map(([what, keys]) => (
          <div key={what} style={{ display: "flex" }}>
            <span style={{ color: "#b9bec5" }}>{what}</span>
            <span style={keycap}>{keys}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function SettingsDialog({
  defaultFontSize,
}: {
  defaultFontSize: number;
}): React.ReactElement {
  const state = useSyncExternalStore(
    settings.subscribe,
    settings.getSnapshot,
    settings.getSnapshot,
  );
  return (
    <DialogFrame style={{ gap: 14, fontSize: 12, maxHeight: "85vh", overflowY: "auto" }}>
      <div style={{ fontSize: 9.5, letterSpacing: ".14em", color: "#62676f" }}>SETTINGS · ⌘,</div>
      <AppearanceSection state={state} defaultFontSize={defaultFontSize} />
      <TerminalTypeSection state={state} />
      <RevealSection state={state} />
      <EditorSection state={state} />
      <WindowKeysRow />
      <div style={{ display: "flex", justifyContent: "flex-end" }}>
        <span onClick={cancelDialog} style={{ ...cancelButton, fontSize: 11.5 }}>
          close esc
        </span>
      </div>
    </DialogFrame>
  );
}
```

### Files modified

`web/window/Dialogs.tsx`:

1. Delete the functions `RevealRateRow` and `SettingsDialog`, whole.
2. Delete the constants `label`, `stepper`, `keycap`, `BINDINGS` (the window's keys) and `section`.
3. Delete the import from `"../surface/viewer_settings"`, whole, and the imports from `"../surface/appearance/look"`, `"../surface/appearance/terminal_typography"` and `"../display_settings/tool_view"`.
4. After the import from `"./dialog_state"` add `import { SettingsDialog } from "./SettingsDialog";`.
5. The description at the top, lines 3–7, becomes

```tsx
// The window's dialog: the settings, the export of a record, or the confirm that ends a named
// session. web/window/dialog_state.ts says which one is open.
```

Settings the move takes with it:

6. `eslint-suppressions.json`: after the entry of `"web/window/RunInitialsForm.tsx"` add the entry below. The three findings are the three arguments of `useSyncExternalStore`, which move with the line that holds them; `Dialogs.tsx` falls from 6 to 3 by the prune command.

```json
  "web/window/SettingsDialog.tsx": {
    "@typescript-eslint/unbound-method": {
      "count": 3
    }
  },
```

7. `scripts/baselines/entries/window-app.json`, new:

```json
{
  "file_size": {
    "substrate-ui/web/window/Dialogs.tsx": null
  },
  "names": {
    "substrate-ui/web/window/Dialogs.tsx": 1
  }
}
```

### Content assertions

- `grep -q "export function SettingsDialog" web/window/SettingsDialog.tsx`
- `sh -c '! grep -nE "function SettingsDialog|RevealRateRow|viewer_settings" web/window/Dialogs.tsx'`
- `sh -c 'test $(wc -l < web/window/Dialogs.tsx) -lt 500'`
- `sh -c 'test $(wc -l < web/window/SettingsDialog.tsx) -lt 500'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/SettingsDialog.tsx web/window/Dialogs.tsx`
- `npx eslint --prune-suppressions web/window/Dialogs.tsx web/window/SettingsDialog.tsx`
- `npx eslint web/window/SettingsDialog.tsx web/window/Dialogs.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/surface/__tests__/viewer_settings.spec.ts`

## observation contract

At the close of the pass: the gates `dialogs`, `terminal_type`, `tool_output_raw`, `editor_selection_matches`, `editor_save`, `editor_status` and `editor_highlight_seen`, which drive the dialog by its `data-setting-*`, `data-term-*` and `data-reveal-*` attributes.

## done criteria

The settings dialog stands in its own file, each row of choices is drawn by `ChoiceRow`, and `Dialogs.tsx` holds the export and end-session dialogs and the choice of which is shown.

## notes

The two settings files are not counted in the card's two, as the deck records ("Settings a card takes with it"). Existing parts used (rule 12): `DialogFrame`, and every setter of `viewer_settings.ts`.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

# Sprint 750 — the picker's rows give the keys what they need

```yaml
---
id: 750
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

`web/window/run_initials/workspace_rows.ts` gives `App.wsKey` the two things the method now works around. `tabFill` reads the kind and the path of a row and asks for a whole `PickerRow`, so the method builds false rows and casts them to call it; it asks for the two fields, and the caller passes its rows as they are (rule 11). The line that keeps a lit place inside its list, which `lineStep` and `wsKey` each write out, becomes the function `within` (rule 12); cards 753 and 754 import it.

## prerequisites

- 749

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `web/window/run_initials/workspace_rows.ts`
- `web/app/App.tsx`, as card 749 leaves it

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- Tab fills the path of the first recent, inherited or sandbox row, as today.
- A place before the first row is the first, and one after the last is the last, as today.

## artifact contract

### Files created

- none

### Files modified

`web/window/run_initials/workspace_rows.ts` (line numbers at `d2914853`):

1. Line 190, `export function tabFill(rows: readonly PickerRow[]): string | null {` becomes `export function tabFill(rows: readonly Pick<PickerRow, "kind" | "path">[]): string | null {`.
2. After the type `LineStep`, line 197, add

```ts

export const within = (at: number, length: number): number =>
  Math.max(0, Math.min(at, length - 1));
```

3. In `lineStep`, line 201, `const cur = Math.max(0, Math.min(at, n - 1));` becomes `const cur = within(at, n);`.

`web/app/App.tsx`:

1. In `wsKey` the lines

```tsx
      const fill = tabFill(
        rows.map((r) => ({ ...r, armed: false, lit: false, sessions: [] })) as Parameters<
          typeof tabFill
        >[0],
      );
```

become `      const fill = tabFill(rows);`.

2. In `wsKey`, `const at = Math.max(0, Math.min(this.modelSelIdx(p, opts), opts.length - 1));` becomes `const at = within(this.modelSelIdx(p, opts), opts.length);`, and `const cur = Math.max(0, Math.min(p.wsSelIdx, flat.length - 1));` becomes `const cur = within(p.wsSelIdx, flat.length);`.
3. In the return type of `wsPickerRows`, `kind: string;` becomes `kind: RowKind;`.
4. In the import of `"../window/run_initials/workspace_rows"` add `type RowKind` and `within`.

### Content assertions

- `grep -q 'Pick<PickerRow, "kind" | "path">' web/window/run_initials/workspace_rows.ts`
- `sh -c '! grep -n "tabFill$" web/app/App.tsx'`
- `sh -c 'test $(grep -c "Math.max(0, Math.min(" web/window/run_initials/workspace_rows.ts) -eq 1'`
- `sh -c 'test $(grep -c "= within(" web/app/App.tsx) -eq 2'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/run_initials/workspace_rows.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/window/run_initials/workspace_rows.ts web/app/App.tsx`
- `npx eslint web/window/run_initials/workspace_rows.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/window/run_initials/__tests__/workspace_rows.spec.ts`

## observation contract

At the close of the pass: the gates `ws_input_caret`, `model_down_drills` and `length_tone_rows`.

## done criteria

`tabFill` is called with no cast, and `within` is the one place in `workspace_rows.ts` that keeps a lit place inside its list.

## notes

The spec passes whole rows, which have both fields, and is not changed; its case "a control line's keys" covers `within` past the end of a line. `App.pickerView` writes the same arithmetic twice more; it leaves `App` in card 754, which uses `within`.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gate.
- [x] Two files, one concept.

# Sprint 750 — Tab's fill asks only for what it reads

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

`tabFill` in `web/window/run_initials/workspace_rows.ts` reads the kind and the path of a row and asks for a whole `PickerRow`, so `App.wsKey` builds false rows and casts them to call it. It asks for the two fields, and the caller passes its rows as they are (rule 11: the interface is no more than what is needed).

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

## artifact contract

### Files created

- none

### Files modified

`web/window/run_initials/workspace_rows.ts`, line 190: `export function tabFill(rows: readonly PickerRow[]): string | null {` becomes `export function tabFill(rows: readonly Pick<PickerRow, "kind" | "path">[]): string | null {`.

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

2. In the return type of `wsPickerRows`, `kind: string;` becomes `kind: RowKind;`.
3. In the import of `"../window/run_initials/workspace_rows"` add `type RowKind`.

### Content assertions

- `grep -q 'Pick<PickerRow, "kind" | "path">' web/window/run_initials/workspace_rows.ts`
- `sh -c '! grep -n "Parameters<" web/app/App.tsx | grep tabFill'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/run_initials/workspace_rows.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/window/run_initials/workspace_rows.ts web/app/App.tsx`
- `npx eslint web/window/run_initials/workspace_rows.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `npx tsx --test web/window/run_initials/__tests__/workspace_rows.spec.ts`

## observation contract

At the close of the pass: the gate `ws_input_caret`.

## done criteria

`tabFill` is called with no cast.

## notes

The spec passes whole rows, which have both fields, and is not changed.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gate.
- [x] Two files, one concept.

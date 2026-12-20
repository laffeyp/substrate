# Sprint 739 — one rule for a pane's driver

```yaml
---
id: 739
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

The rule that names the driver a pane shows, its session's or else the one picked for it, is written twice: `App.paneDriver` and `paneDriverOf` in `web/app/derive/app_inputs.ts`. The method goes, and `App` calls the function (rule 12).

## prerequisites

- 738

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `web/app/derive/app_inputs.ts`
- `web/app/App.tsx`, as card 738 leaves it

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- `sameAppInputs` compares the driver that `App` draws, by the same function.

## artifact contract

### Files created

- none

### Files modified

`web/app/derive/app_inputs.ts`, line 71: `function paneDriverOf(pane: PaneRef, snap: PaneView | undefined): string | null {` becomes `export function paneDriverOf(pane: PaneRef, snap: PaneView | undefined): string | null {`.

`web/app/App.tsx`:

1. Delete the method

```tsx
  private paneDriver(pane: AppPane): string | null {
    const snap = snapshotOf(this.state, pane.id);
    if (snap && snap.sessionId && snap.driver) return snap.driver;
    return pane.driver || null;
  }
```

2. `this.paneDriver(p)` becomes `paneDriverOf(p, snapshotOf(this.state, p.id))` in three places: once in `modelHalfRows`, twice in `notePaneDrawn`. `this.paneDriver(fp)` becomes `paneDriverOf(fp, snapshotOf(this.state, fp.id))` in `topBarView`.
3. The import `import { appInputs, sameAppInputs, type AppInputs } from "./derive/app_inputs";` becomes `import { appInputs, paneDriverOf, sameAppInputs, type AppInputs } from "./derive/app_inputs";`.

### Content assertions

- `grep -q "export function paneDriverOf" web/app/derive/app_inputs.ts`
- `sh -c '! grep -n "paneDriver(" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/app/derive/app_inputs.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx web/app/derive/app_inputs.ts`
- `npx eslint web/app/derive/app_inputs.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/app/__tests__/app_inputs.spec.ts`

## observation contract

At the close of the pass: the gates `driver_chip_on_resume`, `model_chip_indicator`, `no_default_model` and `pane_signals`.

## done criteria

`git grep -n "snap.sessionId && snap.driver" web/app` finds one line.

## notes

none

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

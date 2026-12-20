# Sprint 744 — the top bar's two cards

```yaml
---
id: 744
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: the opening and closing of the top bar's model card and workspace card, with the `TOP_BAR_CARD_SET` each change writes, leaves `web/app/App.tsx` for the class `TopBarCards` in `web/window/top_bar_cards.ts`.

## prerequisites

- 743

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/App.tsx`, as card 743 leaves it
- `web/window/app_state.ts`

## signal contract

### Emits

none new — behavior-preserving. `TOP_BAR_CARD_SET` is written before the state changes, the model card's first, as today.

### Consumes

- the files above

### Invariants

- At most one card is open. A card that closes because the other was clicked is recorded with `other_card`.

## artifact contract

### Files created

`web/window/top_bar_cards.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The top bar's model card and workspace card: at most one is open, for one pane, and each opening
// and closing is recorded with its cause.

import { emit as emitSignal } from "../instrumentation/signal_emitter";
import { Signal, TopBarCardSetCard, TopBarCardSetCause } from "../vocabulary/signals.gen";
import type { AppHost, AppState } from "./app_state";

type OpenCards = Pick<AppState, "ddFor" | "wsFor">;

const NONE_OPEN: OpenCards = { ddFor: null, wsFor: null };

export class TopBarCards {
  private readonly host: AppHost;

  constructor(host: AppHost) {
    this.host = host;
  }

  toggleModel(paneId: number): void {
    const opened = this.host.state.ddFor === paneId ? null : paneId;
    this.note({ ddFor: opened, wsFor: null }, TopBarCardSetCause.CLICK);
    this.host.setState((state) => ({
      ddFor: state.ddFor === paneId ? null : paneId,
      wsFor: null,
    }));
  }

  toggleWorkspace(paneId: number): void {
    const opened = this.host.state.wsFor === paneId ? null : paneId;
    this.note({ ddFor: null, wsFor: opened }, TopBarCardSetCause.CLICK);
    this.host.setState((state) => ({
      wsFor: state.wsFor === paneId ? null : paneId,
      ddFor: null,
    }));
  }

  close(cause: TopBarCardSetCause): void {
    this.note(NONE_OPEN, cause);
    this.host.setState({ ddFor: null, wsFor: null });
  }

  closeFromOutside(pressed: EventTarget | null): void {
    if (!this.isOpen()) return;
    if (pressed instanceof Element && pressed.closest("[data-dropdown-region]")) return;
    this.close(TopBarCardSetCause.OUTSIDE);
  }

  isOpen(): boolean {
    const { state } = this.host;
    return !!(state.ddFor || state.wsFor);
  }

  noteModelPicked(): void {
    this.note({ ddFor: null, wsFor: this.host.state.wsFor }, TopBarCardSetCause.PICKED);
  }

  private note(next: OpenCards, cause: TopBarCardSetCause): void {
    const { state } = this.host;
    const cards = [
      { card: TopBarCardSetCard.MODEL, was: state.ddFor, now: next.ddFor },
      { card: TopBarCardSetCard.WORKSPACE, was: state.wsFor, now: next.wsFor },
    ].filter(({ was, now }) => was !== now);
    const isOpening = cards.some(({ now }) => now !== null);
    for (const { card, was, now } of cards) {
      const isReplaced = isOpening && now === null && cause === TopBarCardSetCause.CLICK;
      if (was !== null)
        emitSignal(
          Signal.TOP_BAR_CARD_SET,
          { card, open: false, cause: isReplaced ? TopBarCardSetCause.OTHER_CARD : cause },
          { pane_id: was },
        );
      if (now !== null)
        emitSignal(Signal.TOP_BAR_CARD_SET, { card, open: true, cause }, { pane_id: now });
    }
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the method `noteCards`. After the field `viewChanges` add `private readonly topBarCards = new TopBarCards(this);`.
2. In `modelHalfRows`, `this.noteCards({ ddFor: null, wsFor: this.state.wsFor }, TopBarCardSetCause.PICKED);` becomes `this.topBarCards.noteModelPicked();`.
3. In `componentDidMount` the constant `outside`, whole, becomes `const outside = (ev: MouseEvent) => this.topBarCards.closeFromOutside(ev.target);`.
4. In `onKey`, `cardOpen: !!(s.ddFor || s.wsFor),` becomes `cardOpen: this.topBarCards.isOpen(),`, and under `close-cards` the lines

```tsx
      this.noteCards({ ddFor: null, wsFor: null }, TopBarCardSetCause.ESCAPE);
      this.setState({ ddFor: null, wsFor: null });
```

become `      this.topBarCards.close(TopBarCardSetCause.ESCAPE);`.

5. In `computeViews` the member `toggleModelCard`, whole, becomes `toggleModelCard: () => this.topBarCards.toggleModel(fp.id),` and the member `toggleWsCard`, whole, becomes `toggleWsCard: () => this.topBarCards.toggleWorkspace(fp.id),`.
6. Imports: take `TopBarCardSetCard` out of the import of `"../vocabulary/signals.gen"`. Before the import of `ViewChanges` add `import { TopBarCards } from "../window/top_bar_cards";`.

Settings the move takes with it:

7. `.dependency-cruiser-known-violations.json`: add, last in the list:

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/top_bar_cards.ts",
    "unresolvedTo": "../window/top_bar_cards",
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

8. `scripts/baselines/entries/window-app.json`: if `scripts/check_file_size.py` says the value of `"substrate-ui/web/app/App.tsx"` is too high, it becomes the size it prints, about 1750.

### Content assertions

- `grep -q "export class TopBarCards" web/window/top_bar_cards.ts`
- `sh -c '! grep -nE "noteCards|Signal.TOP_BAR_CARD_SET|data-dropdown-region" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/top_bar_cards.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/top_bar_cards.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent signals`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`

No spec mounts `App`.

## observation contract

At the close of the pass: the gates `action_signals`, `workspace_card`, `model_chip_indicator` and `escape_order`.

## done criteria

Only `TopBarCards` writes `TOP_BAR_CARD_SET`.

## notes

A model picked in a pane's picker records the model card's closing here and closes it in the same change of state that opens the rows again, which stays with the picker.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

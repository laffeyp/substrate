# Core corrective refactor — execution sprint breakdown (edition 1)

2026-12-15. **Execution authority** for implementation lives here, in `GUIDE-2026-12-15-implementation-translation.md`, `PLACE-QUEUE-2026-12-15.md`, and `substrate/process/sprints/2026-12-15-core-architecture-refactor/`. This breakdown does not replace `FINAL-2026-12-14-core-substrate-refactor-r3.md`, `final-state-r3/API.py.txt`, or the TSV ledgers; it states how those artifacts become k2-beta sprint cards.

**Job:** information translation — ledgers and `API.py.txt` are complete; supervisors turn rows into cards; builders turn cards into code. No semantic redesign.

## Dispatch authority

- Sprint cards: `substrate/process/sprints/2026-12-15-core-architecture-refactor/`, manifest `CARD-DECK-MANIFEST.md`, method `GUIDE-2026-12-15-implementation-translation.md` edition 2.
- Not dispatch authority: `implementation-r3/cards/`.

## What governs each sprint

| Source | Use |
|---|---|
| `final-state-r3/API.py.txt` | Target signatures; each behave sprint names the owned stubs it realizes |
| `final-state-r3/AUTHORING.py.txt` | End-state authoring smoke (integration witness, not per-sprint scope) |
| `final-state-r3/MODULE-MOVES.tsv` | Place sprint queue (62 module rows) |
| `final-state-r3/SYMBOL-MOVES.tsv` | Symbol disposition inside behave/place chains |
| `final-state-r3/OPERATION-MOVES.tsv` | Behavior ownership changes (29 rows) |
| `final-state-r3/REFERENCE-UPDATES.tsv` | Retarget sprint queue (116 import paths) |
| `final-state-r3/TREE.md` | Allowed target paths |
| `final-state-r3/substrate-import-contracts.toml` | Core roots and forbidden names (fitness function after wave 3) |
| `FINAL-2026-12-14-core-substrate-refactor-r3.md` §3–§4 | Authoring surface |

`FILE-STATE.tsv` is a whole-checkout freeze (19,575 `retain` rows). It is **not** a sprint assignment list.

## Sprint kinds (always k2-beta dual contract)

**Place** — One module home change from `MODULE-MOVES.tsv`, at most two touched paths, one concept: *relocate implementation; preserve behavior; keep old import paths working.*

Typical shape:

1. New canonical module under the target package (e.g. `src/substrate/event/kinds.py`).
2. Old module becomes a thin re-export shim (e.g. `src/substrate/_support/kinds.py` imports from the new home).

`MODULE-MOVES.tsv` column `rule` says *Core only; no downstream caller rewrite in this phase.* Importers outside the moved module are untouched during place.

Package `__init__.py` files: when a place sprint needs a new package, the sprint card names exactly two paths. If `__init__.py` is required, either pair it with the first module in that package in one sprint (logged hard-rule-6 exception when the move is atomic and behavior-preserving) or split `__init__.py` into its own two-line sprint (exports only).

**Retarget** — One importer line (or one file’s import block) from `REFERENCE-UPDATES.tsv`, one concept: *drop dependency on a shim path.*

Retarget sprints dispatch only after the place shim for that symbol exists. Each card names one consumer file.

**Behave** — One concept from `API.py.txt` / `OPERATION-MOVES.tsv`: signature change, deleted alias, or operation moved to its owner. Touches at most two files. Tests may move only when the card explicitly includes them (still ≤2 files).

**Observe / baseline** — No production feature change. Freezes hashes, worktree layout, and command exits (CR-001 pattern). Content sprint: narrate command outcomes in the signal trace.

## Execution environment

- Active `substrate` checkout on `main` stays read-only for implementation; edits land in `worktrees/core-architecture-refactor-r3/substrate` on branch `core-architecture-refactor-r3`.
- Baseline interpreter: Python **3.12** with `uv sync --locked --extra dev` (see BLACKBOARD 2026-12-14 agent-resolved).
- Through end of **place wave**: grade with `uv run --locked --extra dev python -m compileall -q src/substrate` plus the sprint card’s named pytest subset when the card includes a test file.
- **Integration gate** (named on a card, not before core graph exists): `uv run --locked --extra dev pytest -q tests/kernel tests/record tests/topology` and `uv run --locked --extra dev lint-imports` against updated contracts aligned to `substrate-import-contracts.toml`.

## Wave order

1. **E0 — Baseline** — sprint 530 (recreate worktree; refresh hashes; no `src/` writes).
2. **E1 — Place** — Bottom-up per `MODULE-MOVES.tsv`: `_support` → concept packages (`event`, `errors`, `bus`, …), then rename `definition.py` rows (`producer.definition` → `producer.producer`, etc.), then `record/` → `bus/history/`, then `runtime/*` splits. One MODULE-MOVES row per place sprint unless a card documents a justified atomic batch (hard-rule-6 log).
3. **E2 — Retarget** — Drain `REFERENCE-UPDATES.tsv` one file per sprint until core imports satisfy `substrate-import-contracts.toml` roots.
4. **E3 — Behave** — Ordered by `OPERATION-MOVES.tsv` and API ownership comments: remove Registration/Fragment paths, move operations to Bus/Producer/Topology/Runtime as named, align types to `API.py.txt`.
5. **E4 — Shim removal and export surface** — Delete `_support` shims, `topology.registration`, forbidden names; align `substrate.__init__` to target exports.
6. **E5 — Integration** — Full core pytest + import-linter + `substrate conformance --no-perf`; `AUTHORING.py.txt` witness; vocabulary staging only when a dedicated card authorizes it (not grammar-led queue).

Cards are authored **by hand** from the TSV rows (supervisor); no generator is the source of truth.

## Sprint index

Full place order: `PLACE-QUEUE-2026-12-15.md`. Status rollup: `substrate/process/sprints/2026-12-15-core-architecture-refactor/SPRINT-QUEUE-INDEX.md`.

First cards: 530 (baseline), 531 (`event` → `event.event`), 532–533 (bus, route collisions), then `_support` and `record/` chains per the queue.

Further cards are authored just-in-time from the queue as each prior sprint closes; the full ~200-card set is not required on disk before E0.

## Builder context

Execution builders receive `sdd-kit-k2-beta/BUILDER.md` (or full `AGENTS.md` when the card says supervisor-grade) and **one** sprint card. Cards cite ledger rows and API stubs; they do not point at `implementation-r3/cards/`.
# Core refactor — implementation translation guide (edition 2)

2026-12-15. Edition 2. Architect rulings on BLACKBOARD govern over this file.

## Mechanical execution

The target is fixed. Pass 1 **mechanically translates** ledger rows into sprint cards (no redesign, no extra scope). Pass 2 **mechanically runs** card `530` through the last id: dispatch, grade, close, next — no replanning, no new cards, no pass 1 revisit. Judgment in pass 1 is only: which row → which card, split to ≤2 files, paste the matching `API.py.txt` / FINAL excerpt. Judgment in pass 2 is only: satisfy the card’s contracts or return failure.

## Execution model

| Pass | Work | `src/` | Stops when |
|---|---|---|---|
| **1** | Write **every** sprint card in full `sdd-kit-k2-beta/templates/SPRINT_CARD.md` form | **Forbidden** | `CARD-DECK-MANIFEST.md`: every row `card: full` |
| **2** | Run cards in id order (`530` → end) in the worktree | Allowed | Integration gates named on the closing cards |

One pass on cards. One pass on implementation. No alternating. No new cards in pass 2 unless BLACKBOARD records a `user` change.

## How cards are authored (pass 1)

- Normal SDD sprint composition: ledger row + current source + `API.py.txt` stub → one card file.
- **Not** a script. `FILE-STATE.tsv` and `planning-audit-trail/compose_sprint_cards_r3.py` are not card sources.
- **Not** subagents. Pass 1 stays in the supervisor session that holds BLACKBOARD, this guide, the manifest, and the ledgers.
- `implementation-r3/cards/` is not dispatch authority for this refactor.

## What already specifies the target

| Artifact | Role |
|---|---|
| `FINAL-2026-12-14-core-substrate-refactor-r3.md` | Prose contract, C1–C8 |
| `final-state-r3/API.py.txt` | Signatures |
| `final-state-r3/MODULE-MOVES.tsv` | Place queue |
| `final-state-r3/SYMBOL-MOVES.tsv` | Symbols |
| `final-state-r3/OPERATION-MOVES.tsv` | Operation moves |
| `final-state-r3/REFERENCE-UPDATES.tsv` | Path retargets |
| `final-state-r3/TREE.md` | Allowed paths |
| `final-state-r3/AUTHORING.py.txt` | Integration witness (pass 2, late) |
| `final-state-r3/substrate-import-contracts.toml` | Import fitness (late gate) |

Pass 1 work is **translation** of these into cards. No new core semantics in pass 1.

## Card kinds

| Kind | Ledger | ≤2 files, one concept |
|---|---|---|
| observe | — | Baseline / worktree (530) |
| place | `MODULE-MOVES.tsv` | New home + shim; importers unchanged this card |
| retarget | `REFERENCE-UPDATES.tsv` | One consumer file per card |
| behave | `OPERATION-MOVES.tsv`, `API.py.txt` | Signature / ownership / delete |

Place order: `PLACE-QUEUE-2026-12-15.md`.

## Repeatable process: compose one sprint card

Copy `sdd-kit-k2-beta/templates/SPRINT_CARD.md` to  
`substrate/process/sprints/2026-12-15-core-architecture-refactor/sprint-NNN-<slug>.md`  
(`NNN` = manifest id, `<slug>` = kebab from the row). Fill **every** template section. A card missing `done criteria`, `notes`, or `self-review checklist` is not `full`.

### Step 0 — Take the next row

Open `CARD-DECK-MANIFEST.md` and `PLACE-QUEUE-2026-12-15.md`. The next card is the lowest `id` not yet `full`. Note `prerequisites` = the prior `id` in manifest order (usually `NNN - 1` within the same wave).

### Step 1 — Classify kind

| If the row comes from… | Kind | `pass_kind` |
|---|---|---|
| Manifest E0 baseline | observe | `observation` |
| `MODULE-MOVES.tsv` (non-empty `new_module`) | place | `architecture` |
| `REFERENCE-UPDATES.tsv` with `current_path` ≠ `target_path` for a **test** file | place (test move) | `architecture` |
| One **consumer** `.py` still importing a shim/old path (after place) | retarget | `architecture` |
| `OPERATION-MOVES.tsv` or `SYMBOL-MOVES.tsv` `rewrite`/`remove` on behavior | behave | `architecture` or `functional` |
| `RESOURCE-EDITS.tsv` | behave | `architecture` |
| Named integration close | observe / `functional` | per card |

### Step 2 — Resolve paths from ledger names

`MODULE-MOVES` columns `old_module` / `new_module` use dotted package paths under `src/substrate/`:

| Ledger pattern | Filesystem |
|---|---|
| Single segment `event` | `src/substrate/event.py` (module file) |
| `event.event` | `src/substrate/event/event.py` |
| `producer.definition` | `src/substrate/producer/definition.py` |
| `producer.producer` | `src/substrate/producer/producer.py` |
| `record.framing` | `src/substrate/record/framing.py` |
| `bus.history.event_encoding` | `src/substrate/bus/history/event_encoding.py` |
| Empty `new_module` | **delete** behave card later, not place |

`REFERENCE-UPDATES` columns `current_path` / `target_path` are already repo paths (use verbatim).

Confirm target path is listed in `final-state-r3/TREE.md`.

### Step 3 — Enforce ≤2 files, one concept

| Situation | Action |
|---|---|
| Move + shim fits in 2 paths | One place card (canonical file + old-path shim) |
| Needs package `__init__.py` as third path | Split into two cards, or one card with `notes` hard-rule-6 log naming exact three paths |
| Operation spans owner + caller | Split: first card adds/moves method on owner; second card updates caller |
| `SYMBOL-MOVES` `remove` on many symbols in one file | One card per symbol, or one card per 2 adjacent edits in the **same** file if one concept |

**Concept** = one ledger row’s `rule` column, or one `OPERATION-MOVES` `old_operation` → `new_operation` pair.

### Step 4 — Fill the card (section by section)

| Section | Source |
|---|---|
| **Frontmatter** `id`, `phase: core-architecture-refactor`, `pass_kind`, `depends_on` | Manifest id; kind table above |
| **scope** | One paragraph: ledger ids + exact paths + “behavior unchanged” (place) or exact signature change (behave) |
| **prerequisites** | Prior manifest id(s) |
| **context_files** | Always: `../sdd-kit-k2-beta/BUILDER.md`, `process/WORKING_AGREEMENT.md`. Plus: ledger TSV row quoted in scope, current `src/...` file(s) read in full, and for behave: grep `API.py.txt` for `# owner: <target file>` and list that stub |
| **signal contract → Emits** | `none — narrated command/trace only` for place/retarget; lifecycle tags only if card runs a topology (behave/integration) |
| **signal contract → Invariants** | Place: old import paths still work via shims; records byte-identical if card says so. Behave: cite one C1–C8 line from FINAL when row references it |
| **artifact contract → Files created/modified** | Exactly the ≤2 paths from step 3 |
| **Content assertions** | `test -f`, `grep -q`, `python -c "import …"` derivable in under a minute |
| **Command exit codes** | Worktree only: `uv run --locked --extra dev python -m compileall -q <paths>` for place; named single pytest file only when that file exists or card creates it |
| **observation contract** | Required for `observation` / `functional`; one `python -c` or pytest line for place when useful |
| **done criteria** | One sentence restating scope |
| **notes** | Paste verbatim `rule` from TSV; cite `MODULE-MOVES` / `OPERATION-MOVES` row |
| **self-review checklist** | Copy checklist from template; tick items in prose as `[ ]` for the builder |

**Behave-only:** paste the matching `API.py.txt` block under `notes` or `scope` (signatures the implementation must match after the sprint).

**Place-only:** do not list importer retargets; `MODULE-MOVES` `rule` says core-only, no downstream rewrite in this phase.

**Retarget-only:** name the single consumer file; state old import line pattern → new import from `target_path` / `new_module`.

### Step 5 — Register `full`

Add or update the row in `CARD-DECK-MANIFEST.md`: `card: full`. Pass 2 uses manifest order only.

### Kind cheat sheet (one row → one card)

**Place** (`MODULE-MOVES`):

```
old: substrate  producer.definition  →  producer.producer
→ scope: git-move body to src/substrate/producer/producer.py;
         producer/definition.py becomes re-export shim (2 files).
→ prerequisites: ids required for producer/ package and any collision rows above in PLACE-QUEUE.
```

**Retarget** (consumer file `src/substrate/runtime/execution.py`):

```
→ scope: replace imports of substrate.record.read_model with substrate.bus.history.history
         (or shim path documented in REFERENCE-UPDATES target_path).
→ artifact: modify only execution.py.
```

**Behave** (`OPERATION-MOVES`):

```
old: Bus.stage_routes  →  new: Route.stage (route/route.py)
→ scope: move staging logic per row rule; ≤2 files (route.py + one caller OR route.py + bus.py stub delete).
→ context_files: API.py.txt # owner: route/route.py + current bus.py excerpt.
```

### What not to put in a card

- Directives to read the whole planning tree or grammar r3 to “figure out” contracts.
- Dispatch pointers to `implementation-r3/cards/`.
- Whole-suite pytest or `conformance` except on named integration gate cards.
- More than two file paths in artifact contract without hard-rule-6 `notes`.

## Pass 2 builders

`BUILDER.md` and the single sprint card only. Worktree: `worktrees/core-architecture-refactor-r3/substrate`. Python 3.12, `uv sync --locked --extra dev`.

## Canonical locations

- Cards: `substrate/process/sprints/2026-12-15-core-architecture-refactor/sprint-NNN-*.md`
- Manifest: `substrate/process/sprints/2026-12-15-core-architecture-refactor/CARD-DECK-MANIFEST.md`
- Status: `substrate/process/sprints/2026-12-15-core-architecture-refactor/SPRINT-QUEUE-INDEX.md`
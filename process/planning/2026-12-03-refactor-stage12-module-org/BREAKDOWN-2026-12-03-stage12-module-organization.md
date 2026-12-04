# Stage 12 — module organization: breakdown

*Date 2026-12-03. Plan for SEQUENCE stage 12 (`:243-251`), the last structural stage. A new dated breakdown; prior stage breakdowns stay on disk.*

## Why this is the largest stage

Every module now has its final shape (stages 3-11 done), so each import path changes ONCE. The design (SEQUENCE `:245`): "It breaks the most, so it comes last among the structural stages." It is a repo-wide reorganization ordered by the **Mikado Method**: attempt a move, see what breaks, back the move out, do the prerequisite move first, repeat — so the tree stays green between commits. Version bumps to **2.0.0**.

## The moves (SEQUENCE `:247`)

- `record/`, `encoding.py`, `errors.py`, `constants.py` move INTO the kernel.
- Standard Views, termination recipes, composition, Predicate combinators, `attach` move OUT (to their own layer, above the kernel).
- The import CYCLES between `session`, `tool_loop`, `session_registry`, `runs` are removed. (This is the prerequisite that unblocks wave C-2 — once the session event Structs live in a leaf and the cycles are gone, the event-kind string constants can be deleted.)
- Non-topologies leave `topologies/`.
- Root modules move to their layers.
- `cli.py` becomes a package.
- `api.py` and `app.py` are REMOVED in favour of the package root and named public modules.
- Tests move to mirror the package.

## substrate-ui (SEQUENCE `:249`)

`substrate_boundary.py`'s import lines change path, one package at a time, along with the Python-in-strings in `harness/shakeout/handoff_live.ts` and `topologies_live.ts`, `scripts/fetch-python-runtime.sh`, and the allow-list in `tests/test_server.py`. Private substrate code lives in `_internal` modules; substrate-ui's import contract forbids importing them. The "CLI imports only `substrate.api`" rule is gone by the end.

## Done when (SEQUENCE `:251`)

The import contracts pass in both repositories, and in substrate-ui only `substrate_boundary.py` and the listed Python strings import substrate.

## Decisions that are the Architect's, not the loop's

These reshape the public surface / version and must be confirmed before the moves that depend on them:

1. **Remove `api.py` + `app.py`** in favour of the package root (`import substrate`) and named public modules. This changes how every external caller (incl. substrate-ui's boundary) imports substrate. Needs the Architect's sign-off on the public-module names and the root's `__init__` surface.
2. **Version 2.0.0.** A major bump; the Architect owns the release call.
3. **The `_internal` boundary.** Which modules become `_internal` (private) and the substrate-ui contract that forbids them.

These are flagged as user-only (intent the artifacts do not fully fix): the final public-module names and the api.py-removal shape. The loop does the mechanical moves that do NOT change the public surface first (the kernel-ward moves, the cycle breaks, the test mirroring), and holds the api.py removal + 2.0.0 for the Architect.

## Mikado order (first moves are the leaves — they break the least)

1. **Leaves into the kernel.** `constants.py`, `errors.py` → kernel (they are imported widely but import little; moving them is a path change, not a cycle change). Then `encoding.py`, then `record/`. Each is one card: move the module, update every importer's path, byte-identical records, import contracts pass.
2. **Break the session/tool_loop/session_registry/runs cycles.** The prerequisite for C-2. Move the shared types (the session event Structs among them) to a leaf so the cycle edges disappear. This is where wave C-2's event-kind-constant deletion becomes achievable (do it here).
3. **Move the non-kernel helpers out** (standard Views, termination recipes, composition, Predicate combinators, `attach`) to their own above-kernel layer.
4. **Non-topologies leave `topologies/`;** root modules move to their layers; tests mirror the package.
5. **`cli.py` → package.**
6. **(Architect-gated) remove `api.py`/`app.py`;** `_internal` modules; substrate-ui boundary path changes; 2.0.0.

Each move is its own card with the Mikado discipline: if a move breaks more than its own importers, STOP, record the prerequisite, do that first. Golden master byte-identical throughout (no record changes — this is pure relocation). The import-linter contract is the gate on every card.

## Risk

This stage changes the most files of any stage. The guards: the golden master (no record moves — relocation only), the import-linter contract (both repos), and the full suites. Every card re-runs all three. The api.py removal + 2.0.0 wait for the Architect.

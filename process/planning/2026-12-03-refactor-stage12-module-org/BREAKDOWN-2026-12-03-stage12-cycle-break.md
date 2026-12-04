# Stage 12 — breaking the session / tool_loop / session_registry / runs cycles

*Date 2026-12-03. Scopes the cycle break (SEQUENCE :247, design r4:566-581). A card chain, Mikado-ordered. Unblocks the deferred wave C-2 (event-kind-constant deletion): once the session event Structs no longer sit under a cycle, the leaf-constant workaround can go.*

## Why this is a chain, not one card

The design (r4:570) names four causes, each cured by a **Move Function** that changes where code lives and inverts a dependency — not a pure relocation like the kernel moves. So each card is behaviour-preserving but touches call signatures and ownership, and the golden master is the byte-identity guard on every one. Mikado order: attempt a move, note what breaks, revert, do the prerequisite first (r4:581).

## The four causes (r4:570) and the cards

1. **`session/vocabulary.py:31-32` imports `FINAL_ANSWER` and `TOOL_NAME_{BUILD,DELEGATE,REVIEW}` from `tool_loop`** — session reaching down to tool_loop, which the layer order puts below it. *Cure:* tool identity lives in a tools module that knows nothing of sessions; session imports it one-way (it already does — this edge is only half the cycle; the back-edge is cause 2).

2. **`tool_loop/delegate.py:35-37` imports `session.context_slice`, `session.vocabulary`, `session_registry`** (plus function-local `session` imports at :180/:316) — the up-edge that closes the session↔tool_loop cycle, because the delegate tool starts a child session. *Cure:* delegate is a session operation; it moves to `session/`. `substrate_tools.py` has the same function-local session imports (`:356`, `:839`) to fold in.

3. **`session/__init__.py` imports `runs.hold`/`runs.run` function-locally** (`:85` `RunTable` under TYPE_CHECKING, `:669` `from ..runs import hold`, `:1258` `from ..runs.run import first_message`) while `runs` imports `session`. *Cure:* `RunSpec` (a plain record) moves to `session/`; `session_topology` accepts a finished fragment instead of composing a run.

4. **`session_registry` imports `runs.hold` and `tool_loop.background` function-locally** to clean up when a session ends. *Cure:* the registry service takes a list of end-of-session callbacks, registered by whoever owns the table (dependency inversion).

## Order

Causes 1+2 are the session↔tool_loop cycle; 3 and 4 are the session↔runs and registry-cleanup cycles. Card order (each its own card, re-graded on the full gate + golden master):

- **Card A — cause 2 (+1):** move `delegate` to `session/`; fold `substrate_tools.py`'s function-local session imports to module level; confirm tool identity (`tool_loop.tools`/`kinds`) imports no session, so `session→tools` is the only edge. Breaks the session↔tool_loop cycle.
- **Card B — cause 4:** `session_registry` takes end-of-session callbacks; drop its function-local `runs.hold`/`tool_loop.background` imports.
- **Card C — cause 3:** move `RunSpec` to `session/`; `session_topology` accepts a finished fragment; lift `session/__init__.py`'s function-local `runs` imports to module level.
- **Card D:** once the four edges are gone, lift every remaining `# noqa: E402` / function-local cycle-import in `session/__init__.py` to module level and extend the `layers` contract inward (r4:579). Then wave C-2 (delete the event-kind constants) becomes achievable — fold it in or do it next.

## Guard

Behaviour-preserving: no record moves. The golden master (session + daily records) is byte-identical on every card; `lint-imports` must stay 2 kept 0 broken and gain no function-local-import escape. If a move breaks more than its own importers, STOP and record the prerequisite (Mikado).

## Deferred move-out remainder (not blocking)

The clean move-outs (views, composition, termination) are done. The design's other move-out items are not clean cards now: the Predicate combinators are already out (`completed` is in `declaration.py`) or not built ("arrive last", r4:94); `attach` (`kernel/record/live.py`, read-only) and the `topology.py` name registry (`register_topology`/`get_topology`, 6 importers) have no destination pinned in the design. They fold into later moves (the name registry with `bundles`; `attach` with the read-side public module) or wait for the Architect to pin a home.

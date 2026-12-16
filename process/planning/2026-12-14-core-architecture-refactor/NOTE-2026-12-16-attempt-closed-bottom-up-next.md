# NOTE: the core architecture refactor attempt is closed; later refactors go bottom-up

*2026-12-16. Closes the execution attempt planned in this folder from 2026-12-14 to 2026-12-15.*

## Where the last refactor ended

The last refactor that landed is the topology-foundation refactor. Substrate merged it as PR #1 (`d2a8d4eb`); `main` is at `3e5e040c`. Substrate UI merged PR #17 and the session follow-up PR #18; its `main` is at `67c0089e`. Both trees are the state the code is in today.

## What this folder attempted

This folder planned one refactor of the whole Substrate core in a single pass: 62 core sources and 342 declarations mapped onto 153 target files. It went through three planning editions, four grammar rounds (r1 to r4), and four sets of cards: `implementation-r3/` (17 cards), `leaf-sprints/` (99 cards, removed), `sprints/` (5 cards, removed), and the drafts 530 and 531 under `process/sprints/2026-12-15-core-architecture-refactor/`.

One card was executed. CR-010 named 17 paths. The builder deleted 22 tracked files and 3,189 lines, and it removed `event.py`, `bus.py`, `record/read_model.py` and `record/__init__.py`, none of which the card listed. Afterwards `import substrate.bus.history.event_encoding` failed. The worktree and branch were discarded on 2026-12-14. `src/substrate` on `main` has no change from this folder.

## Finding

No model carried out a refactor of the whole structure in one go. Every top-down plan here was reviewed and passed. Each cut was too large to execute, as with CR-010, or it was rebuilt from the grammar rather than moving the existing code. A whole-structure refactor like this one has only been done by a person.

## Direction

Later refactors go bottom-up: one folder at a time, starting from the leaves of the import graph. Each folder is moved, its tests pass, and it is committed before the next folder starts. No plan covers the whole tree at once.

## What stays useful

`final-state-r3/API.py.txt`, `AUTHORING.py.txt`, `TREE.md`, `MODULE-MOVES.tsv`, `SYMBOL-MOVES.tsv`, `OPERATION-MOVES.tsv` and `REFERENCE-UPDATES.tsv` describe the target shape. A per-folder change may read them as reference. Neither the cards nor the grammar rounds are execution authority.

The generated ledgers over 1 MB (`FILE-STATE.tsv` and `FILE-OPERATIONS.tsv` in each edition) stay on disk and out of git.

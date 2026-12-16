# NOTE: the core architecture refactor attempt is closed; later refactors go bottom-up

*2026-12-16. Closes the execution attempt planned in this folder from 2026-12-14 to 2026-12-15.*

## Where the last refactor ended

The last refactor that landed is the topology-foundation refactor. Substrate merged it as PR #1 (`d2a8d4eb`); `main` is at `3e5e040c`. Substrate UI merged PR #17 and the session follow-up PR #18; its `main` is at `67c0089e`. Both trees are the state the code is in today.

## What this folder attempted

This folder planned one refactor of the whole Substrate core in a single pass: 62 core sources and 342 declarations mapped onto 153 target files. It went through three planning editions, four grammar rounds (r1 to r4), and four sets of cards: `implementation-r3/` (17 cards), `leaf-sprints/` (99 cards, removed), `sprints/` (5 cards, removed), and the drafts 530 and 531 under `process/sprints/2026-12-15-core-architecture-refactor/`.

One card was executed. CR-010 named 17 paths. The builder deleted 22 tracked files and 3,189 lines, and it removed `event.py`, `bus.py`, `record/read_model.py` and `record/__init__.py`, none of which the card listed. Afterwards `import substrate.bus.history.event_encoding` failed. The worktree and branch were discarded on 2026-12-14. `src/substrate` on `main` has no change from this folder.

## Finding

No model carried out a refactor of the whole structure in one go. Every top-down plan here was reviewed and passed. Each cut was too large to execute, as with CR-010, or it was rebuilt from the grammar rather than moving the existing code. A whole-structure refactor like this one has only been done by a person.

## What the kit already said

`sdd-kit-3`, the working kit, states the limit this attempt hit; the experimental `sdd-kit-k2-beta` keeps the same rules under the same numbers.

- Hard rule 6: a sprint is at most two files and one concept; "bigger sprints fail unpredictably." The rule comes from soundfield's 130 sprints. CR-010 named 17 paths and touched 22 more.
- `TECHNIQUES.md` #17: a refactor over five files splits into a chain of sprints of two files each, and each closes before the next dispatches.
- `TECHNIQUES.md` #43: a refactor is a chain of behavior-preserving sprints; each closes with the existing tests passing unchanged.
- `TECHNIQUES.md` #50: a card that needs a dozen context files for a small change is an antipattern.

This folder broke all four. `planning-audit-trail/compose_sprint_cards_r3.py` assigned files to cards by directory prefix, so each card owned a pile of paths. A whole-tree target was fixed first, and the cards were cut from it top-down. When those cards failed, the response was new grammar rounds and new card sets, not smaller moves of real code. Two days produced three editions, four grammar rounds, four card sets and about 66 MB of planning, and no commit to `src/substrate`.

## Direction

Later refactors go bottom-up: one folder at a time, starting from the leaves of the import graph. Each move is a chain of sprints of at most two files, per hard rule 6 and #17. Each sprint keeps behavior unchanged, its tests pass, and it is committed before the next starts, per #43. A folder is finished, merged and green before the next folder opens. No plan covers the whole tree at once, and no script cuts the cards.

## What stays useful

`final-state-r3/API.py.txt`, `AUTHORING.py.txt`, `TREE.md`, `MODULE-MOVES.tsv`, `SYMBOL-MOVES.tsv`, `OPERATION-MOVES.tsv` and `REFERENCE-UPDATES.tsv` describe the target shape. A per-folder change may read them as reference. Neither the cards nor the grammar rounds are execution authority.

The generated ledgers over 1 MB (`FILE-STATE.tsv` and `FILE-OPERATIONS.tsv` in each edition) stay on disk and out of git.

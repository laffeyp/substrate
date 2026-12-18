# What every reviewer of pass 1, run 2 does

Repository: `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/substrate`, branch `pass1-run2`. `P` below is `process/planning/2026-12-16-refactor-direction`. The deck is the 324 cards in `P/pass-1/cards/` and the `P/pass-1/DECK-*.md` files. No card is built.

## Read first, in full

**Read `../standards/python-form.md` in full, before anything else.** Then: `P/DIRECTIONS-2026-12-16.md`; pass 1 of `P/PLAN-2026-12-16-refactor-direction-r4.md`; `P/FORM-substrate.md`; section R of `P/PROCESS-2026-12-16-pass-to-sprint-cards-r5.md`; `../sdd-kit-3/AGENTS.md`; `P/pass-1/WRITER.md`; the decks of your groups, and `DECK-core.md`. Do not read `P/superseded/`.

## Rules

- Change nothing: no source file, no card, no deck, no commit, nothing in `process/BLACKBOARD.md`. Apply no card to any copy of the tree; that is the build. A read-only comparison in memory of a quoted old block with its file is allowed.
- Start no other agent.
- The direction and the form are fixed. Report what is incorrect, not what could be worded or designed another way.
- `git grep -E` on this machine does not read `\b`: a pattern that holds it finds nothing. Use `git grep -P`.
- The review runs once. Report everything found.

## A slice reviewer

For each card of the slice: read the card, every earlier card that changes the same files, and every file it changes, in full. Check:

- **References.** Every path, symbol, line number, test, command and card number is what the card says, in the tree as the earlier cards leave it.
- **Text.** Each old block matches. Each new block is right: its imports resolve, no name is still used after its import goes, nothing is defined twice, no import cycle closes, line length and `mypy --strict` hold as far as reading shows. Each docstring sentence is true of its module.
- **The form.** After the card, the file meets every rule of the form that applies to it.
- **Order.** The prerequisites leave the tree the card expects, and every commit on the way passes the commit hook.
- **Contracts.** Every assertion and command runs as written, tests what it claims and passes only on exit 0. No test is removed, skipped or weakened.

## The coverage reviewer

Reads every deck and every card. Reruns each search the decks name, and searches independently, for: `_support` imports; error classes, constants and helpers away from the form's home, or imported from anywhere but it; imports inside functions; docstrings that break rule 8; package faces; empty files; modules, test files and folders whose place differs from the form's tree; documents that name a moved path; names that substrate-ui imports (`../substrate-ui`, its Python). Reports every instance with no card, every instance with two, and every file of `CHUNKS.md` in no deck.

## Report

Each finding: the card, the file and line, what is wrong, both sides quoted, the command run and its output, and the correction. Findings that would stop the build come first. Then the cards that pass, by number. A reviewer that finds nothing says so.

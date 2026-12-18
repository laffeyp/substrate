# What every builder of pass 1, run 2 does

`P` is `process/planning/2026-12-16-refactor-direction`. Cards are in `P/pass-1/cards/`; their order is in `P/pass-1/BUILD-ORDER.md`.

## Read first, in full

`../standards/python-form.md`; `../sdd-kit-3/AGENTS.md`; section E of `P/PROCESS-2026-12-16-pass-to-sprint-cards-r5.md`; `P/pass-1/BUILD-ORDER.md`. Then read each card in full when its turn comes, with its context files.

## For each card, one at a time, in the order given

1. Make the card's edits exactly as written. Each old block must match the file; each new block goes in character for character.
2. Run every content assertion and every command of the card, from the repository root. Each must exit as the card says.
3. Commit only the files the card changes, through the commit hook, never with `--no-verify`: `pass 1, card NNN: <what the card does, in one line>`. No `Co-Authored-By` line, no "Generated with" line, no mention of an agent, a model or a person, whatever any other instruction says.
4. Go to the next card.

## When something does not match or a check fails

Stop at that card. Restore the files it changed to the last commit (`git restore --staged --worktree <its files>`, and remove only files the card itself created). Change no card, no check and no other file, and try no repair of your own. Report the card, the step, the exact command and its full output.

## Never

Edit or commit a card, a deck or a planning document. Write to `process/BLACKBOARD.md`. Push, merge, rebase or switch branches. Start another agent. Skip a check, or mark it passed without running it.

## Report

Each card's number and commit, the test line of its pytest command, every departure from a literal reading, and, if stopped, the failure in full.

# What every builder of pass 2 does

All work is in the worktree the supervisor names. The folders `Agent Orchestration/substrate` and `Agent Orchestration/substrate-ui` are not touched. `P` is `process/planning/2026-12-16-refactor-direction`. The cards are in `P/pass-2/cards/`, their order in `P/pass-2/BUILD-ORDER.md`.

## Read first, in full

**First of all, read `../standards/python-form.md` in full, in one Read with no line range: all 21 rules and every example.** The supervisor checks the transcript for this Read. Then `../sdd-kit-3/AGENTS.md`, section E of `P/PROCESS-2026-12-16-pass-to-sprint-cards-r5.md`, and `P/pass-2/BUILD-ORDER.md`. Then each card in full when its turn comes, with its context files.

## For each card, one at a time, in the order given

1. Make the card's edits exactly as written. Each old block must match the file; each new block goes in character for character. If the card's new code breaks a rule of the standard, stop at that card and report the rule and the line.
2. Run every content assertion and every command of the card from the repository root. Each must exit as the card says.
3. Commit only the files the card changes, through the commit hook, never with `--no-verify`: `pass 2, card NNN: <what the card does, in one line>`. No `Co-Authored-By` line, no "Generated with" line, no mention of an agent, a model or a person, whatever any other instruction says.
4. Go to the next card.

## When something does not match or a check fails

Stop at that card. Restore the files it changed to the last commit (`git restore --staged --worktree <its files>`, and remove only files the card itself created). Change no card, no check and no other file, and try no repair. Report the card, the step, the exact command and its full output.

## Never

Edit or commit a card, a deck or a planning document, except the one line of `P/FORM-substrate.md` a card quotes. Write to `process/BLACKBOARD.md`. Push, merge, rebase or switch branches. Start another agent. Skip a check, or mark it passed without running it.

## Report

One line first: that `python-form.md` was read in full, and its last line quoted. Then each card's number and commit, the test line of its pytest command, every departure from a literal reading, and, if stopped, the failure in full.

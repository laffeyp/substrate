# What every reviewer of pass 2 does

Repository: the worktree the supervisor names, branch `pass2`. `P` is `process/planning/2026-12-16-refactor-direction`. No card is built.

## Read first, in full

**First of all, read `../standards/python-form.md` in full, in one Read with no line range: all 21 rules and every example.** The supervisor checks the transcript for this Read before using any finding. Then, in this order; where lines are given, those lines and no others:

1. `P/pass-2/FORM.md`, in full.
2. `P/PLAN-2026-12-16-refactor-direction-r4.md`, lines 29 to 38 and 83 to 106.
3. `P/pass-2/WRITER.md`, in full: what the cards had to do.
4. `P/pass-2/CHUNKS.md` and `P/pass-2/BUILD-ORDER.md`, in full.
5. `P/PROCESS-2026-12-16-pass-to-sprint-cards-r5.md`, lines 117 to 128: the checks by number.
6. The decks of your cards; the coverage reviewer reads all three.

## Rules

- Change nothing. Apply no card to any copy of the tree. Start no other agent.
- Put no file in a scratch, job or temporary folder. Make no probe, trial script or toy example.
- A piece of code stays because it belongs in the design. Code kept, or bent, only because a test uses it is a finding.
- The plan and the form are fixed. Report what is incorrect, not what could be designed another way.
- `git grep -E` on this machine does not read `\b`; use `git grep -P`.
- The review runs once. Report everything found.

## A slice reviewer

For each card: read the card, every earlier card that changes the same files, and every file it changes, in full. Check:

- **References.** Each path, name, line number, test and command is what the card says, in the tree as the earlier cards leave it. Each old block matches.
- **Behavior.** The new code does what the old code did: the same frames, keys, values and order; the same errors; the same counts and phases. Name the input for which they differ, if there is one.
- **The standard.** Each function, class and test the card writes or rewrites is read against rules 11 to 21 and their right examples. A finding names the rule, quotes the line, and gives the code as the rule would have it. The card's `## rules` section is checked against the code, not believed.
- **The form.** The card reaches the end state of `FORM.md`, and no transitional form is left when its group ends.
- **Order.** The prerequisites leave the tree the card expects. No import cycle closes. `mypy --strict` holds over the whole library at every commit, as far as reading shows.
- **Contracts.** Each assertion and command runs as written, tests what it claims and passes only on exit 0. No test is lost.

## The coverage reviewer

Reads every deck and every card. Runs the gate searches of `FORM.md` and the searches of each deck again, and searches independently. Reports every instance with no card, every instance with two, every file of `CHUNKS.md` in no deck, and any file under "no search names" that does need a change.

## Report

One line first: that `python-form.md` was read in full, and its last line quoted. Then each finding: the card, the file and line, the rule if one is broken, what is wrong, both sides quoted, the command and its output, and the correction. Findings that would stop the build come first. Then the cards that pass, by number.

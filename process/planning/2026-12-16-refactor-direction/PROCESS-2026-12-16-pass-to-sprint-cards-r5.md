# CHECKLIST: turning a pass into sprint cards, reviewing them, and building them

*2026-12-17, round 5; corrected 2026-12-19 (G1: every test of the app, not the Python suites alone). A session new to this work starts at `RUNBOOK.md`. Supersedes `PROCESS-2026-12-16-pass-to-sprint-cards-r4.md`. Round 5 records how pass 1 was actually run: how the work is split among writers, the brief each agent receives, how the review is split, how builders run in order or side by side, how a pass closes, and the rule that a pass is done only when every file in it is carded and built. It serves `PLAN-2026-12-16-refactor-direction-r4.md` and is worked once per pass, in order. A session that has `RUNBOOK.md` and what it names can run a pass.*

*No program writes, lays out or fills any part of a card. Search commands (`grep`, `find`, `git grep`, an `ast` scan) are tools the writers and reviewers use and record.*

## What went wrong before, and the item that prevents it

| What happened | Prevented by |
| --- | --- |
| A script assigned files to cards by directory prefix (2026-12-15) | K3, B1 |
| One card touched 39 paths and broke an import (2026-12-15) | C3 |
| One supervisor took a whole pass, cut its reading short, laid cards out by script and started helper agents (2026-12-16) | K1–K4, S1 |
| A deck recorded finding counts in place of passing checks and dropped tests | C11, C12 |
| Every card ran every project-wide check; a "dry run" built the whole deck to check it (2026-12-16) | C8, direction 25 |
| A single writer ran out of context after 44 of 131 cards | S1, S2 |
| Pass 1 was reported built when only its first half was carded (2026-12-17) | S0, G0 |
| A card written in parallel quoted a line another card had already changed (card 211) | S4, E5 |
| One change repeated over many files was counted as 60 cards, two files each (2026-12-20) | C3, B3 |
| Five writers went on from a summary of their context and did not read the standard again (2026-12-20) | T1a |
| Pass 3 was closed on the Python suites; the app's own tests then found two live tools missing, an app that would not start after a crash, and compaction that lost a message (2026-12-19) | G1, G1a |

## Who does what

- **Architect.** Nothing starts without the Architect's approval: not the card-writing for a pass, not the build.
- **Supervisor.** One session. It splits the pass (S), writes the briefs from the forms below, starts the writers, checks their transcripts, splits and starts the review, corrects or returns findings, starts the builders, merges, closes the pass, and reports. It changes card text only to correct a reviewed finding, by hand.
- **Writer.** A fresh agent on a model at least as capable as the supervisor's (Opus). Writes the cards for one group of files. Starts no other agent.
- **Reviewer.** A fresh agent (Opus). Checks cards against the code. Changes nothing.
- **Builder.** A fresh agent (Sonnet). Carries out cards exactly as written, runs each card's checks, commits one card at a time.

## K — Rules for every writer

- [ ] **K1.** One writer per group of files (S1), started by the supervisor.
- [ ] **K2.** A writer never starts another agent of any kind.
- [ ] **K3.** No program writes, assembles, lays out or fills any part of a card, and no script edits a card file. Every old and new line is read from the real file by the writer. A probe on a small file the writer types, to learn how a tool behaves, is allowed and recorded in the inventory; it never supplies card text.
- [ ] **K4.** A file a card changes is read in full before the card is written. A file a card only cites for one fact may be read at that fact; the inventory names the file and the lines read.

## P1 — Approval to begin the pass (Architect)

- [ ] **P1.** The Architect approves starting card-writing for the pass.

## F — Before the run (supervisor), in order

- [ ] **F1. Standards in force.** `standards/python-form.md` is complete: every rule with its source, its check and its example. Every brief (writer, reviewer, builder) begins by telling the agent to read it in full. The supervisor checks in each transcript that the agent's first Read is that file, with no line range, and that the result ends with the file's last line. An agent whose transcript does not show that is stopped, its work is not used, and a fresh one starts.
- [ ] **F2. Context verified.** One agent's transcript shows the standards text in its context before any writer starts.
- [ ] **F3. The process is looked up, not invented.** Check scope, review count and gate timing follow established practice (direction 25): each card checks what it changes; the review runs once; the full gates run once at the close; execution is the test.
- [ ] **F4. The project's form, filled.** `standards/python-form-template.md` filled for the project as `FORM-<project>.md`: the full target tree, every module and name placed by a rule's text or a code fact, nothing decided by the supervisor's reasoning. What no rule or fact decides goes to the Architect. For substrate it is `FORM-substrate.md`. The structure test reads its tree of `src/substrate`, and the commit hook runs that test, so the tree is never changed ahead of the code: the modules the pass adds, renames or removes are listed under a heading of their own, and the card that makes such a change also changes its line of the tree, in the same commit. That line does not count toward the card's two files. A tree for a folder outside `src/substrate` is written there at once.
- [ ] **F5. The form checked independently.** An agent that did not write it checks every line against the rules and the source, including import cycles and layers. Corrections are made in the body, never appended. Repeat until the check finds nothing that breaks the code.
- [ ] **F6. Tool checks installed first.** The ruff rules of `standards/python-form.md` and the structure test (`standards/test_structure_template.py`, reading the form's target tree) are installed before the first card. Both have been in `pyproject.toml`, the commit hook and CI since pass 1. A code still off for a folder is named there in `per-file-ignores`; the card that finishes the last module of that folder takes the ignore out.
- [ ] **F7. A fixed start.** The run starts on a fresh branch from a named commit, and is timed. A run that ends wrong is replaced by a new run from the same commit with its inputs corrected, not patched.

## T0 — The target is right before anything is carded (supervisor)

- [ ] **T0.** Before any writer starts, the supervisor checks the plan's target for the pass against established practice, looked up, not reasoned out: each module's home, each package's shape, each name. A target the established practice does not support is corrected in the plan first. Card writers do not choose where anything goes; the plan fixes it.

## S — Split the pass among writers (supervisor)

- [ ] **S0.** List every file the pass covers, by command (`git ls-files` over the plan's scope for the pass), with the count. Write the list in `pass-N/CHUNKS.md`. The pass is complete only when every file on this list has been carded and built (G0). Every report names which part of the list is carded and built and which is not.
- [ ] **S1.** Split the list into groups, one per writer: one package, or a named set of folders, small enough that one writer reads every file in full with room to write its cards: 35 files at the most, and fewer where they are long, because the kit, the plan and the standard the writer reads first already take about 170,000 tokens. Name each group by its folders and file count.
- [ ] **S2.** Give each group its own block of card numbers and its own deck file, `pass-N/DECK-<group>.md`. Blocks do not overlap. A writer that needs more numbers than its block stops at the block's end and lists the remaining cards as rows.
- [ ] **S3.** Start all writers of the pass at once when their groups are independent; start them in order when a group's cards must quote files as an earlier group leaves them.
- [ ] **S4.** Cards that overflow a block, and cards that retarget files in another group, get numbers in a fresh range above every block, so they run after the cards already written for those files. Their writer reads those earlier cards and quotes each file as they leave it.
- [ ] **S5.** When every writer has reported, collect their unwritten rows and gaps (files with no description, importers not read, cross-group items) and start writers for them under S4, until no row is unwritten.

## A — Inventory (each writer, for its group)

- [ ] **A1.** Copy each concern of the pass from the plan into the deck file.
- [ ] **A2.** For each concern, run a search and record the exact command, the commit, and its output.
- [ ] **A3.** List every instance: path, line, what is there.
- [ ] **A4.** Read the code for instances the search could not find; list each and how it was found.
- [ ] **A5.** Order the instances leaves first by the import graph.
- [ ] **A6.** List in a "Cross-package" section every file outside the group that a card changes, and every line in the group that imports a module another group may move.

## B — Cut the cards (each writer)

- [ ] **B1.** Write every card by hand, one at a time.
- [ ] **B2.** Give every instance exactly one card, and, once the new homes exist, every file exactly one card: a `finish` card makes every change the file needs (imports, package face, docstring, errors, constants), so no later card quotes a file an earlier one changed.
- [ ] **B3.** Where a change differs from file to file and touches more than two, cut it into a chain so the code works after every card. The same change repeated is not cut (C3):

| Kind | What it does | Files |
| --- | --- | --- |
| move | puts a module or name at its new place; the old place re-exports it | the new file, and the old file reduced to its re-export |
| retarget | changes importers from the old place to the new | at most two importers |
| fold | moves one concept into the part it belongs to | the source and the destination |
| add | adds a new public form beside the old one | the module and its test |
| finish | brings a module to the form: every change that module needs, at once | at most two modules |
| remove | deletes an old place once nothing imports it | the file removed, and at most one other |
| docstring | replaces a module docstring with one plain sentence | at most two files |

- [ ] **B4.** Write the deck file: inventory, the card table (number, slug, kind, files, prerequisites), coverage (every instance to its card), gaps in the plan that were filled, each with its ground.
- [ ] **B5.** Execute the plan. Fill only the gaps it leaves to execution (private module names within a part, card order, pass-3 APIs) on the directions, the plan and sdd-kit-3, and record it. Never choose where a module goes; if the plan does not say, stop and report it to the supervisor.

## C — Check each card (each writer)

Each card is `pass-N/cards/sprint-NNN-<slug>.md`, from `sdd-kit-3/templates/SPRINT_CARD.md`.

- [ ] **C1.** The scope names one change and one property that can be checked.
- [ ] **C2.** Every template section is filled. A behavior-preserving card's signal contract reads "none — behavior-preserving".
- [ ] **C3.** One concept, and at most two files whose code the card changes by hand. The same change repeated over many files is one card, however many they are: a move, a rename, an import, a repeated function that goes to one home. The card gives the command or the program that makes it, the list of files it changes, and the assertion that nothing is left (direction 25).
- [ ] **C4.** The card gives every fact the builder needs: paths, names, line numbers, exact old and new lines.
- [ ] **C5.** No created path collides with the tree as it will stand when the card runs.
- [ ] **C6.** Every file, test and command named exists when the card runs, or a prerequisite creates it.
- [ ] **C7.** Every content assertion runs with `grep`, `sh -c`, `test` or `python -c` in under a minute.
- [ ] **C8.** The card checks what it changes: the tests that cover the changed files, `ruff check` and `ruff format --check` on the changed files, and `mypy` on changed files under `src/substrate`, with `uv run --locked --extra dev --python 3.12`. `lint-imports` only when the card changes the import contracts. On each module the card finishes (no later card changes its form): `pytest tests/test_structure.py`, and, where the pass turns a code on, `ruff check --isolated --line-length 100 --target-version py312 --select <the codes> <module>`, which no ignore hides. The full suite, conformance and the run records run once, at the close (G).
- [ ] **C9.** A card that changes a run record by design says which and why.
- [ ] **C10.** The template's self-review checklist is ticked.
- [ ] **C11.** Every check passes only on exit 0, never on a count of findings.
- [ ] **C11a.** A check that something is not there is run once on today's code, where the thing still stands, and fails there. On this machine `git grep -E` does not know `\b`, `\s` or `\w`, and plain `grep` has no `-P`; both then find nothing, and the check passes whatever the code holds. `git grep -nP` works.
- [ ] **C12.** No card removes or skips a test, except a test that names a path the card itself moves; the card says which and why.
- [ ] **C13.** Where an earlier-numbered card changes the same file, the card quotes the file as that card leaves it and names it as a prerequisite.

## T — Transcript check (supervisor, once per writer)

- [ ] **T1.** In each writer's session transcript: every card file was written with Write or Edit, and no shell or script command wrote to any card file. Search every shell command that names a card file (`sprint-NNN`), from any folder, for `sed -i`, `perl -pi`, `write_text`, `open(…, "w")`, `>` and `tee`; a command run from inside `cards/` names the file without the folder. Any card a script touched is rewritten whole with Write.
- [ ] **T1a.** If the agent's context was summarized while it worked (`isCompactSummary` in the transcript), its next Reads are the standard and the documents of its brief, in full. If they are not, it reads them, and then reads again every card it wrote after the summary and corrects it by hand.
- [ ] **T2.** Every file a card changes was read in full (a Read with no line range). Files read with `sed` or `grep` are only files cited for one fact.

## R — Review (reviewers, split by the supervisor)

Split the review: one reviewer per slice of whole groups, up to about 50 cards, so that no chain of dependent cards is cut between two reviewers, for R1, R4, R5, R6 and R8; and one reviewer over the whole deck for R2 and R3. All run at once. Each reads the directions, the plan, this checklist, `sdd-kit-3/AGENTS.md`, the card template and the deck files; then for each card in its slice, the card, every earlier card that changes the same files, and every file the card changes, in full.

The direction is fixed: no other design, no change of wording that is not a correction of a fact, no citing the existing code or specs as a reason to change a card. Every finding comes with the command run and its output. A reviewer applies no card to any tree.

- [ ] **R1. References.** Every path, symbol, line number, test, command and card number exists and is what the card says, in the tree as earlier cards leave it.
- [ ] **R2. Missed instances.** Rerun every inventory search; search independently; every instance has a card.
- [ ] **R3. Double coverage.** No instance has two cards.
- [ ] **R4. Size.** One concept per card, and its files as C3 says. A repeated change cut into many cards is a finding too.
- [ ] **R5. Chains.** Prerequisites leave the tree each card expects; no card edits a file not yet there, removes an import still used, or creates a colliding path; new text imports without a cycle.
- [ ] **R6. Contracts.** Every assertion and command runs as written, tests what it claims, passes only on exit 0; no test removed except under C12.
- [ ] **R7.** A reviewer that finds nothing says so.
- [ ] **R8. The code itself.** Each function, class and test a card writes or rewrites is read against rules 11 to 21 of `standards/python-form.md` and their right examples. A finding names the rule, quotes the line, and gives the code as the rule would have it. Moved code that the card does not change is not judged here.

The review runs once. The supervisor corrects each finding by hand, or returns the findings to a writer, and checks each correction against the finding it answers. Corrected and new cards are not reviewed again: the build is their test (E4, E5).

- [ ] **R9.** The supervisor writes `pass-N/BUILD-ORDER.md`: the groups in the order they are built, each with its cards in order, and which repository a card is committed in.

## P2 — Approval to build (Architect)

- [ ] **P2.** The supervisor reports the deck: card count, the findings and their corrections, what each group holds. The Architect approves the build.

## E — Build (builders, started by the supervisor)

- [ ] **E0.** All building runs in git worktrees. The folders `Agent Orchestration/substrate` and `Agent Orchestration/substrate-ui` keep working code throughout: substrate-ui installs from the first and its commit checks read it.
- [ ] **E1.** A chain of cards that depend on each other runs in the order `BUILD-ORDER.md` gives, on the run's branch, one builder per stretch of the chain.
- [ ] **E2.** Cards whose files no other unbuilt card touches, and whose prerequisites are built, run side by side: one builder per range, each in its own worktree on its own branch from the run's branch (`git worktree add -b pass<N>-<range> <scratch path> <commit>`). The supervisor merges the branches into the run's branch when all finish, removes the worktrees and branches, and runs any check that holds only after the merge.
- [ ] **E3.** A builder reads `sdd-kit-3/AGENTS.md` once, then for each card: the card and its context files; makes the edits exactly; runs every assertion and command from the repository root, each path as its own argument; commits only the card's files as "pass N, card NNN: <scope line>" through the pre-commit hook, with no attribution; then the next card.
- [ ] **E4.** A builder stops at the first card whose old block does not match or whose check fails, restores the tree to the last commit, and reports the card, the step and the output. It fixes nothing.
- [ ] **E5.** The supervisor diagnoses a stop. If the card is wrong, the supervisor corrects it by hand, commits the correction, and resumes the builder at that card, pointing it at the corrected card on the run's branch. If a card fails twice, a writer cuts it smaller and the new cards go through C and R.
- [ ] **E6.** Each builder reports every card's commit and test line, and every place it departed from a literal reading.

## G — Close the pass (supervisor)

- [ ] **G0.** Every file on the S0 list has been carded and built. If not, the pass is not closed; the report names the files left.
- [ ] **G1.** On the run's branches after the last merge, run every check in `RUNBOOK.md`, "Every test", once, on the finished code of both repositories: substrate's checks and full suite; substrate-ui's suite, the live-model tests, the web tests, every gate and check of the gate index, the conversations with a model, and the built app. The index's entries of kind `measurement` are not run. Each command exits 0, but for a failure the runbook names as this machine's. `CLOSE.md` names any that did not run, and the pass is not closed while one that can run has not.
- [ ] **G1a.** A failure is mended before anything runs again: find the cause in the code, write the test that shows it, mend it, run the tests that cover it. G1 runs again only when no known fault is left.
- [ ] **G2.** The pass's gate from the plan holds.
- [ ] **G3.** Write `pass-N/CLOSE.md`: each command, its exit code and the tail of its output; the cards built; the test count before and after, with the reason for any change.
- [ ] **G4.** Report to the Architect what the pass changed, in terms of the plan.
- [ ] **G5.** Bring `RUNBOOK.md`, "Where it stands", up to date, and commit it with `CLOSE.md`.

## The briefs

Every agent gets its brief in one form, with the same parts in the same order. The supervisor fills every `<…>` and changes nothing else. What belongs to one group alone goes under "Your work" and nowhere else. `P` is this folder, as a full path; `<root>` is the one `RUNBOOK.md` gives. Every path in a brief is a full path.

| Part | What it says |
| --- | --- |
| 1. The standard | the first thing the agent reads (F1) |
| 2. Who you are | the role, the pass, the repositories and their branch, the folders never touched |
| 3. Your files | the planning folder, the group, the card numbers, the files it may write |
| 4. Rules | what it may not do, and whom it may message |
| 5. Read in full first | the documents in order, the earlier decks and cards by name, then its own files |
| 6. How the work is judged | the standard, the plan, and nothing lost |
| 7. Your work | what this group does, with what earlier groups left to it |
| 8. Checks | what each card runs (C8), with the commands of its repository |
| 9. Report | what the last message holds |

In the call itself: a name that says the group (`writer-<group>`, `reviewer-<slice>`, `builder-<chain>`), the model (Opus for writers and reviewers, Sonnet for builders), and no setting that lets it start other agents.

**Writer.**

> Read `<root>/standards/python-form.md` in full, before anything else: all 21 rules and every example, in one Read with no line range.
>
> You are a card-writing supervisor for pass `<N>` of a refactor of the Python library `substrate` and the app `substrate-ui`. Repositories: `<root>/worktrees/pass<N>/substrate` and `<root>/worktrees/pass<N>/substrate-ui`, both at the head of `pass<N>`. Never touch the folders `substrate` and `substrate-ui` directly under `<root>`.
>
> Planning folder P: `<P>`. Your files: the group `<group>` of `P/pass-<N>/CHUNKS.md`, `<count>` files, in `<repository>`. `<Where a group has two writers: which folders are yours, who has the rest, and which of their cards run before yours.>` Your card numbers: `<block>`. Your cards: `P/pass-<N>/cards/sprint-NNN-<slug>.md`. Your deck file: `P/pass-<N>/DECK-<group>.md`. You write nothing else. If the group is more than you can read and card well, stop at a card that leaves the tree working, and list the rest as rows (S2); never shorten the reading.
>
> Rules: checklist K of `P/PROCESS-2026-12-16-pass-to-sprint-cards-r5.md`. No source edits, no commits, no BLACKBOARD. Apply no card to any copy of the tree, in the scratch folder either; a small probe you type yourself, to learn how a tool or a part behaves, is allowed and named in the deck (K3). Start no other agent of any kind. No program or script writes, fills or edits any part of a card, not even a typing mistake: every card is written by hand with Write or Edit. Message no writer but `<names, or "none">`. Do not close or start any running Substrate app.
>
> Read in full first: in P, `RUNBOOK.md`, `DIRECTIONS-2026-12-16.md`, `PLAN-2026-12-16-refactor-direction-r4.md` (pass `<N>`), the checklist (K, A, B, C), `FORM-substrate.md`, `FORM-substrate-ui.md`, `pass-<N>/CHUNKS.md`; `<root>/standards/python-form-template.md`; all of `<root>/sdd-kit-3/` except `_prior-2026-10-29/`; `<for the app: in substrate-ui's WORKING_AGREEMENT.md the rules (Comments, Tone canon, Build and verification commands, Observation contract environment) and every row that names a file you change>`; the decks `<by name>`, and in every other deck the lines that name your group; and every earlier card that changes a file you change, which you quote as it leaves it. Then all your files, in full, with Read and no line range. If your context is summarized while you work, read the standard and these documents again, in full, before you go on, and say in your report at which card it happened.
>
> Every function, class and test you write in a card meets rules 11 to 21 and looks like their right examples; name in the card the existing parts it uses (rule 12). The plan and the forms fix every place and name: choose none. Where they do not say, stop on that point and report it. A refactor never removes functionality: `<what this group does today that must stay: its commands, routes, answers, records, defaults, checks>` stays as it is today, whether or not anything calls it; no default changes and no check becomes stricter or looser. A difference you cannot avoid is named in the deck. No test goes but one that names a path the card moves (C12).
>
> Your work: `<what the plan and the forms ask of this group, and what earlier decks left to it>`.
>
> C8 in this repository: each card runs `<the linter, the formatter, the type check, the import contracts, the hook's checks that its files touch, and the tests that cover what it changes, each as its command>`.
>
> Work A, B and C for your files. Report: cards written, instances found, cross-package items, anything not done.

**Reviewer (slice).**

> Read `<root>/standards/python-form.md` in full, before anything else: all 21 rules and every example, in one Read with no line range.
>
> You review sprint cards of pass `<N>` of a refactor of the Python library `substrate` and the app `substrate-ui`, for correctness. Repositories: `<root>/worktrees/pass<N>/substrate` and `<root>/worktrees/pass<N>/substrate-ui`, both at the head of `pass<N>`. Never touch the folders `substrate` and `substrate-ui` directly under `<root>`.
>
> Planning folder P: `<P>`. Your cards: `<first>`–`<last>`, of the groups `<groups>`, in `P/pass-<N>/cards/`.
>
> Rules: you change nothing. The one file you write is your report, `<scratch>/review/pass-<N>/<name>.md`. No commits, no BLACKBOARD. Apply no card to any tree. Start no other agent of any kind. Message no other agent. The direction is fixed: no other design, no change of wording that is not a correction of a fact.
>
> Read in full first: in P, `RUNBOOK.md`, `DIRECTIONS-2026-12-16.md`, `PLAN-2026-12-16-refactor-direction-r4.md` (pass `<N>`), the checklist (C, R), `FORM-substrate.md`, `FORM-substrate-ui.md`; `<root>/sdd-kit-3/AGENTS.md` and `<root>/sdd-kit-3/templates/SPRINT_CARD.md`; the decks `<by name>`. Then for each card: the card, every earlier card that changes the same files, and every file it changes, in full. If your context is summarized while you work, read the standard and these documents again, in full, before you go on, and say in your report at which card it happened.
>
> A refactor never removes functionality. A card that drops what a person or a program can do today, changes a default, a result or an output, or makes a check stricter or looser, is a finding, unless the plan or the form names the change.
>
> Your work: R1, R4, R5, R6 and R8 for each card. `<What the decks of this slice ask a reviewer to confirm.>`
>
> Report: each finding with the card, the file, the line, what is wrong, both sides quoted, and the command run with its output. One line for each card that passes. Say so if you find nothing. Your last message holds the number of findings and the findings that would stop a builder or lose something; the file holds them all.

**Reviewer (coverage).**

> The brief of the slice reviewer, with these parts in place of its own. Your cards: the whole deck of pass `<N>`. Read in full, besides the same documents: `pass-<N>/CHUNKS.md`, every deck file and every card. Your work: R2 and R3. Rerun every inventory search and search independently. Report every instance and every file of `CHUNKS.md` with no card, and every instance with two.

**Builder.**

> Read `<root>/standards/python-form.md` in full, before anything else: all 21 rules and every example, in one Read with no line range.
>
> You are a builder for pass `<N>` of a refactor of the Python library `substrate` and the app `substrate-ui`. Repository: `<worktree>`, on branch `<branch>` at `<commit>`. Never touch the folders `substrate` and `substrate-ui` directly under `<root>`.
>
> Planning folder P: `<P>`. Your cards: `<first>`–`<last>`, in `P/pass-<N>/cards/`, one at a time in the order `P/pass-<N>/BUILD-ORDER.md` gives.
>
> Rules: checklist E3 and E4 of `P/PROCESS-2026-12-16-pass-to-sprint-cards-r5.md`. Type each card's text exactly; where a card leaves wording or code to you, it meets the standard. If a card's own new code breaks a rule, stop at that card and report it (E4). No BLACKBOARD. No push and no merge. Never skip the commit hook. Start no other agent of any kind. Do not close or start any running Substrate app.
>
> Read in full first: `<root>/sdd-kit-3/AGENTS.md`, once. Then for each card: the card and its context files. If your context is summarized while you work, read the standard and these documents again, in full, before you go on, and say in your report at which card it happened.
>
> Your work: carry out each card exactly as written, run every assertion and command it names, and commit it by itself as "pass `<N>`, card NNN: `<scope line>`", with no attribution. Then the next card.
>
> Report: each card's commit and test line, every departure from a literal reading, and any failure in full.

**A later message to an agent** says what was taken, then each point by number with the rule that settles it, what to change by hand, and what to report. It opens no new subject.

## Layout

```
process/planning/2026-12-16-refactor-direction/
  RUNBOOK.md
  DIRECTIONS-2026-12-16.md
  FORM-substrate.md
  PLAN-2026-12-16-refactor-direction-r4.md
  PROCESS-2026-12-16-pass-to-sprint-cards-r5.md
  pass-N/
    CHUNKS.md
    DECK-<group>.md
    BUILD-ORDER.md
    cards/sprint-NNN-<slug>.md
    CLOSE.md
  superseded/          replaced rounds; read by nobody who does the work
```

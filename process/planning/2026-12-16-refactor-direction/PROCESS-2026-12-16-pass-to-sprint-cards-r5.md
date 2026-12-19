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
- [ ] **B3.** Where a change touches more than two files, cut it into a chain so the code works after every card:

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
- [ ] **C3.** At most two files change, and one concept.
- [ ] **C4.** The card gives every fact the builder needs: paths, names, line numbers, exact old and new lines.
- [ ] **C5.** No created path collides with the tree as it will stand when the card runs.
- [ ] **C6.** Every file, test and command named exists when the card runs, or a prerequisite creates it.
- [ ] **C7.** Every content assertion runs with `grep`, `sh -c`, `test` or `python -c` in under a minute.
- [ ] **C8.** The card checks what it changes: the tests that cover the changed files, `ruff check` and `ruff format --check` on the changed files, and `mypy` on changed files under `src/substrate`, with `uv run --locked --extra dev --python 3.12`. `lint-imports` only when the card changes the import contracts. On each module the card finishes (no later card changes its form): `pytest tests/test_structure.py`, and, where the pass turns a code on, `ruff check --isolated --line-length 100 --target-version py312 --select <the codes> <module>`, which no ignore hides. The full suite, conformance and the run records run once, at the close (G).
- [ ] **C9.** A card that changes a run record by design says which and why.
- [ ] **C10.** The template's self-review checklist is ticked.
- [ ] **C11.** Every check passes only on exit 0, never on a count of findings.
- [ ] **C12.** No card removes or skips a test, except a test that names a path the card itself moves; the card says which and why.
- [ ] **C13.** Where an earlier-numbered card changes the same file, the card quotes the file as that card leaves it and names it as a prerequisite.

## T — Transcript check (supervisor, once per writer)

- [ ] **T1.** In each writer's session transcript: every card file was written with Write or Edit, and no shell or script command wrote to any card file. Search every shell command that names a card file (`sprint-NNN`), from any folder, for `sed -i`, `perl -pi`, `write_text`, `open(…, "w")`, `>` and `tee`; a command run from inside `cards/` names the file without the folder. Any card a script touched is rewritten whole with Write.
- [ ] **T2.** Every file a card changes was read in full (a Read with no line range). Files read with `sed` or `grep` are only files cited for one fact.

## R — Review (reviewers, split by the supervisor)

Split the review: one reviewer per slice of whole groups, up to about 50 cards, so that no chain of dependent cards is cut between two reviewers, for R1, R4, R5, R6 and R8; and one reviewer over the whole deck for R2 and R3. All run at once. Each reads the directions, the plan, this checklist, `sdd-kit-3/AGENTS.md`, the card template and the deck files; then for each card in its slice, the card, every earlier card that changes the same files, and every file the card changes, in full.

The direction is fixed: no other design, no change of wording that is not a correction of a fact, no citing the existing code or specs as a reason to change a card. Every finding comes with the command run and its output. A reviewer applies no card to any tree.

- [ ] **R1. References.** Every path, symbol, line number, test, command and card number exists and is what the card says, in the tree as earlier cards leave it.
- [ ] **R2. Missed instances.** Rerun every inventory search; search independently; every instance has a card.
- [ ] **R3. Double coverage.** No instance has two cards.
- [ ] **R4. Size.** At most two files and one concept per card.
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

The supervisor gives each agent the brief below, filled in. Nothing else.

**Writer.**

> Read `../standards/python-form.md` in full, before anything else: all 21 rules and every example, in one Read with no line range.
> You are a card-writing supervisor for pass N of a refactor of the Python library `substrate`. Repository: `<path>` at `<commit>`. Your files: `<folders, with count>`. Your card numbers: `<block>`. Your deck file: `pass-N/DECK-<group>.md`.
> Rules: checklist K of `PROCESS-…-r5.md`. No source edits, no commits, no `process/BLACKBOARD.md`. Apply no card to any copy of the tree.
> Read in full first: the directions, the plan (pass N), this checklist (K, A, B, C), all of `sdd-kit-3/` except `_prior-2026-10-29/` (direction 18), `pass-N/CHUNKS.md`, the gaps filled in the pass's earlier decks, and every earlier card that changes a file you change. Then all your files, in full.
> Every function, class and test you write in a card meets rules 11 to 21 and looks like their right examples; name in the card the existing parts it uses (rule 12).
> Work A, B and C for your files. Report: cards written, instances found, cross-package items, anything not done.

**Reviewer (slice).**

> Read `../standards/python-form.md` in full, before anything else: all 21 rules and every example, in one Read with no line range.
> You review sprint cards `<first>`–`<last>` for correctness and change nothing. Read in full first: the directions, the plan, this checklist (R), `sdd-kit-3/AGENTS.md`, the card template, the deck files. For each card: read it, every earlier card that changes the same files, and every file it changes, in full. Check R1, R4, R5, R6, R8. Report each finding with card, file, line, what is wrong, both sides quoted, and the command run with its output. One line per card that passes.

**Reviewer (coverage).**

> Read `../standards/python-form.md` in full, before anything else: all 21 rules and every example, in one Read with no line range.
> You review the whole deck for R2 and R3 and change nothing. Read in full first: the directions, the plan, this checklist (R), `CHUNKS.md`, every deck file and every card. Rerun every inventory search; search independently; report every instance with no card, and every instance with two.

**Builder.**

> Read `../standards/python-form.md` in full, before anything else: all 21 rules and every example, in one Read with no line range.
> You are a builder. Carry out sprint cards `<first>`–`<last>`, one at a time in the order `pass-N/BUILD-ORDER.md` gives, exactly as written, in `<repository or worktree>` at `<commit>`. Read `sdd-kit-3/AGENTS.md` in full once. Type the card's text exactly; where a card leaves wording or code to you, it meets the standard. If the card's own new code breaks a rule, stop at that card and report it (E4). Work checklist E3 and E4 of `PROCESS-…-r5.md`. Do not write `process/BLACKBOARD.md`. Do not push or merge. Report each card's commit and test line, every departure from a literal reading, and any failure in full.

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

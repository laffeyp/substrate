# CHECKLIST: turning a pass into sprint cards, and reviewing them

*2026-12-16, round 4. Supersedes `superseded/PROCESS-2026-12-16-pass-to-sprint-cards-r3.md`. Round 4 sizes chunks by everything a supervisor must read, requires every file a card changes to be read in full. It serves `PLAN-2026-12-16-refactor-direction-r4.md` and is worked once per pass, in order.*

*Nothing in this checklist is done by a program. The supervisor and the reviewer do every item by hand. Search commands (`grep`, `find`) are tools they use and record so the next person can repeat the search.*

## What the last attempt got wrong, and the item that prevents it

| What happened (2026-12-14 to 12-15) | Prevented by |
| --- | --- |
| A script, `compose_sprint_cards_r3.py`, assigned files to cards by directory prefix | B1: the supervisor writes every card by hand |
| CR-010 named 17 paths, touched 22 more, and broke `import substrate.bus.history.event_encoding` | C3: at most two files and one concept per card |
| CR-010's file list put `event/` and `bus/` packages beside `event.py` and `bus.py` | C5 and R5: every created path checked against the tree |
| Cards named test files under `tests/core/` that did not exist | C6 and R1: every named test, command and file checked to exist |
| Cards were cut from a grammar, not from the code | A1: cards come from the inventory of the real code |
| One supervisor took a whole pass, cut its reading short, laid out cards and produced import edits by script, and started helper agents (2026-12-16) | K1–K4, A0, R8–R10 |
| The first pass-1 deck recorded finding counts in place of passing checks and dropped four tests | C11, C12 |
| Planning was rebuilt again and again instead of moving code | the one-pass-at-a-time order above |

## Who does what

- **Card-writing supervisor.** A separate session, on a model of equal or higher capability than the reviewing supervisor's, started fresh for each pass. It reads in full the plan, this checklist, the whole of `sdd-kit-3/` (every file except `_prior-2026-10-29/`), `process/WORKING_AGREEMENT.md` and the code the pass covers. It works checklists A, B and C, and answers builder questions about its cards.
- **Reviewing supervisor.** Works checklist R on the deck. It changes nothing in the cards; it returns findings to the card-writing supervisor until the review finds nothing. Then it stops and reports to the Architect. After the Architect approves, it dispatches the cards one at a time, grades each (checklist E), and closes the pass (checklist G).
- **Architect.** Nothing starts without the Architect's approval: not the card-writing for a pass, and not the dispatch of its cards.
- **Builder.** Receives `sdd-kit-3/AGENTS.md` and one card, nothing else (`process/WORKING_AGREEMENT.md`, builder context). Does the card and returns the Signal Report. Asks when a fact is missing; decides nothing the card does not state.

## K — Rules every card-writing supervisor works under

- [ ] **K1.** One supervisor per chunk (see A0), started fresh by the reviewing supervisor, each visible to the Architect.
- [ ] **K2.** A supervisor never starts another agent of any kind: no subagent, fork, helper or parallel worker. What another agent knows cannot be checked.
- [ ] **K3.** No program writes, assembles, lays out or fills any part of a card. Every old and new line a card gives is read from the real file by the supervisor, not copied from a program's output or a scripted edit. A probe on a small file the supervisor types, to learn how a tool behaves, is allowed and is recorded in the inventory; it never supplies card text.
- [ ] **K4.** The supervisor reads every file of its chunk in full before writing any card, and lists each file read in the chunk's inventory. A file a card changes is read in full. A file a card only cites for one fact may be read at that fact; the inventory names the file and the lines read.

## Approval to begin the pass (Architect)

- [ ] **P1.** The Architect approves starting card-writing for this pass. The card-writing supervisor does not start before it.

## A — Inventory the pass (card-writing supervisor)

- [ ] **A0.** (Reviewing supervisor, before any card-writing.) Cut the pass into chunks. A chunk is a set of files small enough for one supervisor to read in full: one package, or a fixed list of files. A chunk is sized by every file its supervisor must read in full, including the files outside its packages that its changes force (importers, tests, `pyproject.toml`), and holds at most about 40 cards. Write the chunk list, with every file of each chunk, in `pass-N/CHUNKS.md`. Every file the pass touches belongs to exactly one chunk.

- [ ] **A1.** For each concern the pass covers, copy its wording from the plan into `pass-N/INVENTORY.md`.
- [ ] **A2.** For each concern, decide how to find every instance in the code, run the search, and write down the exact command and the commit it ran at.
- [ ] **A3.** List every instance found: path, line, and what is there. Leave none out because it seems minor.
- [ ] **A4.** Read the code around the concern for instances the search could not find; list each, with how it was found.
- [ ] **A5.** Order the instances by the import graph, leaves first: a module before the modules that import it. Write down how the order was worked out.

## B — Cut the cards (card-writing supervisor)

- [ ] **B1.** Write every card by hand, one at a time.
- [ ] **B2.** Give every instance in the inventory exactly one card.
- [ ] **B3.** Where a change touches more than two files, cut it into a chain so the code works after every card:

| Kind | What it does | Files |
| --- | --- | --- |
| move | puts a module or name at its new place; the old place re-exports the new one | the new file, and the old file reduced to its re-export |
| retarget | changes importers from the old place to the new | at most two importers |
| fold | moves one concept into the part it belongs to | the source and the destination |
| add | adds a new public form beside the old one (pass 3) | the module and its test |
| remove | deletes an old place or form once nothing imports it | the file removed, and at most one other |

- [ ] **B4.** Write `pass-N/DECK.md`: every card in order, with its kind, its files and its prerequisites, and a table mapping every inventory instance to its card.

## C — Check each card before it enters the deck (card-writing supervisor)

Each card is `pass-N/cards/sprint-NNN-<slug>.md`, from `sdd-kit-3/templates/SPRINT_CARD.md`.

- [ ] **C1.** The scope is one paragraph naming one change and one property that can be checked.
- [ ] **C2.** Every section of the template is filled in: prerequisites, context_files, the signal contract, the artifact contract (files created, files modified, content assertions, command exit codes), the observation contract, done criteria. For a behavior-preserving card, the signal contract reads "none — behavior-preserving" and states that no tag in `process/signals/current.json` changes.
- [ ] **C3.** At most two files change, and one concept. A test file counts only if the card creates or changes it.
- [ ] **C4.** The card gives the builder every fact it needs: paths, names, line numbers, the exact old and new lines. It asks the builder to decide nothing.
- [ ] **C5.** Every path the card creates is checked against the tree as it will stand when the card runs. Nothing collides with an existing file or package.
- [ ] **C6.** Every file, test and command the card names exists when the card is dispatched, or a prerequisite card creates it.
- [ ] **C7.** Every content assertion can be checked with `grep` or `python -c` in under a minute.
- [ ] **C8.** The card's commands check what the card changes: the tests that cover the changed files, named by real path, and `ruff check`, `ruff format --check` and `mypy` on the changed files, run with `uv run --locked --extra dev --python 3.12`. The full suite, `lint-imports`, conformance and the run records run once, at chunk close (G).
- [ ] **C9.** If a card changes a run record by design, it says which one and why; the records themselves are compared at chunk close.
- [ ] **C10.** The template's own self-review checklist is ticked.
- [ ] **C11.** Every command in the card exits 0. A card never records a count of findings in place of a passing check.
- [ ] **C12.** No card removes or skips a test, except a test that names a file or path the card itself moves; the card says which test and why.

## R — Correctness review of the deck (reviewing supervisor)

The reviewer receives the plan's section for the pass, `pass-N/INVENTORY.md`, `pass-N/DECK.md`, every card, and read access to the tree at the commit the deck was written against. The rules of the review:

- The direction is fixed. Do not propose a different design, order, scope or alternative, or any change of wording that is not a correction of a fact.
- Do not cite the existing code or the specs as a reason to change a card.
- Do not soften, generalize, or add concerns.
- Report only the findings below, each with the command run and its output. Anything else is out of scope.

- [ ] **R1. References.** Every path, module, class, function, line number, test file, command, card id and tag in every card exists and says what the card says it does.
- [ ] **R2. Missed instances.** Rerun every inventory command. Then search with your own commands for instances of each concern that the inventory missed. Every instance found is covered by a card.
- [ ] **R3. Double coverage.** No instance is covered by more than one card.
- [ ] **R4. Size.** No card changes more than two files or more than one concept, counted from its artifact contract.
- [ ] **R5. Chains.** Each card's prerequisites produce the tree it expects. No card modifies a file that does not exist yet, removes an import another file still uses, or creates a path that collides with an existing file or package.
- [ ] **R6. Contracts.** Every content assertion and command can be run as written and tests what the card claims. Each check passes only on exit 0, never on a count of findings, and no test is removed except under C12.

The reviewing supervisor checks each card-writer's session transcript, once per writer: every file a card changes was read in full (K4), and no program wrote any card text (K3). These are not review items; the cards cannot show them.
- [ ] **R7.** If nothing is found, the review says so.

The card-writing supervisor fixes each finding in the inventory, the deck or the card, and returns the changed cards for review. Repeat until the review finds nothing. Keep each round's findings and fixes as `pass-N/REVIEW-<date>-rN.md`.

## Approval to dispatch (Architect)

- [ ] **P2.** When the review finds nothing, the reviewing supervisor stops and reports the deck to the Architect: the number of cards, the review rounds, and where the deck is.
- [ ] **P3.** The Architect approves the deck. No card is dispatched before it.

## E — Execute each card (reviewing supervisor)

- [ ] **E1.** Dispatch the cards in deck order, one at a time, each with `sdd-kit-3/AGENTS.md` and the card.
- [ ] **E2.** Grade the Signal Report against the signal, artifact and observation contracts.
- [ ] **E3.** Rerun the card's commands yourself. Commit. Mark the card closed in `pass-N/DECK.md`.
- [ ] **E4.** If a card fails twice, do not stretch it. The card-writing supervisor cuts it smaller, and the new cards go through C and R.

## G — Close the pass (reviewing supervisor)

Also run at the close of each chunk, before the next chunk's cards are carried out: the full suite, `ruff check .`, `ruff format --check .`, `mypy`, `lint-imports`, `substrate conformance --no-perf` and the run-record comparison.

- [ ] **G1.** The pass's gate from the plan holds.
- [ ] **G2.** The full test suite passes.
- [ ] **G3.** `substrate conformance --no-perf` passes.
- [ ] **G4.** The run-record comparison passes.
- [ ] **G5.** Write `pass-N/CLOSE.md` with each command, its exit code and the tail of its output.
- [ ] **G6.** Start checklist A for the next pass, against the tree as it now stands.

## Layout

```
process/planning/2026-12-16-refactor-direction/
  PLAN-2026-12-16-refactor-direction-r4.md
  PROCESS-2026-12-16-pass-to-sprint-cards-r4.md
  pass-1/
    INVENTORY.md
    DECK.md
    cards/sprint-NNN-<slug>.md
    REVIEW-<date>-rN.md
    CLOSE.md
  pass-2/ …
```

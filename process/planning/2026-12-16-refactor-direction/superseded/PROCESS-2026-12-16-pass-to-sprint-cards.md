# PROCESS: turning a pass into sprint cards, and reviewing the cards for correctness

*2026-12-16. The repeatable procedure for the refactor in `PLAN-2026-12-16-refactor-direction-r2.md`. It runs once per pass, in order: pass 1, then pass 2, and so on. A pass's cards are written in full and reviewed before any of them is dispatched. The next pass's cards are written only after the previous pass's gate holds, because each pass changes the code the next one reads.*

## What the last attempt got wrong, and the rule that prevents each

From `process/planning/2026-12-14-core-architecture-refactor/NOTE-2026-12-16-attempt-closed-bottom-up-next.md` and the BLACKBOARD entries of 2026-12-14 and 12-15:

| What happened | Rule |
| --- | --- |
| A script (`compose_sprint_cards_r3.py`) assigned files to cards by directory prefix, so each card owned a pile of paths | Cards are written by the supervisor, by hand, one at a time. A script may produce the inventory, which is facts. It never writes a card. |
| CR-010 named 17 paths, touched 22 more, and broke `import substrate.bus.history.event_encoding` | A card changes at most two files and one concept (sdd-kit-3 hard rule 6). The card's tests must pass when it closes. |
| CR-010's file list put `event/` and `bus/` packages beside `event.py` and `bus.py`, so the list itself forced a collision | The supervisor checks every created path against the tree as it will stand when the card runs. The reviewer checks it again. |
| Card sets named test files under `tests/core/` that did not exist | Every test, command and file a card names exists when the card is dispatched, or a prerequisite card creates it. The reviewer runs the check. |
| Cards were cut from a grammar instead of from the code | Cards are cut from the pass's inventory of real instances in the real code. |
| Planning was rebuilt again and again instead of moving code | One pass at a time. Its deck is written, reviewed, executed, and the gate checked, then the next pass begins. |

## Roles

- **Supervisor.** Holds the full context: the plan, this process, the inventory, the code, the BLACKBOARD, the working agreement. Writes the inventory and every card, answers builder questions, grades each card, runs the pass gate. Cards are not written by subagents, which lack the supervisor's context (BLACKBOARD, 2026-12-15).
- **Builder.** Receives `sdd-kit-3/AGENTS.md` and one card, nothing else (`process/WORKING_AGREEMENT.md`, builder context). Executes the card and returns the Signal Report. Asks the supervisor when a fact is missing; does not improvise.
- **Reviewer.** Checks the deck for correctness and completeness as defined below. Cannot change anything.

## Step 1 — Inventory the pass

For each concern the pass covers, the supervisor writes down the command that finds every instance in the code as it stands now, runs it, and saves both the command and its output.

Output: `pass-N/INVENTORY.md`, with one section per concern. Each section holds:
- **The concern,** quoted from the plan.
- **The exact command,** a `grep`, `find` or `python -c` over the tree, with the commit it was run at.
- **Every instance found:** path, line, and what is there.
- **Instances the command cannot find,** listed by hand with how each was found.

The inventory is facts. It contains no judgement about whether an instance matters: every instance the plan's concern names is in it.

## Step 2 — Order the work

The supervisor orders the instances by the import graph, leaves first: a module is changed before the modules that import it. The order is recorded with the command that produced it, for example `uv run --locked --extra dev lint-imports`, or an import listing over `src/substrate`.

## Step 3 — Cut the cards

Each instance in the inventory is covered by exactly one card. Each card changes at most two files and does one concept. Changes that touch more files are cut into a chain, using parallel change so the code works at every link:

| Card kind | What it does | Files |
| --- | --- | --- |
| **move** | Puts a module or name at its new place. The old place keeps working as a re-export of the new one. | the new file, and the old file reduced to its re-export |
| **retarget** | Changes importers from the old place to the new. | at most two importers |
| **fold** | Moves one concept into the part it belongs to (one function, one class, one field). | the source and the destination |
| **add** | Adds a new public form beside the old one (pass 3). | the module and its test |
| **remove** | Deletes an old place or old form once nothing imports it. The card's own check proves nothing does. | the file removed, and at most one other |

A card's two files include its test only when the test is new or changed. Existing tests that must stay green are commands, not files.

## Step 4 — Write each card

Each card is `pass-N/cards/sprint-NNN-<slug>.md`, from `sdd-kit-3/templates/SPRINT_CARD.md`, with every section filled:

- **scope:** one paragraph naming the one change and its one verifiable property.
- **prerequisites:** the ids of the cards that must close first.
- **context_files:** every file the builder must read, each a path that exists in the tree at dispatch.
- **signal contract:** the tags from `process/signals/current.json` the change emits, or "none — behavior-preserving refactor" with the invariant that no tag changes.
- **artifact contract:**
  - files created and files modified, by exact path;
  - content assertions, each checkable by `grep` or `python -c` in under a minute;
  - command exit codes. Always: the tests covering the changed modules, named by real path; `uv run --locked --extra dev --python 3.12 ruff check .`; `mypy`; `lint-imports`.
- **observation contract:** the committed CI-mode run records are reproduced, by the command that regenerates and compares them, or the card states which record changes by design and why.
- **done criteria:** one sentence.
- **self-review checklist:** the template's, run by the supervisor before the card enters the deck.

A card states facts the builder needs (paths, names, line numbers, the exact old and new import lines) and does not ask the builder to decide anything.

Output: the cards, and `pass-N/DECK.md` listing every card in order with its kind, files and prerequisites, plus a coverage table mapping every inventory instance to its card.

## Step 5 — Correctness review

The reviewer receives the plan's section for the pass, `pass-N/INVENTORY.md`, `pass-N/DECK.md`, every card, and read access to the tree at the commit the deck was written against. The instructions below are given verbatim.

> You are reviewing a deck of sprint cards for correctness and completeness only. The direction is fixed. Do not propose a different design, a different order of passes, a different scope, an alternative to any decision, or any change of wording that is not a correction of a fact. Do not cite the existing code or the specs as a reason to change a card. Do not soften, generalize or add concerns. A finding that is not one of the kinds below is out of scope; do not report it.
>
> Report only these:
>
> 1. **A reference that is wrong.** A path, module, class, function, line number, test file, command, card id or tag that does not exist, or does not say what the card says it does. Give the card, the reference, and the command you ran that shows it.
> 2. **A missed instance.** An instance of a concern this pass names that no card covers. Rerun every inventory command; then search independently by your own commands for instances the inventory missed. Give the path and line, the concern, and the command that found it.
> 3. **A double-covered instance.** An instance covered by more than one card.
> 4. **A card over the limit.** A card that changes more than two files or more than one concept, counted from its artifact contract.
> 5. **A broken chain.** A card whose prerequisites do not make the tree it expects: a file it modifies that does not exist yet, an import it removes that another file still uses, a path it creates that collides with an existing file or package.
> 6. **An uncheckable contract.** A content assertion or command that cannot be run as written, or does not test what the card claims.
>
> For each finding give the evidence: the command and its output. Report nothing else. If there are no findings, say so.

The supervisor fixes each finding in the inventory, the deck or the card, then sends the changed cards back to the reviewer. Review repeats until the reviewer reports no findings. The review record (each round's findings and fixes) is kept as `pass-N/REVIEW-<date>-rN.md`.

## Step 6 — Execute

The supervisor dispatches cards in deck order, one at a time. For each card:
1. The builder executes it with `sdd-kit-3/AGENTS.md` and the card.
2. The supervisor grades the Signal Report against the dual contract and the observation contract.
3. The supervisor reruns the card's commands, commits, and records the close in `pass-N/DECK.md`.

A card that fails twice is not stretched. The supervisor cuts it smaller and sends the new cards through review.

## Step 7 — Close the pass

The supervisor runs:
- the pass's gate, from the plan;
- the full test suite;
- `substrate conformance --no-perf`;
- the run-record comparison.

The pass closes when all hold, recorded in `pass-N/CLOSE.md` with each command's exit code and output tail. Then step 1 runs for the next pass against the new tree.

## Layout

```
process/planning/2026-12-16-refactor-direction/
  PLAN-2026-12-16-refactor-direction-r2.md
  PROCESS-2026-12-16-pass-to-sprint-cards.md
  pass-1/
    INVENTORY.md
    DECK.md
    cards/sprint-NNN-<slug>.md
    REVIEW-<date>-rN.md
    CLOSE.md
  pass-2/ …
```

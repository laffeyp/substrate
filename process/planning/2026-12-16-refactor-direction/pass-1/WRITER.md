# What every card writer of pass 1, run 2 does

Repository: `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/substrate`, branch `pass1-run2`. `P` below is `process/planning/2026-12-16-refactor-direction`.

## Read first, in full

**Read `../standards/python-form.md` in full, before anything else.** Then: `P/DIRECTIONS-2026-12-16.md`; pass 1 of `P/PLAN-2026-12-16-refactor-direction-r4.md`; `P/FORM-substrate.md`; sections A, B and C of `P/PROCESS-2026-12-16-pass-to-sprint-cards-r5.md`; `../sdd-kit-3/AGENTS.md`; `../sdd-kit-3/templates/SPRINT_CARD.md`. Your files are your group's list in `P/pass-1/CHUNKS.md`. Do not read `P/superseded/`: it is the first run, and its layout is wrong.

## Rules

- Start no other agent. Change no source file, commit nothing, write nothing to `process/BLACKBOARD.md`, apply no card to any copy of the tree.
- Type every card with Write or Edit. No script, `sed` or redirect touches a card file.
- Read in full every file a card changes, before writing the card.
- The form decides where everything goes. If the form does not decide something, or is wrong against the code, stop on that point, leave that card out, and report it. Never choose.

## The cards

- One `finish` card per file, at most two files per card, in `P/pass-1/cards/sprint-NNN-<slug>.md`, numbered from your block. The card makes every change its files need at once. A file that already meets the form gets no card.
- What a file may need:
  - imports of `substrate._support…` (or `.._support…`) changed to the home the form gives each name, always the defining module (`substrate.event.kinds`, not `substrate.event`);
  - imports of an error class from any other module than its home changed to the home the form gives it ("Errors"), in `src`, `tests`, `research` and `scripts` alike; the card then depends on the card that creates that errors module;
  - under `src/substrate`: an `__init__.py` that imports its names and lists them in `__all__`; errors, constants and helpers at the form's home; imports inside functions moved to the module top where the form says so;
  - a module docstring that is one plain sentence saying what the module does, with no history: no sprint, stage, round, wave, card, ticket, review, audit, requirement or decision number, no `§`, no path that does not exist. A script run from the command line (`scripts/`, `research/scripts/`, and each module of the package that the form calls a command) keeps its usage below the sentence: the command, its arguments and the environment variables it reads, checked against the code (rule 8, PEP 257). A file whose first line is already one sentence and whose docstring holds no history meets the rule as it stands. The sentence comes from reading the module. `git show main:<path>` may hold a sentence already written for the same file; use it if it is true, and take nothing else from `main`.
- Outside `src/substrate`, an `__init__.py` that holds only a header or a docstring is removed.
- Test files stay where they are; the closing cards move the folders. No test is removed, skipped or weakened.
- Each old block is quoted exactly, with its line numbers.

## The checks in each card

Only what the card changes, each passing on exit 0, run with `uv run --locked --extra dev --python 3.12`:

- `ruff check`, `ruff format --check` and `ruff check --config ruff-form.toml` on the changed files;
- `mypy` on changed files under `src/substrate`;
- `pytest tests/test_structure.py --runxfail -k "<path inside the package>"` for each finished module under `src/substrate`;
- `pytest` on the tests that cover the changed files (for a test file, the file itself).

Run the tests' current state once to know they pass today. Do not build toy examples.

## The deck

`P/pass-1/DECK-<group>.md`: every file of the group with its card number, or "meets the form" and the check that shows it; the searches run; prerequisites (a card that uses a new home depends on the `core` cards).

## Report

Cards written; files that need none; every point where the form was silent or wrong, with the facts; anything not done.

# What every card writer of pass 2 does

Repository: the worktree the supervisor names, branch `pass2`. Every command runs there. The folders `Agent Orchestration/substrate` and `Agent Orchestration/substrate-ui` hold working code and are not touched. `P` is `process/planning/2026-12-16-refactor-direction`.

## Read first, in full

**First of all, read `../standards/python-form.md` in full, in one Read with no line range: all 21 rules and every example.** The new code in a card is judged by them, rules 11 to 21 above all. The supervisor checks the transcript for this Read before using any card.

Then, in this order. Where lines are given, read those lines and no others.

1. `P/pass-2/FORM.md`, in full: how the code stands when the pass ends.
2. `P/pass-2/CHUNKS.md`: the table, lines 1 to 11, and the section of your group. The `context` writer also reads the section of `events`.
3. `P/PLAN-2026-12-16-refactor-direction-r4.md`, lines 29 to 38 (the code inside the files) and 83 to 106 (pass 2).
4. `P/PROCESS-2026-12-16-pass-to-sprint-cards-r5.md`, lines 28 to 33 and 62 to 106: the rules for writers, finding every instance, cutting the cards, checking each card.
5. `../sdd-kit-3/AGENTS.md` and `../sdd-kit-3/templates/SPRINT_CARD.md`, in full.
6. `docs/specs/technical_spec/draft6.md`, lines 214 to 437 and 599 to 640: the record on disk, the encoding, `RunStarted`.
7. Every source file and test of the group, in full. The `context` writer also reads every card of `events`.

Where the kit or the process differs from this brief, this brief governs: a writer keeps no blackboard and settles no open question.

## Rules

- Start no other agent. Change no source file, commit nothing, write nothing to `process/BLACKBOARD.md`, apply no card to any copy of the tree.
- Type every card with Write or Edit. No script, `sed` or redirect touches a card file.
- Read a file in full before writing a card that changes it. Where an earlier card changes the same file, quote the file as that card leaves it and name that card as a prerequisite.
- The form decides the design. If it does not decide a point, or is wrong against the code, leave that card out and report the point with its facts. Do not choose.

## The code in a card

Pass 2 rewrites code, so this is where the standard is applied. For each function, class and test a card writes or rewrites:

- Look in the project, the standard library and msgspec for a piece that already does it (rule 12). The card's notes name what it uses.
- Write it as the right example of the rule does: one job at one level (14), state with the behavior that keeps it true (15), each fact once and with its real type (16), names that say what the thing is (17), failures raised early and caught only where something can be done (19).
- A function the card rewrites meets the rules as a whole. A function the card only touches on one line keeps the rest of its body.
- No comment goes in below the module docstring. A `noqa` that is there keeps its reason; no new one is added.
- The card's section `## rules` names the rules its new code answers to, one line each: the rule number, and the line of the new code that shows it.

## Order and size

At most two files and one concept to a card. Every commit passes the whole commit hook, which runs over the entire tree: `ruff format --check`, `ruff check`, `mypy --strict src/substrate`, `lint-imports` and the structure test. So a change that reaches more than two files is cut as a parallel change: the new form is added beside the old, the users move to it, the old form is removed. During the change a signature may accept both. The card that ends the chain removes the old form and says so. No transitional form outlives its group's last card.

A new or deleted module changes its line in the tree of `P/FORM-substrate.md` in the same card; that line does not count toward the two files.

## Tests

- A test is removed only with the form it tests, and its behavior stays tested through the form that remains. The card says which test covers it.
- A test that builds a frame as a dict builds an `Event` once `frame` and `append` take one. A test that reads a frame as a dict stays.
- Tests a card writes follow rule 21.

## The checks in each card

Only what the card changes, each passing on exit 0, run with `uv run --locked --extra dev --python 3.12`: `ruff check` and `ruff format --check` on the changed files; `mypy src/substrate`; `ruff check --select ANN401` on a library file the group finishes; `pytest` on the tests that cover the change; `pytest tests/test_structure.py` when a module is created, deleted or its face changes. A card that changes what is written to a record also runs `python scripts/diff_regenerated_records.py`.

## The deck

`P/pass-2/DECK-<group>.md`: the searches run, with their output; every instance and its card; every file of the group with its cards, or the check that shows it needs none; the order.

## Report

One line first: that `python-form.md` was read in full, and its last line quoted. Then the cards written, the files that need none, every point the form left open or had wrong, with the facts, and anything not done.

# Deck: closing, writer a (substrate), cards 1081–1090

The group is the eight files `CHUNKS.md` lists for `closing` under "Files that move and do not change", the settings it lists for substrate, the old module paths of the packages that left, and the documents of substrate that are not history. Writer b has substrate-ui, cards 1111–1140. The cards are written against substrate `ac71279d`, whose code is that of `3bdf112c`, and quote each file as cards 001 to 394 and 824 leave it. Cards 1091–1110 are unused, and no row is left unwritten.

All cards are committed in substrate, after every other group. They are built in this order: 1081, 1082, 1083, 1084, 1090, 1088, 1089, 1085, 1086, 1087.

## Concerns

From the plan, pass 5 and its gate; the form; `CHUNKS.md`; and the brief:

1. The old paths go: seven folders of `src/substrate/` and `examples/`, with every setting, contract, line of the form's tree and name of `OUTSIDE_LIBRARY` that speaks of them.
2. The wheel, the source distribution, the contracts, the structure test, CI, the hook, `Dockerfile.arena` and `demo.sh` say what is there.
3. The documents that are not history name the new packages, paths and commands.
4. A program compares what `pass1-before-build` offered with the end of the pass, defaults included, and the defaults that pass 4 changed without a reason go back.

## What the earlier decks left to `closing` in substrate

| Deck | What | Card |
| --- | --- | --- |
| core-and-models | the old paths `installation/`, `evaluation/`, `models/`; their contracts, the form's lines, `OUTSIDE_LIBRARY` | 1081 |
| core-and-models | `README.md:134` | 1085 |
| core-and-models | `topology-and-runtime.md:111`, the table of `public-api-migration.md`, `tool-loop-agent.md:242` | 1086 |
| core-and-models | the rows of `WORKING_AGREEMENT.md` for `RecordNotAtRestError`, `start_producer`, `run_start.py`, `substrate_home`, the assay format, the model adapters | 1087 |
| tools | the old path `tools/`, its contracts, line and name | 1081 |
| tools | the rows 110, 114, 142, 143, 146, 148–153 and 209 | 1087 |
| testing-and-commands | the old paths `testing_support/` and `cli/`, their contracts, lines and names | 1081 |
| testing-and-commands | lines 33 and 42 of the runbook | 1085 |
| testing-and-commands | the rows for the command line, the suite and the test helpers | 1087 |
| example-topologies | `examples/` and `src/substrate/topologies/`, in the wheel, the sdist, mypy and three contracts | 1081 |
| example-topologies | line 33 of the runbook | 1085 |
| example-topologies | the rows 81, 83–86, 164–183 and 255 | 1087 |
| example-topologies | `docs/specs/` names `examples/` | none: pass 6 amends the specs |
| card 163 | the two papers of `docs/cradle-x-substrate/` | none: each is dated 2026-08-12 at its top, and is history |
| card 185 | what describes `models/`, `tools/` and `cli/` | 1085, 1086 |
| research-swebench | `attaching-a-topology-to-swebench.md` imports `substrate.assay` | 1086 |
| research-swebench | the warning filter for `swebench_solver_topology_with_test_selection` | 1082 |
| substrate-tests-and-scripts-a | `OUTSIDE_LIBRARY` stayed as it was; `examples` may leave the wheel | 1081 |
| backend-a | `string-literal-discipline.md` 139 and 217 | 1086 |
| backend-a, electron-main, window-move | the `emit_site` notes of the locked vocabulary | none here: they name files of the app, and the vocabulary is locked and changes by its own process |
| window-move | substrate's hook names `web/` | card 824 has it |
| app-tests-layout | `RUNBOOK.md` of this planning folder names three tests at old places | none: the supervisor brings that file up to date at the close (G5) |
| app-imports | `testing_support` in the gate of the packing script | writer b's card 1112, after 1081 |

`session-and-substrate.md`, which two decks name, is in substrate-ui and is writer b's.

## Searches

Run from the root of each repository. `git grep -E` on this machine does not know `\b`; each pattern that needs it runs with `-P`.

- **S1. Who names an old path.** The two commands of card 1081, step 1. At `ac71279d` they find the code that cards 010 to 186 and 401 to 419 rewrite; the card runs them again, and stops if either prints a line.
- **S2. The settings.** `pyproject.toml` was followed through every card whose text changes it: 006, 010, 013, 014, 020, 061, 075, 112, 113, 123, 161 to 164, 166, 171, 172, 174, 178, 179, 250, 289, 324 and 349.
- **S3. The documents.** `git grep -nE '(src/substrate/|substrate[./])(models|tools|evaluation|installation|cli|conformance|testing_support|topologies|examples|language|assay|adapters|app|api)\b'` over `*.md`, without `process/`, `docs/specs/` and `CHANGELOG.md`, and a reading of every guide.
- **S4. What `pass1-before-build` offers and the head does not.** A probe, below.

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| "general computation imports no adapters …" | named `substrate.models` and `substrate.tools` alone since cards 014 and 061 moved them, so it would have forbidden nothing that is left | 1081 |
| "public package does not import the examples, private UI or research" | names `launch`, `daemon` and `orchestration`, which the app no longer has | 1082 |
| the comments of `pyproject.toml` | tell of the change that made them | 1082 |
| `.githooks/pre-commit` | says the command line imports "only api and app", and that two checks run where eleven do | 1083 |
| `docs/compaction.md:10,18`, `docs/schema-evolution.md:4` | a size by characters, a test and a function that are gone | 1086 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 1081 | the-old-paths-of-the-packages-are-gone | remove | eight folders; `pyproject.toml`, two tests, the form | 1143–1145, 402–420, 178, 315, 324, 349 |
| 1082 | the-settings-say-what-is-there | finish | `pyproject.toml`, one tuple of a test | 1081, and 601, 602 of the app |
| 1083 | the-hook-and-ci-say-what-they-run | docstring | `.githooks/pre-commit`, `ci.yml` | 161, 824, 312, 313 |
| 1084 | the-arena-and-the-demo-say-what-they-run | docstring | `Dockerfile.arena`, `demo.sh` | 161, 178, 1081 |
| 1085 | the-readme-and-the-runbook-name-the-packages | docstring | `README.md`, `CONTRIBUTING.md`, a new round of the runbook | 112, 161, 185, 1081, 1088, 1089 |
| 1086 | the-guides-name-the-packages-and-their-parts | docstring | seven documents of `docs/` | 1081, 185, 178, 1148, 278–280, 290, and 602, 951 of the app |
| 1087 | the-registry-of-homes-follows-the-packages | docstring | `process/WORKING_AGREEMENT.md` | 1081, 1088, 1089 |
| 1088 | what-a-commit-offered-is-compared-with-another | add | `scripts/compare_offers.py`, its test | 308, 309, 324 |
| 1089 | nothing-is-lost-since-before-the-first-pass | add | `scripts/offer_changes.toml` | 1081, 1088, 1090 |
| 1090 | eight-example-topologies-have-their-old-defaults | finish | eight `topology.py`, seven of them by a command; a test for each | 014, 112, 161, 162, 166, 172, 174, 183, 1081 to 1084 |

## Coverage of the eight files and the settings

| File | Card |
| --- | --- |
| `tests/test_encoding.py`, `tests/test_exceptions.py`, `tests/test_public_api.py` | no change. Read; they name no moved path and break no code |
| `tests/test_guides_import.py` | 178 has changed it; nothing is left |
| `tests/test_installed_public_examples.py` | 1081, 1082 |
| `tests/conftest.py`, `conftest.py` | 316 has changed both; nothing is left |
| `demo.sh`, `Dockerfile.arena` | 1084 |
| `pyproject.toml` | 1081, 1082 |
| `uv.lock` | no change; each card runs `uv lock --check` |
| `.githooks/pre-commit`, `.github/workflows/ci.yml` | 1083 |
| `.githooks/pre-merge-commit` | no change; it runs the other |
| `scripts/ci_local.sh`, `ci_local_ubuntu.sh` | 313 has changed both; they name no folder |

## The comparison

`scripts/compare_offers.py BEFORE AFTER CHANGES [--repository FOLDER]`. It compares the names, and the default of each option and each parameter as it is written.

The gate names two states, `pass1-before-build` and `main`. Card 1089 runs the program on the first and asserts that the published `origin/main` (`3e5e040c`) is its ancestor. The local branch `main` (`47c5d0ed`) holds the first run of pass 1, which was not used, and is no state to compare with.

Run from `pass1-before-build` to `36107404`, with the list of card 1089, the program gives: 557 offers before, 173 changes named by a line, ten lost and seven defaults changed, exit 1. The seven are `deterministic`, which card 1090 puts back; with the signatures of 1090 and the `--task` of 244 set in memory, none is left. The ten are all of the engine `BestOfN`, which card 164 has yet to write. No command and no option of `substrate` or of a script is gone.

`READERS` is a table, so the routes, the tools of a session and the app's commands can be added to it by one card of writer b's, 1121, committed in substrate after 1089, with a list of its own in substrate-ui. It also changes `CLICK_PACKAGES`, `sources_at`, `Kind` and the name of a command that stands in a group, and reads the tools of substrate's suite, so the comparison of card 1089 runs again after it.

## The defaults that differ

The supervisor has ruled on each. 2, 3, 5 and 9 to 12 go back, in card 1090. The others stand: 4, 6, 7, 8 and 13 have a ruling in card 1089 with its reason, and 1 needs none, because the program reads a flag of click without a default as `False`.

Places are of `pass1-before-build` and of the head; the old files are in `src/substrate/`, the new in `examples/`, which card 161 moves to `example_topologies/`. No earlier card changes 1 to 12.

| | What | Before | Today |
| --- | --- | --- | --- |
| 1 | `tail --until-finalised` | `False`, `cli/tail.py:31` | none, `src/substrate/cli/tail.py:64` |
| 2 | `AdversarialPair.deterministic` | `True`, `examples/adversarial_pair.py:110` | `False`, `adversarial_pair/topology.py:67` |
| 3 | `Conversation.deterministic` | `True`, `examples/conversation/engine.py:189` | `False`, `conversation/topology.py:61` |
| 4 | `Instrument.deterministic` | none, `examples/conversation/engine.py:111` | `False`, `conversation/instruments/instrument.py:27` |
| 5 | `FanoutReview.deterministic` | `True`, `examples/fanout_review.py:77` | `False`, `fanout_review/topology.py:40` |
| 6 | `FanoutReview.roles` | `DEFAULT_ROLES`, `examples/fanout_review.py:75` | `None`, `fanout_review/topology.py:36` |
| 7 | `NaturalConversation.instruments` | `False`, `examples/natural_conversation.py:90` | `()`, `natural_conversation/topology.py:54` |
| 8 | `PairCoding.chunks` | `None`, `examples/pair_coding.py:134` | `3`, `pair_coding/topology.py:79` |
| 9 | `PairCoding.deterministic` | `True`, `examples/pair_coding.py:136` | `False`, `pair_coding/topology.py:82` |
| 10 | `RecursiveDecomposition.deterministic` | `True`, `examples/recursive_decomposition.py:121` | `False`, `recursive_decomposition/topology.py:56` |
| 11 | `Ensemble.deterministic` | `True`, `examples/spec_references/ensemble.py:100` | `False`, `ensemble/topology.py:86` |
| 12 | `Pipeline.deterministic` | `True`, `examples/spec_references/pipeline.py:189` | `False`, `pipeline/topology.py:217` |
| 13 | `research/scripts/agency_assay.py --task` | `_DEFAULT_TASK`, line 182 | the same at the head, line 183; card 244 makes it `AGENCY_SUITE[0].prompt` |

- 1, 7 and 13 do what they did. A flag of click without a default is `False`; both values of 7 mean no instruments; the two texts of 13 were compared and are equal.
- 2, 3, 5 and 9 to 12 change what a run declares. `deterministic=True` is what `replay` level `3a` requires (`docs/api.md`). The examples' commands give the value themselves, `True` for the stand-ins.
- 4 was required, and may be left out now.
- 6: `DEFAULT_ROLES` is five names. `None` takes every reviewer the caller gave.
- 8 kept its name and changed its meaning: the texts of the program, with two of its own for `None`, became the number of parts to write. The texts are `code` now.

A parameter with a successor is printed with both defaults and fails nothing. These differ in value today:

| Before | Today | Ruling |
| --- | --- | --- |
| `recursive_decomposition`: `max_depth=4` | `depth=2`, `depth_budget=4` | back: `depth=4` (1090) |
| `recursive_decomposition`: `root_task='build a feature'` | `task`, required | back (1090) |
| `pipeline`: `fault_row=1` | `faults=Faults()` | back: `Faults(once=1)` (1090) |
| `conversation`: `max_rounds=3` | `rounds`, required | back: `rounds=3` (1090) |
| `code_evolution`: `max_gens=4`, `select_k=2`, `patience=3` | `selection`, required | back: `Selection()`, which has the three values (1090) |
| `fanout_review`: `ref='HEAD~1'` | a field of `ReviewSubject`, required | stands; the command keeps `HEAD~1` |
| `debate`, `intel_asymmetry`, `natural_conversation`, `prisoners_dilemma`: `model='llama3.2:1b'`, `walkthrough=False` | the Responders, required | stands |
| `adversarial_pair`: `writer_model=None`, `finder_model=None`, `walkthrough=False` | the Responders, required | stands |
| `code_synthesis`: `deterministic=True` | `writing`, required | stands |

The `ROUNDS` of `debate`, `intel_asymmetry`, `natural_conversation` and `prisoners_dilemma` are 3, 3, 4 and 1, as before; `BLINKER`, `syntax_cost` and the empty `routes` stand for the old `None`.

In those same four the old function had no `deterministic` and gave `not walkthrough`, which was `True` by default. Their classes have the parameter, and its default is `False`. It stands, because the caller hands the Responders in now and says what they are. Card 1089 names the four in a table `[ruling.new]`, and the program fails if one is gone or has another default.

Of the callers in both repositories, no command and no CI configuration leaves out a default that goes back. Some tests do, and so does the app's code review, `launch/builders.py:32`, which gave nothing before the refactor either: its runs say `deterministic` again, as they did then. Card 1090 lists every caller.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| A name that is gone but has a successor the plan does not name one by one | the list names the successor, and the program fails when it is not there; the line quoted is the plan's rule for every class a card rewrites | the plan, "From pass 2 on, every function and class a card writes or rewrites meets rules 11 to 21" |
| Where the list stands, and its form | `scripts/offer_changes.toml`, beside the program; `tomllib` reads it | the brief puts the program under `scripts/`; rule 12 |
| How the states are read | from the source text, with `ast`; a default is the text as it is written | the supervisor's message on the defaults; code of an old commit is not run |
| How a ruling names a default | a table `[ruling.defaults]`, the offer with its new value, so that a later change is not covered | rule 16 |
| How a ruling names a parameter that did not exist | a table `[ruling.new]`, the offer with its default | the supervisor's ruling on the four conversations, and "add it to 1088 with its test" |
| The line of a ruling on a default | its own reason, and no words of the plan; the assertion of 1089 leaves these rulings out | the supervisor's message: "a ruling in 1089 that says why in one line" |
| The old names the contracts forbade | the package that took each one's place | no check becomes looser |
| The runbook | a new round, `RUNBOOK-2026-12-20-substrate-r8.md`, and the old one to `process/archive/` | the runbook's own words: "fixed by a new round, not an edit" |
| The edition of the working agreement before this pass | `process/archive/`, as before passes 1, 3 and 4 | the project's practice |
| Names of functions and tests | chosen by the cards | a name inside a file is left to the writer |

## To report

- **Changes the plan does not name one by one.** Card 1089 puts 29 parameters and fields of the examples, and one event, under the plan's general rule, and 17 parameters that chose a model under its sentence about the choice of a model, each with its successor. The ones that are more than a new word: `Spawn.parent_ids` (now the `gen` and `slot` of each of `Spawn.parents`), `runaway` (now a `depth` above `depth_budget`), `walkthrough` and `model` (now a Responder the caller hands in), and `chunks` of the code synthesis (now `writing`, which `given_writing(chunks)` makes). If one of them is to count as lost, the supervisor takes its ruling out and the comparison fails on it.
- **The app's code review is recorded as deterministic again**, though models answer in it. It was so before the refactor, and card 1090 leaves the app as it is.
- **The license in `WORKING_AGREEMENT.md`** is given as Apache-2.0 in two places, and is PolyForm-Noncommercial-1.0.0. It has been reported to the Architect.
- **The name of the runbook holds a date.** If card 1085 is built on a later day, the name stays as the card gives it, because other cards and writer b's runbook name it.

## What the review changed

`reviewer-05`, findings 2 to 6:

| Card | Was | Is |
| --- | --- | --- |
| 1081 | an assertion with `grep -P`, which this machine's `grep` does not have, so it passed on anything | `grep -nE` |
| 1081 | the note named `scripts/install-local-substrate.sh` of the app | its place since card 851, in `scripts/release/` |
| 1082 | the comment, the invariant and the assertion said the source distribution holds three folders | its contents do not change. They say that a pattern without a slash matches in every folder, so `research/tests/` and each `README.md` are in it; the assertion asks for what must be there and for no old folder |
| 1082 | "six" import packages in two places | seven, as its assertion lists them |
| 1086 | `git grep -nE` with `\b`, which found nothing | `-nP` |
| 1086 | line 271 of `string-literal-discipline.md` named a folder that is gone | `topologies/session/session_vocabulary/` of substrate-ui |
| 1088 | `Offer` and `Declaration` had `__str__`, which the app's gate of names refuses | `to_text`; a ruled parameter that is not there is told as "found nothing", where it was "found None" |

Cards 1121 and 1122 of writer b needed no change. The first cuts the program by two lines that stand as they did, and the second quotes none of the lines that changed. Both were followed on the new text in the scratch folder: the standard's codes, the format, mypy in strict mode and the 30 tests pass, the cut program gives the output of the whole one, and the app's gate of names finds nothing in the three files. The program gives the same output on the real states as before the change.

Every assertion of these cards that begins with `!` was run once on the tree of that day. Seventeen of the eighteen fail there, as they should; 1085's second was run on round 7 of the runbook, because round 8 is not written, and 1086's last on `examples/`. The eighteenth, in 1084, asks that `run_tool_agent.py` imports neither `tests` nor `research`, and that is so already; its pattern finds such an import in `gen_fixture_records.py`. The new assertion of 1082 was tried on the names in today's source distribution, where it fails, on those names as the pass leaves them, where it passes, and with an old folder put back or the tests taken out, where it fails.

## How it was read, and the probes

Read whole with Read: the standard and its template, the runbook, the directions, the plan, the checklist, both forms, `CHUNKS.md`, `pass-4/CLOSE.md`, `PASS-4.1.md`, the nine decks the brief names, `docs/api.md`, `README.md`, `CONTRIBUTING.md`, the runbook of substrate, `pyproject.toml` and `tests/test_structure.py`, and of the kit the larger files and the first and fourth foundations. Read whole with `cat`: the rest of the kit, the other six of the eight files, the hook, the workflow, the Dockerfile, the two local scripts, and the guides of `docs/` that a card changes, with the tutorial, the demo, the catalogue, the walkthroughs, `adding-a-topology.md`, `replay.md`, `tool-loop-futures.md`, `tool-loop-tool-suite.md` and the user guide. `docs/design/substrate-as-a-tool.md` was read to its line 170. Of the other documents under `docs/benchmarking/`, `docs/design/`, `docs/research/`, `docs/swebench/` and `docs/cradle-x-substrate/` only the first nine lines and the lines S3 finds were read, to tell history from guide. `process/WORKING_AGREEMENT.md` was read to the middle of its hand-author log, in pieces; the rest of that log, which no card changes, was not.

Of the earlier cards, read whole: 006, 007, 010 to 014, 020, 061, 075, 112, 113, 123, 137, 161 to 163, 171, 178, 185, 186, 250, 289, 308, 312 to 316, 324 and 349; 171 in two pieces that leave out about ten lines of its new face. Of 164, 166, 167, 172, 174, 179, 227, 228, 268 to 270, 274, 278 to 281, 304 to 307, 311 and 824 the edits that touch a file or a name of these cards.

Probes, in the scratch folder `closing-a/`:

- A program typed by the writer read both states of the examples, commands and public names, to learn what differs. The list of card 1089 was then written by hand.
- The two files of card 1088 were lifted from the card by a script that wrote to the scratch folder alone. ruff, with the codes of the standard, and mypy in strict mode find nothing, the format holds, the 23 tests pass, and the card's assertion over `pass1-before-build` holds. The list of card 1089, lifted the same way, was read by the program over this repository's git, with `examples/` among the folders it reads, because the head has not moved it yet. Each quoted line is in the plan, but for those of the rulings on defaults.
- For card 1090 a module of the scratch folder set the old defaults in memory on today's classes. Eight tests typed there, which ask what the card's tests ask, fail without it and pass with it. With it the 478 tests of `tests/examples/` that need no model pass, and so do the card's eight tests, read from the card and run in memory under the package's name of today.
- The old texts of card 1081 were looked up in the files of today and in the cards before 400. Three stand whole in neither, because several cards make them together: the `ignore_imports` of the packages beside the core, `OUTSIDE_LIBRARY`, and the end of the form's tree. Every line of the three was found in one or the other, and their order was followed by reading.
- The old texts of cards 1082 and 1083, and most of those of 1085, 1086 and 1087, were looked up in the files of today, those of 1087 with its own command made in memory. Each stands once, but for the texts an earlier card writes.

For card 1090 the eight `topology.py`, `selection.py`, the commands and configurations of seven of the examples, and nine of their test files were read whole with `cat`.

No card was applied to any copy of the tree. Cards 1081 to 1087 have not been run: the contracts, the structure test, the wheel and the source distribution are first checked at the build.

The writer's context was summarized once, at card 1088, when the defaults were added to it. The new text of 1088 was written before the standard and the documents of the brief were read again, against the rule. They were then read again in full, and 1088 after them; nothing in it had to change. Card 1090, the corrections of 1085, 1087 and 1089, the last change of 1088 and this deck were written after that reading. Of the earlier cards, none was read again but 1085 and 1087.

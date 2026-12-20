# Deck: closing, cards 321–364

The group is the old package `src/substrate/examples/`, the record script, and the tests and documents that span the examples: the files `CHUNKS.md` lists under "closing". The cards are written against `2a33cd0b` of substrate and `c74168a0` of substrate-ui. Cards 365–380 are unused. The cards were corrected after the review, against `27931d79`; no source file differs between the two commits.

Every card here is built after all cards of the other groups but one, card 262. Where an earlier card changes a file, the card quotes it as that card leaves it: `examples/__init__.py` (010), `scripts/gen_topology_records.py` (014), `pyproject.toml` (001, 004, 012) and `tests/cli/test_utils.py` (043).

## Concerns

From the plan, pass 4, and `CHUNKS.md`:

1. The old modules and records leave the package. `__init__.py`, `best_of_n_verified.py`, `fanout_review.py`, `research_sweep.py`, `manifests/` and `templates/` stay until pass 5.
2. The tests that span the examples move to the new ones, and no checked behavior is lost (C12).
3. The structure test reads the tree of `examples/`.
4. The codes are on for the examples and the command line.
5. The documents name only what exists after the pass.
6. Comment 18, in `src/substrate/examples/__init__.py`, is carried out and goes.
7. The gate of pass 4 holds.

## Searches

Run from the root of substrate at `2a33cd0b`. `X` is `':!process' ':!docs/specs' ':!CHANGELOG.md' ':!src/substrate/examples' ':!*.jsonl'`.

### S1. Who names the old package

`git grep -nE 'substrate[./]examples|examples[./](ci_configurations|spec_references|tool_loop|game_of_life|debate)|examples/|gen_walkthrough|walkthroughs/records|examples import'` outside `process/`, the specs, the changelog and the records, and for each old name `git grep -lE 'substrate[.]examples[.]<name>|substrate/examples/<name>|<name>_topology' -- X`. Beside the tests that earlier cards remove:

```
CONTRIBUTING.md:53            demo.sh:9,15                 docs/demo.md, eight lines
README.md:84,85,89,94,95,130  RUNBOOK…-r6.md:33,44,115     docs/adding-a-topology.md:164,170,174,176,181
docs/application-catalogue.md:3,9,28,29,39,55              docs/architecture/public-api-migration.md:38
docs/architecture/topology-and-runtime.md:112              docs/design/substrate-as-a-tool.md:47
docs/design/ui-design-handoff.md:409                       docs/tool-loop/tool-loop-futures.md:5,88
docs/walkthroughs/                                         card 260
pyproject.toml:167,293,335,349,356,369
scripts/gen_topology_records.py:30                         scripts/gen_walkthrough_records.py   card 262
tests/test_installed_public_examples.py
tests/examples/: are_declarations, through_the_command_line, golden_master, real_model_demos, pressure, replay
```

### S2. The examples named without a path

`git grep -nE '…_topology|walkthrough=True|game_of_life_glider|natural_conversation_bare|codesynth|r3_codesynth|BUNDLED|R-[123]\b'`, the same files left out, adds `docs/research/topology-research-directions.md:24,27,361`, `docs/design/substrate-as-a-tool.md:44,59` and `docs/tutorial.md:164,243`. `git grep -niE 'bundled (topolog|catalog)' -- docs` adds `docs/design/interactive-agent.md:40` and `docs/design/output-conformance-design.md:185` (364), `docs/research/topology-research-directions.md:5,467,474,483` (344), and `docs/design/ui-design-handoff.md:193,243,354` (344 changes the last; the other two describe a control of the design). `docs/benchmarking/`, `docs/cradle-x-substrate/` and `docs/swebench/` are dated designs and proposals that name older states on purpose; they have no card.

### S3. The codes on what stays

`ruff check --isolated --select S101,ANN401,SLF001,FBT001` over the four modules that stay: 13 findings, all `ANN401`.

### S4. The names a document gives

A script read each document of the group, took the words between backticks, and looked each up in the tree and in the new files the cards quote. It found, beside the old examples: `kernel/composition.py`, `kernel/topology.py`, `reference/r3_codesynth.py`, `substrate-ui/builder.py` and `build_from_spec` (342), `CliResponder` (343), `adapters/ensemble.py` (344) and `best_of_n_correction` (339).

### S5. substrate-ui

`git grep -nE 'substrate[./]examples'` outside `process/`, `_deprecated/` and `runs/`: the users of what stays, and the two baselines. `python3 scripts/check_names.py` and `check_private_imports.py` pass today. `git grep substrate-r6` gives one line of its runbook.

### Found by reading

- `docs/tutorial.md:3` links to a heading the README does not have. Card 345.
- `docs/adding-a-topology.md:170` names an attribute the guide's program does not have, and line 186 an older product spec. Card 338.
- `docs/tool-loop/tool-loop-futures.md`, section 7, says that one failed tool ends the loop; it takes three. Card 343.
- `process/WORKING_AGREEMENT.md:146` gives the old path of the calculator. Card 361.
- `test_examples_through_the_command_line.py` holds the only test of a name without `:attribute`. Card 326.

## Instances and order

| # | Instance | Card |
| --- | --- | --- |
| 1 | `examples/__init__.py` lists three modules of 22 | 321 |
| 2 | `src/substrate/examples/README.md`, to `examples/README.md` | 322, 346 |
| 3 | the form's tree of `examples/` names folders only, and nothing reads it | 323, 324 |
| 4 | `test_golden_master.py` | 325 |
| 5 | `test_examples_through_the_command_line.py` | 326, 327 |
| 6 | `test_examples_are_declarations.py` | 328 |
| 7 | `test_topology_pressure.py`, `test_topology_replay.py` | 329, 330 |
| 8 | `test_real_model_demos.py` | 331 |
| 9 | `test_installed_public_examples.py` | 332 |
| 10 | `scripts/gen_topology_records.py` reads the old configurations | 333 |
| 11 | `RUNBOOK-2026-12-18-substrate-r6.md` | 334, 337 |
| 12 | `README.md`, `docs/README.md` | 335 |
| 13 | `CONTRIBUTING.md` | 336 |
| 14 | `docs/adding-a-topology.md` | 338 |
| 15 | `docs/application-catalogue.md` | 339 |
| 16 | `docs/architecture/`, two pages | 340 |
| 17 | `demo.sh`, `docs/demo.md` | 341 |
| 18 | `docs/design/substrate-as-a-tool.md` | 342 |
| 19 | `docs/tool-loop/tool-loop-futures.md` | 343 |
| 20 | `docs/design/ui-design-handoff.md`, `docs/research/topology-research-directions.md` | 344 |
| 21 | `docs/tutorial.md` | 345 |
| 22 | `src/substrate/examples/__init__.py`, with comment 18 | 346 |
| 23 | `ci_configurations.py` | 347 |
| 24 | the five old loops and their records | 348–352 |
| 25 | the four old conversations and their records | 353–356 |
| 26 | the old engine, and its line in the form's tree | 357 |
| 27 | the old Game of Life and its two records | 358 |
| 28 | `spec_references/` | 359 |
| 29 | the ignores of `cli/` and `examples/`, and the contract of card 012 | 360 |
| 30 | `process/WORKING_AGREEMENT.md` | 361 |
| 31 | the two baselines of substrate-ui | 362 |
| 32 | the line of substrate-ui's runbook | 363 |
| 33 | `docs/design/interactive-agent.md`, `docs/design/output-conformance-design.md` | 364 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 321 | the-examples-are-listed | finish | `examples/__init__.py` | 010, every example |
| 322 | the-examples-have-their-guide | add | `examples/README.md` | every command, 110 |
| 323 | the-form-lists-the-modules-of-the-examples | finish | `FORM-substrate.md` | 145, 321, 322 |
| 324 | the-structure-test-reads-the-examples | finish | `tests/test_structure.py` | 261, 321–323 |
| 325 | a-fresh-run-writes-the-committed-records | add | `test_committed_records.py`; `test_golden_master.py` goes | 014, every record |
| 326 | a-reference-names-an-attribute | add | `tests/cli/test_utils.py` | 043 |
| 327 | every-example-runs-as-a-command | add | `test_examples_as_commands.py`; `test_examples_through_the_command_line.py` goes | 325, 326 |
| 328 | the-old-test-of-the-configurations-goes | remove | `test_examples_are_declarations.py` | 325 |
| 329 | a-review-ends-at-any-quorum | add | `test_code_review_quorum.py` | 101 |
| 330 | the-tests-of-three-topologies-at-once-go | remove | `test_topology_pressure.py`, `test_topology_replay.py` | 175, 182, 327, 329 |
| 331 | a-live-model-reviews-code | add | `test_code_review_real_model.py`; `test_real_model_demos.py` goes | 016, 101, the other live tests |
| 332 | the-wheel-is-tested-without-the-old-examples | finish | `tests/test_installed_public_examples.py` | none |
| 333 | the-record-script-leaves-the-old-examples | finish | `scripts/gen_topology_records.py` | 014, 015, 325 |
| 334 | the-runbook-has-its-seventh-round | add | `RUNBOOK-2026-12-19-substrate-r7.md` | 120, 322 |
| 335 | the-readme-runs-an-example | finish | `README.md`, `docs/README.md` | 260, 322, 334 |
| 336 | the-guide-for-contributors-names-the-records | finish | `CONTRIBUTING.md` | 333, 334 |
| 337 | round-six-of-the-runbook-is-archived | move | the old runbook | 334–336 |
| 338 | the-topology-guide-adds-an-example | finish | `docs/adding-a-topology.md` | 322, 333 |
| 339 | the-catalogue-names-the-examples | finish | `docs/application-catalogue.md` | 140, 321, 322 |
| 340 | the-architecture-pages-place-the-examples | finish | two pages of `docs/architecture/` | 321, 322 |
| 341 | the-demo-reads-the-records-of-the-examples | finish | `demo.sh`, `docs/demo.md` | 224, 230, 237, 260, 322 |
| 342 | a-topology-as-a-tool-in-todays-forms | finish | `docs/design/substrate-as-a-tool.md` | 177, 197, 237 |
| 343 | the-tool-loop-page-names-the-examples | finish | `docs/tool-loop/tool-loop-futures.md` | 199, 230, 237 |
| 344 | two-design-pages-name-the-examples | finish | two documents | 110, 321, 322 |
| 345 | the-tutorial-points-to-the-examples | finish | `docs/tutorial.md` | 260, 322, 338 |
| 346 | the-old-package-lists-what-stays | finish | the old `__init__.py`; the old `README.md` goes | 322, 334, 335, 337 |
| 347 | the-old-ci-configurations-go | remove | `ci_configurations.py` | 325–339 that named it, 346 |
| 348 | the-old-adversarial-pair-goes | remove | module and record | 331, 347 |
| 349 | the-old-pair-coding-goes | remove | module and record | 330, 331, 347 |
| 350 | the-old-recursive-decomposition-goes | remove | module and record | 330, 331, 347 |
| 351 | the-old-code-evolution-goes | remove | module | 332 |
| 352 | the-old-calculator-goes | remove | package and record | 203, 332 |
| 353 | the-old-debate-goes | remove | module and record | 118, 331, 347 |
| 354 | the-old-fusion-cell-goes | remove | module and record | 132, 331, 347 |
| 355 | the-old-dilemma-goes | remove | module and record | 125, 331, 347 |
| 356 | the-old-natural-conversation-goes | remove | module and two records | 139, 331, 339, 344, 347 |
| 357 | the-old-conversation-engine-goes | remove | package; one line of `FORM-substrate.md` | 323, 324, 353–356 |
| 358 | the-old-game-of-life-goes | remove | module and two records | 344, 347 |
| 359 | the-old-reference-topologies-go | remove | package | **262**, 346–358 |
| 360 | the-codes-are-on-for-the-command-line | finish | `pyproject.toml` | 012, 055, 359 |
| 361 | the-registry-names-the-homes-of-the-examples | finish | `process/WORKING_AGREEMENT.md` and its archived copy | 018, 145, 346–360 |
| 362 | the-apps-baselines-follow-the-examples | finish | two baselines, **in substrate-ui** | 262, 346–359 |
| 363 | the-apps-runbook-names-round-seven | finish | the runbook and its archived copy, **in substrate-ui** | 337, 362 |
| 364 | two-dated-designs-name-no-bundled-catalogue | finish | two documents | 321 |

Build order: 321 to 358, then 262 of the references group, then 359 to 364. Card 262 waits for 336, 341, 342 and 343. Card 359 waits for 262, because `scripts/gen_walkthrough_records.py` imports `spec_references`.

Cards 362 and 363 are committed in substrate-ui, on its branch `pass4`. From the first removal until card 362 that repository's hook refuses a commit, because its baselines name files that are gone; no card commits there in between.

A record is one folder that a script wrote, and a package is one thing when it is removed whole.

## The gate of pass 4

| The plan's gate | What makes it true |
| --- | --- |
| Every example runs with `python -m` and its own flags | `test_an_example_runs_with_python_m`, card 327, starts all 18. An assertion of card 322 looks each flag up in the example's `--help`. Each `test_command_line.py` runs `main()`, and with some of the flags: 121, 128, 135, 143, 169, 176, 183, 194, 202, 227, 233, 240, 247, 252, 259, 288, 293, 300. See "Flags without a test of their own" |
| and has a committed CI-mode record | `test_an_example_has_a_committed_record` and `test_a_fresh_run_writes_the_committed_records`, card 325; `scripts/diff_regenerated_records.py`, 20 of 20, card 333 |
| Every example that calls a model also has a real-model walkthrough | 15 `test_real_model.py`: 122, 129, 136, 144, 169, 176, 184, 195, 202, 227, 233, 240, 247, 252, 259. The third assertion of card 331 asks for each |
| No example uses a deprecated form | the two commands under "The search for deprecated forms". Over the quoted examples they find none, and they are run again at the close (G2) |
| `ANN401`, `SLF001` and `FBT001` are on for the examples and the command line and find nothing | card 360: no ignore names `cli/` or the top-level `examples/`, and `ruff check .` passes |

What stays in `src/substrate/examples/` is not judged by the gate, as the plan says, and keeps its ignore of `ANN401`.

### The search for deprecated forms

From the root of substrate. `-P` and not `-E`, because `git grep -E` does not read `\b` on this machine. The first prints nothing and exits 1; the second prints `none`.

```
git grep -nP 'KindBuffer|BufferView|KindCount|PerKindLatest|StartedCompletedCounts|Fragment|ExternalEvent|external=|Embedded|TopologyBuilder|\bRuntime\b|baseline=|\.definition import|substrate\.runtime|testing_support|producer\.failure|when=lambda' -- examples

python3 - <<'END'
import ast
from pathlib import Path
found = []
for path in sorted(Path("examples").rglob("*.py")):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    functions = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    for node in ast.walk(tree):
        if isinstance(node, ast.keyword) and node.arg == "when":
            rule = node.value
            if isinstance(rule, ast.Lambda) or (isinstance(rule, ast.Name) and rule.id in functions):
                found.append(f"{path}:{rule.lineno}")
print("\n".join(found) or "none")
END
```

The second finds a bare function as a Trigger's `when`, also one that has a name, which `docs/api.md` calls deprecated. It found two before cards 283 and 289 were corrected.

### Flags without a test of their own

Eight flags are not in their example's `test_command_line.py`: `--task` of `best_of_n_verified`, `code_synthesis`, `pair_coding`, `recursive_decomposition` and `tool_loop`; `--question` of `ensemble`; `--elite-size` and `--patience` of `code_evolution`. Each goes to the parameter of the class that has its name or its meaning. The gate asks that the example run with its flags, which the assertion of card 322 and card 327 show.

## The lines the other decks leave to this group

| Deck | Line | Answer |
| --- | --- | --- |
| shared | `WORKING_AGREEMENT.md`: `on_failure`, the record scripts, the shared modules, Jinja2 | 361 |
| shared | the test in the place of the golden master | 325; it reads each `RUNS` |
| shared | `gen_topology_records.py` loses the old configurations | 333 |
| shared | `examples/__init__.py` | 321 |
| shared | `substrate.examples` in the contracts | stays until pass 5; card 360 says so |
| shared | `_require` of `test_real_model_demos.py` | 331 |
| command line | the ignore of `cli/` | 360 |
| command line | the baselines of substrate-ui | 362 |
| command line | the row of the CLI | 361 |
| conversations | the old files; `test_real_model_demos.py`; the catalogue; the handoff; the registry; `names.json`; `examples/__init__.py` | 353–357; 331; 339; 344; 361; 362; 321 |
| loops | the old modules and records; the files that import them | 348–352; 325, 327, 330, 331, 333 |
| loops | a place for the replay checks of `test_topology_replay.py` | 327 and 329; Level 3b and the count of decisions are in `tests/record/test_replay.py` |
| loops | four documents, the registry, the baselines | 339, 342, 343, 345; 361; 362 |
| references | the five documents that name the old records | 336, 341, 342, 343 |
| references | the check while the code is being written | 341; its fourth assertion finds the first `DeclarationChecked` before the last `CodeChunk` |
| references | the Producer that `demo.sh` names by its instance | 341 finds it in the record |
| references | `adding-a-topology.md`, `README.md`, `test_installed_public_examples.py`, the registry | 338, 335, 332, 361 |
| no model | the old module and records; `examples/README.md`; the research directions | 358; 322; 344 |

## Comment 29, its substrate half

The plan gives the substrate half of comment 29 to this pass. The comment stands in `../substrate-ui/topologies/session/__init__.py`. What it asks of substrate's examples, and who carries it out:

| What the comment asks | Cards |
| --- | --- |
| the dilemma played "with any model that you want" | 127, with a live test in 129; `--model` for every example that calls a model, 010 |
| templates for prompts and for turns, not "written all over and over again" | 008 and 108, and the templates of each example: 116, 117, 123, 124, 130, 131, 138, 162–164, 171, 178, 189, 222, 228, 234, 241, 253, 254 |
| "a couple examples that have nothing to do with models" | 289–300, the word count and k-means; 281–288, the Game of Life |
| "standards for organization on both sides": the examples' side | 323 and 324, one layout that a test holds; 338 says how an example is added |

The text of the comment stays for now. It also speaks of the session's own topologies, which are pass 5's, and goes in that pass with the file it stands in.

## Gaps in the plan that were filled

| Gap | Filled with | Ground |
| --- | --- | --- |
| The form's tree of `examples/` gives the modules by a pattern, so a test cannot compare it | the tree names every module, and the second tree of `conversation/` goes | `python-form.md`, "The structure test": "every folder and module by name"; rule 16 |
| What the structure test asks of the prompts and the records | nothing; it compares what is outside `templates/` and `records/` | they are data; card 325 compares the records, and the examples' tests the prompts |
| Whether the examples' errors need the library's base | no | the form, "Errors", of the packages that leave |
| How `python -m` is tested for all | a process for each, on the stand-ins | rule 21; docs.python.org, `__main__` |
| Where the code review's share of three files goes | `tests/topologies/code_review/`, two files | `CHUNKS.md`; rule 10 |
| What the wheel's test runs, with no example in the wheel | the CI configuration of `code_review`, which it holds | rule 12 |
| How `docs/demo.md` quotes records that a script writes again | it names the events and Triggers, and the demo prints the lines | rule 16; card 341 looks each name up in the records |
| Whether the runbook is edited or gets a round | round 7; substrate-ui's is edited in place | each repository's working agreement |
| What happens to the setting of card 012 that silences an unmatched import | it goes | import-linter documentation: the default is `error`; every import is now made |
| In what order the old modules go | the CI configurations first, then each example, the engine after its four | the import graph |

No card puts a module where the form does not.

## Left as it is

- `CHANGELOG.md`: passes 1 to 3 added no entry, and the runbook writes the entry before a release ("Build and release — PyPI").
- `runs/`, where an example writes without `--root`, is not in `.gitignore`. `substrate run` has the same default.
- `docs/adding-a-topology.md` still teaches with a function that returns a `Topology`. The library supports it, and the section on examples asks for a named class.
- The section "What pass 4 changes in the tree above" of `FORM-substrate.md` is the supervisor's to bring up to date for pass 5 (F4).

## Cross-package

Files outside the group's list that a card changes or creates: `tests/cli/test_utils.py` (326); `docs/README.md` (335); `FORM-substrate.md` (323 and one line in 357); `tests/topologies/code_review/`, two new files (329, 331); `process/archive/`, two files (337, 361); `../substrate-ui/RUNBOOK-2026-12-18-project-r13.md` and its archived copy (363); two dated designs in `docs/design/` (364).

For pass 5: the three modules, `manifests/`, `templates/`, `tests/examples/fanout_review/test_old_fanout_review_module.py` and the ignore of `src/substrate/examples/` go together. `tests/test_structure.py` names `examples` itself, so the tests stay where they are.

## Probes

Each in the scratchpad, outside any copy of the tree (K3). Programs read the cards and wrote to none.

- The new files that the cards of the other groups quote, as corrected after the review, were copied into an empty folder, and the texts of this group's cards with them. The library they ran on is today's, `src/substrate/` at `27931d79`. Over them: the two searches for deprecated forms find nothing; the three codes of the pass find nothing; the contract of card 012 without its setting is kept by import-linter, 134 files; the check of names of substrate-ui finds the word `ref` in two modules.
- The CI configurations of the 18 examples ran and wrote their records. Then `test_committed_records.py` passes, 36 tests; `test_examples_as_commands.py`, 60; and `demo.sh` ends with exit code 0 and three replays verified.
- The tests of the single examples pass, without the live ones. Five of the eight cases of `test_old_fanout_review_module.py` fail on the module as it stands, and all eight pass on it as card 263 mends it.
- `tests/test_structure.py` as card 324 leaves it, with the tree of card 323: the 115 checks of `examples/` pass. Its checks of `src/substrate/` were not judged, because the folder held only part of the package.
- `tests/cli/test_utils.py` as cards 041 to 043 and 326 leave it passes on their `utils.py`, 13 tests.
- ruff's lint and format pass on all of this Python.
- Every old block of the cards that change a file stands once, in the tree or in the earlier card the card names.
- The shell of 191 assertions and commands parses.
- The first assertions of cards 262 and 346 to 359 were run on today's tree. Each file they name is changed or removed by a prerequisite, but for one: `.substrate/memory/project-assay-roadmap.md`, a dated note, which card 357 leaves out of its search. No other of these searches finds anything in `.substrate/`.
- `substrate conformance --no-perf` ran, for the line `docs/demo.md` quotes.

Not run by this group: the two record scripts, the build of the wheel, mypy, and the live tests. The build is their test (direction 25).

## Files read

Every file of the group was read in full before its card was written: the old face, `ci_configurations.py` and the old guide, the seven tests, the script, the form, `pyproject.toml`, the runbook, the working agreement and each document. Most were printed whole with `cat`, and the working agreement was read with the Read tool; `docs/research/topology-research-directions.md` was printed in two parts. T2 asks for a Read of each, which these are not.

The old modules that cards 348 to 359 remove, and the three that stay, were read in full after those cards were written. The reading changed no card: the three that stay import none of the others. The old records were not read; no card quotes them.

Of the two designs of card 364, the lines the search gave and those around them were read.

Of the other groups' cards, read in full: 001, 012, 013, 014, 018, 137, 145, 260, 262 and 263. Of the rest, the edits were read of the cards that give each example its `topology.py`, `ci_configuration.py` and `command_line.py`, and of 006, 008, 010, 015, 016, 101, 110, 203 and 204; of 041 to 055 the tests' names, and the parts of 042, 043, 050 and 055 that these cards quote or rely on. Of `../substrate-ui/scripts/baselines/names.json`, the lines a search gave.

# Deck: substrate-tests-and-scripts, writer a, cards 301–325

The group is `scripts/`, `tests/scripts/`, `tests/test_structure.py`, and the tests of `bus`, `event`, `producer`, `route`, `termination`, `topology`, `trigger`, `view` and `predicate`, all in substrate. `tests/record/` and `tests/runtime/` are writer b's. The cards are written against substrate `28afd394` and quote each file as cards 001 to 186 leave it. substrate-ui was read at its state of 2026-12-19. Cards 326–330 are unused, and no row is left unwritten.

Cards 301 to 324 are committed in substrate and run after 186, in the order of their numbers. Card 325 is committed in substrate-ui and runs after 350.

## Concerns

From the plan, pass 5, the form, "Tests" and "Tooling", and `CHUNKS.md`:

1. Rules 11 to 21 for every script, and no flag, output, check, name, place or exit code lost.
2. Rule 21 for every test, and no assertion lost.
3. Every code of the standard on for `scripts/`, `conftest.py` and `tests/`, but for `INP001`, which does not apply to them, and for writer b's two folders.

## Searches

Run from the root of substrate.

### S1. The codes

`ruff check --isolated` with the 30 codes of the standard but `INP001`, over the group's files, `conftest.py`, `tests/conftest.py` and `tests/test_*.py`: 37 findings.

```
conftest.py:61                                      PLC0415           card 316
tests/conftest.py:27                                PLC0415           card 316
scripts/gen_topology_records.py:68,69               PLC0415           card 308 (card 171 takes line 69 out)
scripts/probe_provider_rate_limit.py:175            ASYNC230          card 307
scripts/wrap_comments.py:201                        FBT001            card 310
tests/scripts/test_run_tool_agent.py:24,25          SLF001            card 306
tests/producer/test_composition.py                  RUF012, 5 PLC0415 card 318
tests/producer/test_on_failure.py                   7 ANN401          card 319
tests/producer/test_producer_runs_from_declaration.py  3 PLC0415      card 319
tests/topology/test_builder_equivalence.py:171      PT011             card 321
tests/topology/test_typed_topology.py:50            FBT001            card 322
tests/topology/test_describe.py:118                 ANN401            card 323
tests/topology/test_validate.py                     11 ANN401         card 323
```

### S2. Who runs or names a script

`git grep` of each script's name in both repositories. By path: substrate's hook runs `format_staged.sh`, `strip_comments.py`, `check_package_names.py`, `check_string_loads.sh` and `check_status_literals.sh`; CI runs three of the checks; substrate-ui's hooks run `format_staged.sh`, `check_status_literals.sh` and `strip_comments.py`; `Dockerfile.arena` runs `run_tool_agent.py`; three lexicons of substrate-ui name their builder. None of them moves or is renamed.

### S3. Deprecated paths

`grep -rnE "\.definition import|runtime\.(execution|run_result)"` over the group: `eval_agent_models.py`, `run_tool_agent.py`, `gen_fixture_records.py` (305, 306, 308), `test_composition.py` and `test_producer_runs_from_declaration.py` of `producer/` (318, 319), `test_routes.py` (320), `test_typed_topology.py`, `typed_topology_negatives.py` (322) and `test_describe.py` (323). `producer/definition.py` stays named once, for `ProducerFactory`, which only it holds.

### Found by reading

| Where, at `28afd394` | What | Card |
| --- | --- | --- |
| `check_package_names.py:59` | `main` lists, reads, compares and prints | 301 |
| `build_lexicon_kobak.py:35` | one function reads two files and chooses, with `p1`, `q2`, `q3` | 302 |
| `build_lexicon_liwc2007.py:76` | `main` writes the lexicon's text out among the files | 303 |
| `agent_arena.py:54` | three outcomes as strings, six arguments | 304 |
| `eval_agent_models.py:57,70` | a judge typed `object`, called under a `type: ignore` | 305 |
| `probe_provider_rate_limit.py:40` | the environment is read when the module loads; one row is built in two places; every worker writes one list | 307 |
| `strip_comments.py:53,71,83,137` | one walk written twice; a loop of 26 lines that groups and decides | 309 |
| `wrap_comments.py:172–253` | `dict[str, Any]` through four functions | 310 |
| `gen_topology_records.py`, `gen_fixture_records.py`, `test_wrap_typescript.py` | each changes `sys.path` | 308, 310 |
| six shell scripts | a description that tells history, and comments below it | 312–314 |
| `test_structure.py:185` | seven rules in one test | 315 |
| `test_format_staged.py:48`, `test_strip_comments.py:94`, `test_builder_equivalence.py:106`, `test_typed_topology.py:153` | several behaviors in one test | 311, 309, 321, 322 |
| `test_composition.py:372` of `producer/` | imports a private function | 318 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 301 | the-gate-of-package-names-names-its-steps | finish | `check_package_names.py` | 011 |
| 302 | the-excess-words-are-chosen-by-named-rules | finish | `build_lexicon_kobak.py` | none |
| 303 | the-categories-of-liwc-are-read-in-one-place | finish | `build_lexicon_liwc2007.py` | none |
| 304 | a-run-in-the-arena-has-an-outcome | finish | `agent_arena.py` | none |
| 305 | a-task-for-the-agent-brings-its-judge | finish | `eval_agent_models.py` | 014, 061, 178 |
| 306 | the-scripts-two-suites-are-public | finish | `run_tool_agent.py`, its test | 014, 061, 178 |
| 307 | the-probe-is-handed-its-settings | finish | `probe_provider_rate_limit.py` | none |
| 308 | the-record-scripts-import-at-their-top | finish | `gen_topology_records.py`, `gen_fixture_records.py` | 161, 171 |
| 309 | what-is-stripped-is-found-in-named-steps | finish | `strip_comments.py`, its test | none |
| 310 | a-typescript-comment-has-a-type | finish | `wrap_comments.py`, its test; the comments of `typescript_comments.cjs` | none |
| 311 | a-staged-file-is-formatted-one-thing-at-a-time | finish | `test_format_staged.py` | 309, 310 |
| 312 | the-two-grep-gates-say-what-they-check | docstring | `check_status_literals.sh`, `check_string_loads.sh` | 011, 113 |
| 313 | the-two-local-runs-of-ci-say-what-they-run | docstring | `ci_local.sh`, `ci_local_ubuntu.sh` | none |
| 314 | the-guard-and-the-formatter-say-what-they-do | docstring | `check_deprecated_preserved.sh`, `format_staged.sh` | none |
| 315 | each-rule-of-a-module-has-its-test | finish | `test_structure.py` | 012, 112, 161 |
| 316 | the-live-events-of-a-test-are-a-plugin | move | `conftest.py`, `tests/support/live_events.py`; an import of `tests/conftest.py` | 012, 184 |
| 317 | an-event-is-tested-by-what-it-holds | finish | `test_event_types.py` | none |
| 318 | an-embedded-run-is-tested-on-its-two-records | finish | `tests/producer/test_composition.py` | 112, 115 |
| 319 | a-body-is-tested-by-the-events-it-gives | finish | two tests of `producer/` | 318 |
| 320 | a-route-is-tested-by-the-run-it-feeds | finish | `test_routes.py` | 112, 118 |
| 321 | the-builder-is-tested-behavior-by-behavior | finish | `test_builder_equivalence.py` | none |
| 322 | a-declaration-is-tested-one-promise-at-a-time | finish | `test_typed_topology.py`, `typed_topology_negatives.py` | 014, 184 |
| 323 | two-tests-of-the-topology-say-what-they-take | finish | `test_describe.py`, `test_validate.py` | 321, 322 |
| 324 | the-codes-are-on-for-the-scripts-and-the-tests | finish | `pyproject.toml` | 306–308, 310, 316, 318, 319, 321–323, and the earlier cards for the other folders of `tests/` |
| 325 | the-apps-baselines-hold-no-count-that-is-gone | finish | two baselines of substrate-ui | 186, 301–324, 331–350 |

## Coverage

Read whole, and no change is needed:

- `scripts/diff_regenerated_records.py`
- `scripts/_deprecated/`, two scripts: their README keeps the bodies as they were, and no code finds anything in them
- `tests/scripts/test_gen_topology_records.py`
- `tests/bus/`, four files; `tests/event/test_kinds.py` and `test_vocabulary_parity.py`
- `tests/predicate/`, `tests/termination/`, `tests/trigger/`, `tests/view/`, seven files
- `tests/producer/`: `test_exceptions.py`, `test_input_producer.py`, `test_start.py`, `test_topology_producer.py`
- `tests/topology/`: `test_composition.py`, `test_declaration_state_shared.py`, `test_joins.py`, `test_run.py`, `test_run_start.py`, `test_runtime.py`

Every other file of the group is in the table. `scripts/strip_comments.cjs` and `typescript_comments.cjs` are not on the list of `CHUNKS.md`; they were read, and card 310 changes two comments of the second.

Where the assertions of a split or joined test stand is in its card: 306, 309, 311, 315, 318, 319, 321, 322. No test needs an ignore for a private member.

## Cross-package

Files outside the group that a card changes: `conftest.py` and `tests/conftest.py` (`closing`), `tests/support/live_events.py`, new (316), `pyproject.toml` (324) and two baselines of substrate-ui (325).

For the groups that follow:

- **Writer b:** card 324 narrows the block `"tests/**"`, and leaves the codes of the two folders on one line each, `"tests/record/**"` and `"tests/runtime/**"`. Card 349 takes out those two lines, and needs nothing else of it. No entry is written for the files at the top of `tests/`, because no code finds anything in them once card 316 is built. Card 350 runs before 325. `gen_fixture_records.py` still imports three names of `tests/record/record_topologies.py`.
- **`research-assay`, `research-swebench`:** 324 quotes the comment above the ignores, which also speaks of research. `gen_topology_records.py` now imports `swebench_repair_ci` at its top; card 273 keeps the name.
- **`closing`:** `OUTSIDE_LIBRARY` in `tests/test_structure.py` stays as it was. When `examples` leaves the wheel's `packages`, `example_topologies` still puts the repository's root on the path of the editable install, which card 308 relies on.
- **After pass 6:** `_Part` in `test_dispatch.py` and `_DeafProjection` in `test_validate.py` carry `@dataclass`, and four tests of `test_typed_topology.py` use the annotation of `Topology`.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| Where the fixture of the live events stands | `tests/support/live_events.py` | rules 7 and 10: a helper that several test folders share, named for what it holds |
| How it is loaded after the bytecode is cleared | `config.pluginmanager.import_plugin` in `pytest_configure` | pytest's reference for plugins; a probe of three small files |
| Whether a script may rely on the editable install to find `research` and `tests` | it may | every command of the runbook goes through `uv run`, and the `.pth` file of the environment holds the root |
| The second way `wrap_typescript` had, without lifting | the caller leaves those comments out | rule 14 |
| The names of private steps and of tests | chosen by the cards | a name inside a part is left to the writer |

## To report

- **The new code has not been run.** A check that would have lifted the cards' code into copies of the scripts was refused by the session's permission check, and it was not done another way. Cards 302 to 323 were checked by reading alone. Each card that rewrites Python ends its edits with `ruff format` on its files, so a line broken differently stops no builder.
- **Cards 309 and 310 carry the comparison themselves:** the old script and the new one over both repositories' files, before the commit. Cards 302 and 303 cannot do so, because the inputs of the two lexicons are in neither repository.
- **`agent_arena.py --help`** prints its description with its lines as written, where argparse ran them together. No other text of a script's output changes, but for one heading of `ci_local.sh`, which loses the number of a sprint.
- **The rows of the probe's CSV** retain completion order, including ties in whole milliseconds. The E5 correction to 307 uses an asyncio queue rather than sorting each worker's rows, and checks an equal-millisecond pair that finishes in reverse worker order.
- **The review mended four cards** (`reviewer-04.md`, findings 1, 2, 4 and 7). 305: the verdict `PASS` carries the ignore of `S105`. 309: a body of two strings on one line stops the script with an error, as today, and the card's comparison tries it. 315: the tests of `__all__` ask what the old test asked. 325: it counts the scripts and the tests of substrate alone, and its note on the two gates says what each card does to them.
- **The app's lines for `research/`** are tightened by no card. They may hold more than is left, and the gates pass.
- **An arena run's `SOFT` and `CRASH`** still rest on the words `FinalAnswer:`, `ProducerFailed` and `PredicateQuarantined` in the output, as before.

## How it was read, and the probes

Read whole with Read: the standard, its template, the runbook, the directions, the plan, the checklist, both forms, `CHUNKS.md`, the four decks of the substrate groups, the documents of `sdd-kit-3/` but its templates and example, which were read whole with `cat`, and every Python script but the two retired ones. Read whole with `cat -n`: the shell and JavaScript files, the two retired scripts and the tests but `producer/test_composition.py` and `test_structure.py`, which were read with Read. Of the earlier cards, read whole: 003 to 005, 010 to 012, 014, 061, 112, 113, 123, 161, 171, 178, 183, 184 and 186, which are those that name a file of this group among what they change. Read in part: 115, 137, 273, 339, 349 and 350. Of the others only the rows in their decks were read.

Probes: `import_plugin` with an autouse fixture, in three small files in the scratch folder; a Producer that raises, whose run is finalised with the error on its record; `dataclasses.replace` on a Topology; today's suite with `SUBSTRATE_TEST_EVENTS=1`, which prints the events only with `-s`; `check_deprecated_preserved.sh` and `check_status_literals.sh` as they are. No card was applied to any copy of the tree.

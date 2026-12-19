# Deck: subscription, cards 331–347

The group is the 24 files `CHUNKS.md` lists under "subscription": 18 in substrate and 6 in substrate-ui. The cards are written against substrate `0dca9921` and substrate-ui `20e445e1`. All 24 files were read in full with the Read tool, and so were the two files outside the list that a card changes, `topology/topology.py` and `tests/record/test_inspect.py`. Cards 348–380 are unused.

## Concerns

From pass 3 of the plan:

- `Subscription`: "Removed; what a View, Trigger or Route listens to is its own `on`".
- `ViewShape`: "Removed; the parts are the types".

`CHUNKS.md` adds how the old View form, which stays until pass 6, goes on without them: the projection it makes names what it listens to with `kinds` and `producers`, the two names a View already answers. This settles the rows that `DECK-closing.md` and `DECK-callers.md` left standing.

`CHUNKS.md`, under "speed", adds: "Nothing may be slower than pass 2." The writer of `speed` found two costs in files of this group, the last two under "Found by reading".

## Searches

Run at `0dca9921` and `20e445e1`. `UI` is `../substrate-ui`.

### S1. The two names, and the attribute

`git grep -nP '\b(Subscription|ViewShape|subscription)\b' -- src tests research scripts docs/api.md docs/tutorial.md docs/adding-a-topology.md docs/architecture docs/tool-loop docs/replay.md README.md pyproject.toml`, less the run records and a tokenizer's data:

```
docs/api.md:78,731,734
src/substrate/__init__.py:21,227
src/substrate/event/__init__.py:3,5,76
src/substrate/event/event.py:3,32
src/substrate/event/lifecycle.py:59                          a field of TriggerManifest
src/substrate/examples/spec_references/pipeline.py:13,72
src/substrate/record/projections/graph.py:89                 reads that field
src/substrate/record/projections/provenance.py:16,46,55,59
src/substrate/topology/topology.py:157,163,167               three refusals
src/substrate/topology/topology.py:214                       writes that field
src/substrate/trigger/context.py:16,24
src/substrate/view/__init__.py:18,23
src/substrate/view/definition.py:5,7
src/substrate/view/standard.py:15,38,52,66,80,94
src/substrate/view/view.py:11,21,23,59,66,71,72
tests/event/test_event_types.py:3,8,49,52
tests/fixtures/characterization/resume.frames.json:87        that field
tests/runtime/test_robustness_failures.py:7,50,63
tests/runtime/test_runtime_liveness.py:3,16,130-133,135
tests/topology/test_describe.py:74,79                        that field
tests/topology/test_validate.py:12,36
tests/view/test_standard.py:86
tests/view/test_view.py:8,47,89,108
```

`git grep -nwE 'Subscription|ViewShape' -- process/WORKING_AGREEMENT.md`: lines 59 and 128.

In UI, `git grep -nP 'subscription|Subscription' -- '*.py'`, outside `process/` and `_deprecated/`:

```
gen_demo_records.py:36,101
harness/fixtures/code/models.py:81                           the English word
substrate_boundary.py:16,211
tests/orchestration/applications/test_one_shot_runs_report.py:16,352
tests/orchestration/session/test_defect_turn_state_view.py:51
topologies/session/views/projections.py:26,70,87,151,204,236
vulture_whitelist.py:35
```

### S2. The methods of `Subscription`

`git grep -nE '\.is_empty\(|\.matches\(' -- src tests research`: `matches` is called at `provenance.py:59`, and both by the tests of the class alone.

### S3. The refusal's words

`git grep -nE 'subscription is empty|subscribe to' -- src tests research docs scripts`: the three lines of `topology.py`, `test_robustness_failures.py:63`, and old drafts of the specs. In UI nothing.

### Found by reading

- `Subscription.matches` and `Dispatch.parts_reached_by` hold one rule twice: the event's kind, its Producer's kind, or its Producer's instance. Card 332 leaves the Bus's.
- The refusal tells the author of a Trigger to subscribe to "a kind/producer", and a Trigger cannot listen to a Producer. Card 336.
- No test asked `view_at` about a View that listens to a Producer. Card 333.
- The whitelist line of card 250 is not needed once no class sets `subscription`. Card 340.
- `trigger/context.py:58`, `_held_name`, builds the namespaced name at every read of a View or a Slot, with a namespace or without. Card 334.
- `view/standard.py:140`, `_count_instance`, copies its whole count at each start and end of a Producer. Card 347.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 331 | a-projection-names-its-kinds-and-producers | add | `view/view.py`, `tests/view/test_view.py` | none |
| 332 | the-standard-projections-name-what-they-listen-to | retarget | `view/standard.py`, `record/projections/provenance.py` | 331 |
| 333 | view-at-is-tested-by-producer | finish | `tests/record/test_inspect.py`, `tests/runtime/test_runtime_liveness.py` | 332 |
| 334 | a-context-holds-views | finish | `trigger/context.py` | none |
| 335 | the-pipeline-declares-its-view | retarget | `examples/spec_references/pipeline.py` | none |
| 336 | a-part-that-listens-to-nothing-is-refused-by-on | finish | `topology/topology.py`, `tests/runtime/test_robustness_failures.py` | 331 |
| 337 | two-tests-read-kinds-and-producers | retarget | `tests/topology/test_validate.py`, `tests/view/test_standard.py` | 331 |
| 347 | instances-are-counted-in-place | finish | `view/standard.py`, `tests/view/test_standard.py` | 332, 337 |
| 338 | ui-session-views-name-their-kinds | retarget | UI `topologies/session/views/projections.py`, `test_defect_turn_state_view.py` | 331–337, 347 |
| 339 | ui-the-demo-view-is-a-view | retarget | UI `gen_demo_records.py`, `substrate_boundary.py` | 338 |
| 340 | ui-the-last-use-of-subscription-goes | retarget | UI `test_one_shot_runs_report.py`, `vulture_whitelist.py` | 338, 339 |
| 341 | the-view-faces-drop-view-shape | remove | `view/__init__.py`, `view/definition.py` | 332, 334 |
| 342 | the-view-says-what-it-listens-to-itself | remove | `view/view.py` | 331–341 |
| 343 | the-public-api-drops-subscription | remove | `src/substrate/__init__.py`, `docs/api.md` | 340, 342 |
| 344 | the-event-face-drops-subscription | remove | `event/__init__.py`, `tests/event/test_event_types.py` | 333, 336, 337, 340, 342, 343 |
| 345 | the-subscription-goes | remove | `event/event.py` | 331–344 |
| 346 | the-working-agreement-drops-both-rows | finish | `process/WORKING_AGREEMENT.md` | 342, 345 |

**Build order: 331–337, 347, 338–346.** Cards 338 to 340 are committed in the substrate-ui worktree, on its branch `pass3-run2`. Card 338 begins by installing the substrate of 331 to 337 and 347 there, and card 345 ends by installing the finished one.

Three files are changed by two cards: `view/view.py` (331, 342), `view/standard.py` (332, 347) and `tests/view/test_standard.py` (337, 347). Card 331 lets a View read either kind of projection, the users move, and card 342 takes the old read out. So substrate-ui works after every card: on the copy installed before this deck until 338, and on the new one after it. No card changes a committed run record.

Cards 301 to 308 of the group `speed` change none of these files. Card 301 rewrites the body of `Dispatch.parts_reached_by`, which card 332 calls, and keeps its interface, so the two decks can be built in either order.

## Every instance and its card

| Instance | Card |
| --- | --- |
| S1 `view/view.py` | 331, 342 |
| S1 `view/standard.py`, `provenance.py`; S2 `matches` | 332 |
| S1 `test_runtime_liveness.py` | 333 |
| S1 `trigger/context.py` | 334 |
| S1 `pipeline.py` | 335 |
| S1 and S3 `topology.py:157,163,167`, `test_robustness_failures.py` | 336 |
| S1 `test_validate.py`, `test_standard.py` | 337 |
| S1 `test_view.py` | 331 |
| S1 UI `projections.py`, `test_defect_turn_state_view.py` | 338 |
| S1 UI `gen_demo_records.py`, `substrate_boundary.py` | 339 |
| S1 UI `test_one_shot_runs_report.py`, `vulture_whitelist.py` | 340 |
| S1 `view/__init__.py`, `view/definition.py` | 341 |
| S1 `src/substrate/__init__.py`, `docs/api.md` | 343 |
| S1 `event/__init__.py`, `test_event_types.py` | 344 |
| S1 `event/event.py` | 345 |
| S1 `WORKING_AGREEMENT.md` | 346 |
| The namespaced name, `trigger/context.py:58` | 334 |
| The copied count, `view/standard.py:140` | 347 |
| S1 the field of `TriggerManifest` | none; see "Settlements" |
| S1 UI `harness/fixtures/code/models.py` | none: "local / subscription" is said of a payment |

Every file of the group's list is in this table.

## Cross-package

| File | Card | Why |
| --- | --- | --- |
| `src/substrate/topology/topology.py` | 336 | its refusals name a subscription |
| `tests/record/test_inspect.py` | 333 | the test of `view_at` by Producer goes with its neighbours |

For the supervisor:

- `CLOSE.md` says that `Subscription` and `ViewShape` are not removed, and its list "Left for later passes" names them under pass 6. Both lines are out of date after card 345. The old View form and the five projection classes stay on that list.
- The specs under `docs/specs/` name `Subscription`. The plan's pass 6 amends them.

## Settlements

- **The old read stays for eleven cards.** Between 331 and 342 a View reads `getattr(projection, "subscription", projection)`. Ground: the plan, parallel change; a `Subscription` already answers `kinds` and `producers`, so one line serves both.
- **`view_at` uses `Dispatch`.** Ground: rule 12; comment 8 and technical spec §6.5 put the rule in the Bus. The layers contract sets `record/projections/` above `bus/`, and `projections/graph.py` already imports from it.
- **`view_at` still takes the five projections, named one by one.** Ground: the plan keeps the old form until pass 6; "the parts are the types", so no new Protocol takes the place of `ViewShape`. Nothing gives `view_at` another class.
- **`TriggerManifest.subscription` keeps its name.** Grounds: the plan, "`TopologyManifest` and the Structs inside it stay"; it is a field of every committed record.
- **In the example, the demo generator and the one-shot test the View moves to `on` and `fold`.** Ground: `DECK-callers.md`, in a file a card changes the View moves. The session's eight Views keep the old form: the plan's pass 5 moves the session, and five test files fold those classes directly.
- **The count in place has a card of its own.** Ground: checklist C3, one concept; card 332 changes what the projections listen to. The name in `trigger/context.py` goes into card 334, the one card of that file (B2).
- **The value of `started_completed_counts` is a copy.** Ground: a fold that changes its state would otherwise change a value already read; `StartedCompletedCounts` copied too. A read costs 679 ns against 108 ns for pass 2's form with 20 kinds counted, because the value is two `Counter`s, which `docs/api.md` states. No Topology of either repository uses the View. An event costs 86 ns, against 73 ns for pass 2's form and 1,006 ns today; the 13 ns are the `Counter`.
- **Tests.** Two tests are removed, both of the class that goes: `test_one_subscription_rule` (card 333) and `test_subscription_defaults_empty_and_is_empty` (card 344). Ground: the plan's row, "`Subscription` … Removed"; a test cannot outlive the class it tests. Each card says where its cases are still tested. One test is renamed in card 336. Three are added, in 331, 333 and 347.

## Checks made

- A script read the 17 cards and compared each of the 70 old blocks with the text of its file, held in memory, as the cards before it leave it. Each occurs once, at the lines the card gives. It wrote nothing into either tree and no card.
- After each card, every Python file it changes was given, from memory, to `ruff format` and `ruff check` with its repository's settings. Two blocks were mended in cards 332 and 340; no finding is left.
- After each card of substrate, `mypy` read the whole library with the changed files given by `--shadow-file` from a temporary folder: 188 files, no finding.
- Each of the library's 187 modules was imported first, in a fresh interpreter, with the changed text served from memory: before the deck, after card 332 and after card 345. None fails, so the new imports of `provenance.py` close no cycle.
- The names check of substrate-ui counts no more abbreviated names in any changed file. One count falls, `test_runtime_liveness.py` from 1 to 0, with the test card 333 removes.
- `vulture`, run on the files the dead-code check scans without the whitelist line, reports the uses of `subscription` that cards 338 and 339 remove, and nothing for a class that sets `kinds` and `producers`.
- Small files run for the purpose: the new fold of the pipeline counts a dict payload and a Struct payload; `view_at` written with `Dispatch` gives the three events of a `producer_buffer` and the count of a `kind_count` over a real run. The test card 333 adds passes on today's code too.
- The tests the cards run pass today. In substrate, `tests/` `view`, `event`, `record`, `topology`, `trigger`, `runtime`, `producer`, `conformance` and `examples/spec_references`, with `test_public_api.py`, `test_structure.py`, `test_guides_import.py` and the new test of card 333, gave 745 passed and 1 skipped; `tests/cli`, `tests/examples`, `tests/trigger` and `tests/bus` gave 226 passed. In substrate-ui, the files cards 338 to 340 name gave 90 passed, and `tests/orchestration/session` gave 189 passed.

No card was applied to any tree, and the new code has not been run by the tests. `lint-imports` has not read the two new imports of card 332; the commit hook runs it.

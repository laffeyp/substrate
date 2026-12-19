# Deck: closing, cards 261–267

The group is the rows the four earlier decks leave unwritten, in three files: `process/WORKING_AGREEMENT.md`, `src/substrate/event/event.py` and `src/substrate/topology/topology.py`. The cards are written against `09bec2f0`, with every file that cards 001–249 change quoted as those cards leave it. Card 267, on `producer/embedded.py`, was added after the review. Cards 268–300 are unused.

`topology/topology.py` exists only as the text of cards 010, 068, 131, 132, 138, 148, 153, 154 and 244 over `topology/definition.py`; that file and those nine cards were read in full. Every other existing file a card changes was read in full with the Read tool. `tests/topology/test_validate.py` exists only as the text of card 132.

## Concerns

- A Trigger or a Route on a lifecycle event has no new form (`DECK-callers.md`, gap 1). The plan replaces `external` by an input Producer and removes it in pass 6.
- `Subscription` is comment 7 (`DECK-record.md`, "Cross-package"). The plan's table: "Removed; what a View, Trigger or Route listens to is its own `on`".
- The gate: "every old form is marked deprecated".
- The registry of homes names what the pass moves, renames and removes (kit, hard rule 7; the lists "for the cards that close the pass" in the four decks).

## Searches

Run from the root of the substrate worktree at `09bec2f0`. `UI` is `../substrate-ui` at `34f3a730`, outside `process/` and `_deprecated/`.

### S1. Lifecycle events named in `external`

`git grep -nE 'external=|\.external\b' -- src tests research scripts`, read for those that name a lifecycle event:

```
src/substrate/conformance/run_checks.py:82          external=(ProducerFailed,)
src/substrate/examples/spec_references/pipeline.py:230   external=(ProducerEmittedInvalidEvent, OperatorOverride)
tests/runtime/test_cancel_producer.py:78            external=(ProducerCancelled,)
```

In UI, `git grep -nE 'external=|\.external\b' -- '*.py'`: `topologies/session/topology_definition.py:123`, whose `SESSION_EXTERNAL` (`events.py:314`) names four, and `tests/test_server_session_interrupt.py:96`.

The check itself: `topology/definition.py:83–103`, which is `_refuse_unconnected` after card 153.

`git grep -nE "no producer emits|arrives from outside|[Nn]o Producer emits" -- src tests docs README.md`, outside `docs/specs/` and `docs/review/`: the check, `tests/cli/test_command_line.py:368`, `docs/api.md:29`, `docs/tutorial.md:60`, `docs/adding-a-topology.md:20`.

### S2. `Subscription`

`git grep -nP '\bSubscription\b' -- src tests docs/api.md`, read against the cards. After card 246 the library names it in `event/event.py`, `event/__init__.py`, `view/view.py`, `view/standard.py`, `src/substrate/__init__.py` and `examples/spec_references/pipeline.py`. In UI: `substrate_boundary.py:16,211`, `gen_demo_records.py:36,101`, `topologies/session/views/projections.py` (six lines) and `tests/orchestration/applications/test_one_shot_runs_report.py:16,352`.

### S3. Comments left over an old form

`git grep -nE '^# NOTE:' -- src`, and `grep -nE '# NOTE'` over the cards. In the group's files two remain after card 246: `event/event.py:32`, comment 7, and the one over `Fragment` in `topology/topology.py`, comment 4. Outside them, `producer/embedded.py:5`, comment 13, stands over an old form whose module does not say it is deprecated.

### S4. The registry

`grep -nP` over `process/WORKING_AGREEMENT.md` for the nine old error names, `definition\.py`, `runtime/`, `[Rr]egistration`, `Subscription`, `[Ff]ragment`, `Shape`, `Embedded`, `_wire_kind`, the names of the modules removed from `runtime/`, `Runtime`, `RunPhase`, `RunStatus`, `api\.md` and `__all__`. Lines that name what changed: 59, 61–70, 75, 78, 83, 85, 115–117, 125–132, 140, 153, 156, 162, 201, 206, 241, 244, 261.

### Found by reading

- The check compares class names, so it cannot tell an application's own `ProducerFailed` from the lifecycle event. Card 261.
- The check for Triggers and that for Routes are written twice (`DECK-run.md` lists it). Card 261 rewrites the function and mends it.
- The refusal tells the author to use `external`, which is deprecated. Card 261.
- `WORKING_AGREEMENT.md:111` lists the test folders and lacks the five this pass makes; line 119 does not say that the writer offloads; line 78 counts 84 public names where there are 117 today. Card 265.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 261 | a-part-may-listen-to-what-the-run-emits | finish | `topology/topology.py`, `tests/topology/test_validate.py` | 009, 080, 132, 149, 153, 213, 244 |
| 262 | lifecycle-triggers-drop-external | retarget | `conformance/run_checks.py`, `tests/runtime/test_cancel_producer.py` | 212, 217, 261 |
| 263 | the-guides-say-what-the-run-emits | finish | `docs/api.md`, `docs/tutorial.md` | 158, 233, 245, 261 |
| 264 | the-subscription-is-deprecated | docstring | `event/event.py`, `event/__init__.py` | 011, 081, 121, 122, 137, 144, 158, 244 |
| 265 | the-working-agreement-names-the-new-homes | finish | `process/WORKING_AGREEMENT.md`, and the archived copy of it | 002–264, as the card lists them |
| 266 | the-fragment-is-deprecated | docstring | `topology/topology.py` | 153, 154, 158, 244 |
| 267 | the-embedding-is-deprecated | docstring | `producer/embedded.py` | 010, 063, 135, 150, 158 |

**Build order: the order of the numbers, after card 246.** Only `topology/topology.py` is changed by two cards, 261 and 266, which change different lines. No card changes a committed run record.

## Every instance and its card

| Instance | Card |
| --- | --- |
| S1 the check | 261 |
| S1 `run_checks.py`, `test_cancel_producer.py` | 262 |
| S1 `docs/api.md`, `docs/tutorial.md` | 263 |
| S1 `docs/adding-a-topology.md` | none: card 233 leaves "a kind nothing emits", which stays true |
| S1 `pipeline.py` | pass 4, with the examples |
| S1 in UI | pass 5, with the session |
| S2 the class and its module | 264 |
| S2 `docs/api.md` | done by 158 |
| S2 the other files | none: the old form of a View, which stays until pass 6 |
| S3 comment 7 | 264 |
| S3 comment 4 | 266 |
| S3 comment 13 | 267 |
| S4 every line | 265 |

## Every file of the group

| File | Cards |
| --- | --- |
| `process/WORKING_AGREEMENT.md` | 265 |
| `src/substrate/event/event.py` | 264 |
| `src/substrate/topology/topology.py` | 261, 266 |

## Cross-package

Files outside the group that a card changes: `tests/topology/test_validate.py` (261), `conformance/run_checks.py` and `tests/runtime/test_cancel_producer.py` (262), `docs/api.md` and `docs/tutorial.md` (263), `event/__init__.py` (264), `producer/embedded.py` (267). Each is quoted as its last earlier card leaves it: 132, 212, 217, 245, 233, 081, 135.

## For the supervisor

- **`Subscription` and `ViewShape` are missing from the plan's list of what pass 6 removes.** Both serve only the old form of a View, which is not in the list either: it names no `View(name, make, decode)`, no `BufferView`, `KindBuffer`, `KindCount`, `PerKindLatest` or `StartedCompletedCounts`. The plan's table of public forms says that everything in its second column is "removed in pass 6".
- **Comment 14 stays in `producer/failure.py:10`**, as `DECK-parts.md` reports.
- **A tool's progress** still enters through `Runtime.inject_event` (`DECK-callers.md`, gap 2). It is not a row of this group.

## Settlements

- **The run's own events count as emitted in every Topology.** Nothing is declared for them. Grounds: `event/kinds.py`, which names the twelve kinds the prefix `substrate.` reserves; `docs/api.md`, "Kinds that start with `substrate.` are the runtime's own lifecycle events"; rule 16, the fact is in `LIFECYCLE_KINDS`.
- **The check compares recorded kinds, not class names.** Ground: the Bus sends an event to a part by `recorded_kind` (cards 066, 122), so the check now asks the question the Bus will ask.
- **The refusal names `input_producer`.** Ground: the plan's row on outside events. Its beginning, which `tests/cli/test_command_line.py` reads, does not change.
- **`Subscription` is marked and not removed.** Grounds: the plan keeps the old View until pass 6 and every path substrate-ui imports until pass 5; `DECK-record.md` says the same.
- **One card for the registry**, with a copy of the file in `process/archive/` first. Grounds: checklist B2, one card for one file; the file's own rule on large changes; card 465 of pass 1 did both.
- **Tests.** Two tests are added in `test_validate.py`. None is removed. One argument goes from `test_cancel_producer.py`.

## Checks made

- After the review the cards of `parts`, `run` and `callers` were corrected, and 080, 081 and 247–249 written. Every quote of these seven cards still holds. Card 261 now calls `recorded_kinds` of card 080, card 265 names it and `sources_in`, and card 264 follows card 081. The checks on the text of the cards were run again on the result.
- A script read cards 001–249 of substrate and these seven in build order and compared each old block with the text of its file, held in memory, as the cards before it leave it. It did so for the ten files these cards change. Each old block occurs once. The script wrote nothing into the tree and no card.
- The final text of each of the seven Python files was given, from memory, to `ruff format` and `ruff check` with the repository's settings. No finding is left.
- The `grep` assertions on `WORKING_AGREEMENT.md` and on `topology/topology.py` were tried on those texts and hold.
- A small file typed for the purpose, with the shape of `_emitted_kinds`, passes `mypy --strict`; run, it counts `ProducerFailed` as emitted and an application Struct of the same name as not.
- The tests the cards run pass today: `tests/topology`, `tests/runtime`, `tests/cli`, `tests/conformance`, `tests/event`, `test_public_api.py`, `test_guides_import.py` and `test_structure.py` gave 424 passed and 1 skipped; `tests/producer` gave 24 passed.

No card was applied to any tree. The new code has not been run inside the library, and `mypy` has not read it there.

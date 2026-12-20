# Deck: session-forms, cards 441–470

The group is the 38 files `CHUNKS.md` lists under "session-forms", all in substrate-ui. The cards are written against substrate-ui `c8944615` and quote each file as cards 381 to 440 leave it. They use `append_input` and the instance `start_producer` returns, as cards 003 to 007 leave them.

All cards are committed in substrate-ui. They run after 440, in the order of their numbers, and the app works after each.

**What is done.** Cards 441 to 459 bring in every form the plan and `FORM-substrate-ui.md` name for the group: Predicates, the input Producer, the composed Topology, `SessionTopology`, the baseline, the faces. Cards 460 to 470 apply rules 11 to 21 to the bodies of the eleven modules left, and give the eight Views the form substrate ships. Every file of the group has its card or its reason; no row is left.

## Concerns

1. Every `when` of the session takes a Predicate, and `predicates.py` holds Predicates (comment 30).
2. One input Producer, `SESSION_INPUT`, emits the five events from outside. `SESSION_EXTERNAL` and `external` go (comment 11).
3. The four Triggers that answer any Producer's end ask whose end it is, before the first event comes from `SESSION_INPUT`.
4. `append.py` says `live` only when the event is on the record, and writes it once or not at all.
5. Each case of an interrupt, the quit and the time limit stop what they stop today, also while a later turn loads.
6. `ReportTopology` is included by the session; nothing names `Fragment` (comment 4).
7. `configuration.py`, `topology.py` and `class SessionTopology(Topology)` (comment 31).
8. The session passes no `baseline`; `session_records/views.py` reads it from `SessionStarted`.
9. Faces, docstrings without history, and the line of the working agreement that asks for empty files (comments 28 and 29).
10. The eight Views name their events with `on` and their next state with `fold`.
11. Rules 11 to 21.

## Searches

Run from the root of substrate-ui at `c8944615`, each without `_deprecated/`, `runs/`, `process/`, `harness/fixtures/`, `BLACKBOARD.md` and `KIT_DIARY.md`.

**S1. Events from outside.** `git grep -nE 'inject_event|append_at_rest|SESSION_EXTERNAL|\.external|resume_event='`. In the app:

```
topologies/session/session_inputs/append.py:17,35,60          450
topologies/session/session_inputs/interrupt.py:98             448
topologies/session/turn_execution/dispatcher.py:186           447
topologies/session/build_and_review_runs/run_table.py:118,176 449
topologies/session/events.py:314                              444
topologies/session/topology_definition.py:17,123              444
scripts/gen_parked_session_record.py:117                      446
topologies/session/prompt_assembly/interrupt_fragment.py:6    in words; session-prompts-and-drivers
scripts/assay_length_drift.py                                 Runtime.resume(resume_event=); app-scripts
```

In the tests: `test_append_event.py:203` (450), `test_interrupt_end_to_end.py:86` (448), `session_ci_topology.py:149` (446), the three tests of `external` (444), `test_prompt_fragment_interrupt.py:79` and 33 files that call `Runtime.resume(resume_event=)` (cross-package). Five more give `resume_event=` to the app's own `turn_sync`, which keeps it.

**S2. The topology and its configuration.** `git grep -lE 'topology_definition|topology_configuration'`: 84 files in `tests/`, `harness/` and `scripts/`, ten in `topologies/`, `.importlinter`, `WORKING_AGREEMENT.md` and `substrate_boundary.py`, which card 419 removes. Cards 452 and 453, by command.

**S3. `Fragment`.** `git grep -nP '\bFragment\b|as_fragment|compose_run'`: `topology_fragment.py:8,15,34` and `topology_definition.py:22,111`. Card 451.

**S4. The Predicates.** `git grep -nE 'when=' -- topologies/session/triggers topologies/session/termination.py`: 16 Triggers and one policy. Cards 441 and 442.

**S5. The baseline.** `git grep -nE baseline -- daemon topologies web/views tests`: `topology_definition.py:122` (446), `session_records/views.py:33,42,65` (445), `test_environment_baseline.py:109` (446), `session_ci_topology.py:148` and `gen_parked_session_record.py:116` (446).

**S6. Empty files.** Six `__init__.py` of the group hold no byte and two hold a comment alone. Cards 454 and 455.

**S7. The codes.** `ruff check --isolated` with the codes of the standard: 54 findings. Cards 429 and 441 to 459 mend 36. The other 18: `model_step.py` 6 and 2 of `inputs.py` (460), the other 7 of `inputs.py` (461), and one each in `turn_state.py` (464), `start.py` (467) and `threads.py` (468).

**S8. The old form of a View.** `git grep -nE 'View\('` and `git grep -nE 'KindBuffer|KindCount|BufferView|PerKindLatest|StartedCompletedCounts'`, over the whole app. In the app's code: `projections.py:269–302`, the eight (463). Outside the group, two Views are declared, `gen_demo_records.py:108` and `test_one_shot_runs_report.py:354`, both with `on` and `fold`. `demo_topologies.py`, `scripts/` and `harness/` declare none. One test gives a class of the old form to `view_at`: `test_parked_session_record_sources_agree.py:11,43,47`, `KindCount` (cross-package).

**S9. Readers of the classes of `projections.py`.** `git grep -nP '\b(TurnHistory|LiveUserTurns|FragmentCohort|SessionSettings|TurnStateView)\b'`: no module of the app; five tests build one (463); two docstrings of tests name one.

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `daemon/runs/routes_records.py:106` | the Structure page reads raw events, and a `SessionStarted` past 64 KiB is a blob. Its baseline may hold 32 KiB of git diff, and its seed has no limit there | 445 |
| `threads.py`, `interrupt.py` | a stop that comes while a later turn loads runs after the first step of the run. `Runtime.resume` had processed the message by then; `resume_with` has not | 447 |
| `session_ci_topology.py`, `gen_parked_session_record.py` | a Trigger on `Park`, which no Producer writes | 446 |
| `support/slow_predicate.py` | a bare function in the place of a Predicate | 442 |
| `dispatcher.py` | layer below `session_inputs/`, so `input_producer.py` must stand lower still | 443 |
| `SessionProducerKind.REPORT`, `SessionTriggerId.REPORT_ON_RETURNED` | declared and used by nothing | 451 |
| `test_append_event.py` | two tests replace the `Runtime` by a recorder of calls | 450 |
| `run_table.py`, `listing` | a row asks twice whether its run has ended; a run that ends between the two is listed as ended with no outcome | 465 |
| `run_table.py`, `HeldRun.factory` | kept and read by nobody | 465 |
| `build.py`, `review.py` | both build the `RunSession`, name the record and hold the run | 469, 470 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 441 | the-sessions-predicates-are-predicates | finish | `predicates.py`, `termination.py` | 382, 430 |
| 442 | a-trigger-asks-whose-end-it-answers | finish | `factories.py`, `ending_message.py`; one argument, one stand-in | 382, 441 |
| 443 | the-session-has-an-input-producer | add | `input_producer.py`, `registrations.py`; `kinds.py`, `gen_kinds.py`, the lists; seven fixtures | 388, 393, 414, 425, 429, 442 |
| 444 | the-session-names-no-outside-event | remove | `events.py`, `topology_definition.py`; three tests | 393, 412, 419, 443 |
| 445 | the-baseline-is-read-from-the-sessions-start | finish | `session_records/views.py`, `routes_records.py`; a test | 419, 444 |
| 446 | the-session-passes-no-baseline | retarget | `topology_definition.py`, the two scripted sessions; three fixtures | 407, 409, 444, 445 |
| 447 | a-later-turn-begins-with-the-sessions-input | finish | `dispatcher.py`, `threads.py`, one call in `interrupt.py`; a test | 409, 429, 442, 443 |
| 448 | an-interrupt-comes-from-the-sessions-input | finish | `interrupt.py`, its tests; one fixture | 443, 447 |
| 449 | a-held-run-is-told-through-its-input | retarget | `run_table.py`, its test | 386, 408, 443 |
| 450 | an-event-is-live-once-it-is-on-the-record | finish | `append.py`, its test | 429, 443, 447 |
| 451 | a-run-sessions-report-is-a-topology | fold | `report_topology.py`, `topology_definition.py`; `topology_fragment.py` goes | 429, 443, 446 |
| 452 | the-sessions-configuration-is-in-configuration | move | `configuration.py`; its importers by command | 419, 451 |
| 453 | the-session-topology-is-a-class | move | `topology.py`; its callers by command | 413, 414, 418, 419, 451, 452 |
| 454 | four-folders-list-their-modules | finish | four `__init__.py` | 429, 443, 451 |
| 455 | the-session-states-its-public-names | finish | four `__init__.py` | 442, 444, 453, 454 |
| 456 | a-build-and-a-review-say-what-they-are | docstring | `build.py`, `review.py` | 453 |
| 457 | a-report-is-judged-apart-from-git | finish | `report.py`, `run_specification.py` | 451 |
| 458 | the-small-producers-say-what-they-are-given | finish | `lifecycle.py` | 388, 407, 452 |
| 459 | a-cancel-is-known-by-one-question | finish | `cancel_wait.py`, `runtime_setup.py` | 448 |
| 460 | the-model-step-is-given-a-request | finish | `inputs.py`, `model_step.py` | 387, 407, 408, 442, 452, 455 |
| 461 | the-turns-message-is-read-as-a-message | finish | `inputs.py`, `ending_message.py`, `factories.py` | 442, 460 |
| 462 | each-kind-of-attachment-has-its-reader | finish | `attachments.py` | 430, 448 |
| 463 | the-sessions-views-are-folds | finish | `projections.py`, a new test; the five tests that built its classes | 381, 383, 407, 453, 455, 460, 462 |
| 464 | each-event-that-moves-a-turn-has-its-step | finish | `turn_state.py` | 383, 463 |
| 465 | a-held-run-is-started-in-named-steps | finish | `run_table.py` | 386, 408, 449, 453 |
| 466 | each-action-of-the-run-tool-is-a-function | finish | `run_tool.py` | 408, 465 |
| 467 | a-runs-driver-is-one-object | finish | `run_specification.py`, `start.py` | 407, 408, 451, 457 |
| 468 | a-turns-thread-gives-back-what-the-turn-gave | finish | `threads.py` | 447, 459 |
| 469 | a-build-is-started-among-its-callers-runs | finish | `run_table.py`, `build.py`; one call in `start.py`, one in a test | 407 to 409, 453, 456, 465, 467 |
| 470 | a-review-is-started-among-its-callers-runs | finish | `review.py`; one call in `start.py`, two in a test | 407 to 409, 453, 456, 469 |

Changed by more than one card, in the order of the numbers: `topology_definition.py`, later `topology.py` (442, 444, 446, 451, 453); `.importlinter` and `test_modules_import_alone.py` (443, 451, 452, 453); `test_session_topology_order.py` (443, 444, 446); `interrupt.py` (447, 448); `threads.py` (447, 468); `complexity_baseline.json` (447, 448, 462, 463); `factories.py` and `ending_message.py` (442, 461); `inputs.py` (460, 461); `run_table.py` (449, 465, 469); `run_specification.py` (457, 467); `build.py` (453, 456, 469); `review.py` (453, 456, 470); `start.py` (467, 469, 470); `WORKING_AGREEMENT.md` (443 to 445, 447, 448, 450 to 455, 460, 463, 467, 469).

## Coverage of the 38 files

| Files | Card |
| --- | --- |
| `topologies/__init__.py`, and the faces of `build_and_review_runs/`, `session_inputs/`, `turn_execution/` | 454 |
| `topologies/session/__init__.py`, and the faces of `producers/`, `triggers/`, `views/` | 455 |
| `events.py` | 444; its classes are frozen Structs and meet the rules |
| `predicates.py`, `termination.py` | 441 |
| `topology_configuration.py` | 452 |
| `topology_definition.py` | 442, 444, 446, 451, 453 |
| `triggers/ending_message.py`, `triggers/factories.py` | 442, 461 |
| `triggers/inputs.py` | 460, 461 |
| `producers/model_step.py` | 460 |
| `views/projections.py`, `views/turn_state.py` | 463, 464 |
| `producers/registrations.py` | 443; read against rules 11 to 21, no other change |
| `producers/lifecycle.py` | 458 |
| `session_inputs/append.py`, `interrupt.py`, `cancel_wait.py`, `attachments.py` | 450; 447 and 448; 459; 462 |
| `turn_execution/dispatcher.py`, `runtime_setup.py`, `threads.py` | 447; 459; 447 and 468 |
| `turn_execution/handles.py`, `queue.py` | no change: read against rules 8 and 11 to 21 |
| `build_and_review_runs/topology_fragment.py` | 451, which removes it |
| `build_and_review_runs/report.py`, `run_specification.py` | 457; 467 adds `RunDriver` to the second |
| `build_and_review_runs/run_table.py` | 449, 465, 469 |
| `build_and_review_runs/build.py`, `review.py`, `start.py` | 453, 456 and 469; 453, 456 and 470; 467, 469 and 470 |
| `build_and_review_runs/run_tool.py` | 466 |

## Committed records and fixtures that change by design (C9)

| Card | Fixtures | Why |
| --- | --- | --- |
| 443 | the two CI records and the five pinned frame streams | a `RunStarted` holds every Producer, and there is one more |
| 446 | the two CI records and `fragment_source_failure` | a `RunStarted` says what each Trigger listens to, and the scripted driver no longer listens to `Park` |
| 448 | `interrupt_e2e` | the request has a Producer, whose start and end stand beside it |

443 and 446 compare each with the committed one and fail for any other difference. `parked_session.record` and the records under `harness/fixtures/golden_master/` stand for earlier versions and are not written again; 463 pins the Views on two of them. Cards 460 to 470 change no fixture, and 460, 461 and 463 assert it. The generated files of `web/vocabulary/` do not change.

Five pinned streams are written by tests that begin a later turn with `Runtime.resume(resume_event=)`. When `app-tests-session` moves them to the input Producer, `language_producer` and `settings_change` change once more.

## What a person sees or a record holds that differs

- A later message, a request to end, a soft interrupt, a save and the start of a run name `session_input` as their Producer, where they named none. The Stream view shows it, the lane of small Producers holds a short mark for each, and the Structure page lists the Producer in place of events from outside. The form names this.
- Each such event brings `TriggerFired`, `ProducerStarted` and `ProducerCompleted`, and its content stands in the first as well.
- A Producer that such an event starts has the input's instance as its `parent`. The answer of an interrupt shows it in `interrupted_producer`.
- `RunStarted.baseline` is empty in a session's record. `SessionStarted` holds it, and the Structure page shows it.
- A save in a live turn is answered once the event is on the record, a few turns of the loop later than today.
- A save handed to a run whose loop is busy with the last events of a turn leaves a `TriggerFired` of `session_input` with the whole edit in it, and no Producer after it. The save is then written at rest, so `FileWritten` stands once (450).
- The text that refuses an `all_completed` policy begins with `SessionTopology`.
- A held run that ends while it is being listed is listed as still running, or with its outcome; never as ended without one (465).

## Cross-package

- **`app-tests-session`** has the 33 test files that call `Runtime.resume(resume_event=)`, deprecated since pass 3, and `test_prompt_fragment_interrupt.py`, which calls `inject_event` on a topology of its own. `SESSION_INPUT` with `resume_with` is the new form. The helper `session_turns.run_turn` serves many of them. Three of its files have `session_topology` in their names. The filters `ignore:SessionTopology\(record_root=None\)` match no warning the code gives. `test_parked_session_record_sources_agree.py` gives `KindCount`, the old form of a View, to `view_at`; `kind_count` takes a type, and that test counts kinds by their names, so it needs a View of its own. Its other View, in `test_one_shot_runs_report.py`, has the new form.
- **`app-scripts`** has `scripts/assay_length_drift.py`, which calls `resume_event=`. Its one View, in `gen_demo_records.py`, has the new form.
- **`session-prompts-and-drivers`** has two docstrings that describe the old way: `interrupt_fragment.py` names `Runtime.inject_event`, and `baseline.py` names `RunStarted.baseline`. 463 changes `test_context_window.py`, which its card 505 changes after it, in other lines. Its cards that change `complexity_baseline.json` come after 463. It was told of both, and of the names of its files that 460, 463 and 467 read.
- **`session-records-and-language`** finds `session_records/views.py` changed by 445. `SESSION_INPUT` in `kinds.py` and one import of the events in `views.py` are the changes to its files. 460 to 470 change none of them, and it was told which of its names they read. Its card 583 quotes `start.py` as 467 left it before 467 was cut in three. The line it quotes stands once in `start.py` after 470, so its prerequisite is 470.
- **`backend`** finds `TurnDispatcher.turn_sync` and `EventAppender.append_event` typed: an event is a `UserMessage` or a `SessionEndRequested`, and a `SessionInput`. `routes_records.py` takes `read_events_for`.
- **`closing`** and pass 6: after these cards no module of `topologies/`, `daemon/`, `launch/` or `command_line/` names `Fragment`, `external`, `baseline`, `inject_event`, `append_at_rest` or `Runtime.resume`.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| The layer of `input_producer.py` | beside `events`, whose names it imports | a code fact: the dispatcher imports it, and stands below the rest of `session_inputs/` |
| Where a Predicate stands that reads a message or the settings | beside the Triggers, in `factories.py` and `ending_message.py` | a code fact: in `predicates.py` it would import `triggers/`, whose face the form asks for, and the two would load each other |
| Which folders are collections | `build_and_review_runs/`, `session_inputs/`, `turn_execution/` | the form's rule, read against `session-layers` |
| The face of `topologies/session/`, whose modules stand in many layers | a full face | the form names it apart |
| How `append.py` knows the event is on the record | it reads the record from the tail it had before the start, for the instance `start_producer` gave | rule 12: `read_range` and `tail_seq` exist |
| When a stop acts on a later turn that loads | once `session_input` is no longer the one live Producer: `once_the_turn_has_begun` in `threads.py`, asked by the interrupt, the quit and the time limit | the form: each "stays"; and a code fact: the supervisor keeps the input live until its task has settled, after the run has processed its event |
| When the turn counts as over | when its handle leaves `RunningTurns` | the dispatcher takes it out once the run has stopped writing |
| How the baseline is found in a blob | `read_events_for` resolves the payload of `SessionStarted` alone | the form: "the Structure page keeps its rows" |
| Where the input of a model step stands | `StepRequest` and `HistoryTicket` in `triggers/inputs.py`, beside what builds them | a code fact: in `producers/` the faces of the two folders would load each other |
| Where a run's driver and its caller's runs stand | `RunDriver` in `run_specification.py`, `CallerRuns` in `run_table.py` | no new module; each joins the module that holds what it is about |
| Whether `TurnHistory` and `FragmentCohort` go | they stay, as the states two Views fold; `LiveUserTurns`, `SessionSettings` and `TurnStateView` go | rule 15: the two keep something true, and the three kept a value alone |
| Names of private steps, types and tests | chosen by the cards | a name inside a part is left to the writer |

## To report

1. **No form of substrate lets a thread hold a live first run but `Runtime.run`.** A turn, a held run and an application run each need the `Runtime` while the run goes on: to cancel a Producer, to start the input, to stop at the quit. `Topology.run` makes its own `Runtime` and gives it to nobody. A later turn has `Runtime.resume_with`, which the form names and pass 6 does not remove. The first turn has only `Runtime.run`, and the plan's pass 6 removes "`Runtime.run` as a public entry". `DECK-run.md` of pass 3 said so and asked for a form before pass 5 moved the session; neither the plan nor the form gives one. The cards stop there. They leave `Runtime.run` in `dispatcher.py` and `run_table.py`; `launch/one_shot_runs.py` has it too. `docs/api.md` allows it in one sentence, "Code makes one itself to reach a run while it goes on", and deprecates it in the next "as the way to run a topology". Pass 6 must either keep the method for a caller that holds the run, or give the new form first. Answered for pass 5: the cards keep `Runtime.run` where a thread holds the run.
2. **The eight Views were in the old form, and no document moved them.** Answered: they take the form substrate ships, each with its name, its flag, its events and its values. Card 463 does it and tests it.
3. **`docs/architecture/session-and-substrate.md:49`** describes a `bus.py` with `create_runtime`, gone before this pass. `closing` has the documents.

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist, both forms, the two checks `forms-pass-5b.md` and `forms-pass-5c.md`, `CHUNKS.md`, the four decks named in the brief; all of the kit's documents at its top, `foundations/`, `BOOTSTRAP.md`, `PRINCIPLES.md` and the card template; and the 32 files of the group that are not empty. Read whole with `cat`: the rest of the kit's text; cards 003 to 007, 381 to 383, 386 to 389, 391 to 394, 405, 407 to 410, 414, 418 to 420, 425 and 429; in substrate the runtime, the input Producer, the terminator, the policy, the recipes, the Predicate, the Topology, the Trigger, its firing and context, the View, the Producer and its supervisor and start, the Bus, its resolution and dispatch, `run_start.py`, `run_result.py`, `inputs.py` and `live.py`; every other module and test a card changes by hand, but for these, read at the lines a card quotes: `test_environment_baseline.py`, `test_run_table_ownership.py`, `test_api_record_projection.py`, `routes_records.py` and `scripts/gen_kinds.py`. `WORKING_AGREEMENT.md` was read in "Comments", in its identity and scope, and in every row that names a file of the group; its "Tone canon", "Build and verification commands" and "Observation contract environment" were read after the cards were written, and then against them. Its trace rule asks for the packaged app: no card changes a tag of the trace, and the gates of the app run at G1.

For cards 460 to 468 the standard and the eleven modules were read whole again with Read. Read whole with `cat`: `factories.py`, `ending_message.py`, `history_window.py`, `handles.py`, `workspace_access/folder.py`, `view.py` and `standard.py` of substrate, and the cards 442, 449, 456 and 459. Read at the lines a card quotes or needs: `model_prompt.py`, `response_execution.py`, `responders.py`, `from_manifest.py`, `dispatcher.py` as 447 leaves it, the other earlier cards that change the eleven modules, and the tests.

Probes, in the scratch folder `session-forms/`, each on a few lines typed for it:

- mypy takes Predicates joined by `&` and `~`, a class that subclasses `Topology` and includes another, and `input_producer` over several event types. It does not find the type of a Predicate written inside `pause_await_input(when=…)`, and `TermContext` is no public name; card 441 types it `Predicate[Any]`.
- A Producer started in a live run leaves its start, its event and its end on the record. Started just before the event that pauses the run, it leaves nothing. Started while the loop is busy with the last events of the turn, it leaves its `TriggerFired` alone (the reviewer's probe, `r06/orphan.py`).
- A later turn begun by `Runtime.resume` and by `resume_with`, and stopped by an interrupt, the quit and the time limit: while the record is read, and after each of the first seven turns of the loop. With the wait of card 447 both ways record the message, cancel the model before its prompt and return the turn as `interrupted`, for each stop that comes while the turn loads (`stop_probe.py`).
- The same through the dispatcher and its thread, with `resume_with` and the wait put in place in memory: the two tests of `test_interrupt_pending.py` and the two new ones of 447 fail without the wait and pass with it (`test_stop_through_the_dispatcher_probe.py`).
- A `SessionStarted` whose baseline holds `BLOB_THRESHOLD_BYTES + 1` characters is kept in the blob store (445).
- `read_range` refuses a range that goes past the tail.
- The import of the language child loads 410 modules, and the session's topology 55 more, `child_process` not among them.
- A Producer's input given as a dict and as a Struct of the same fields, a default left out, is recorded with the same `resolved_input` and the same `input_sha256` (460).
- Today's eight Views, folded over the scripted session (164 events) and the parked one (22), with the hash of every value after each event. Card 463 pins the sixteen hashes.
- mypy takes a View made with a class, a list or `kind_count`, and `substrate.event.ProducerStarted` in `on`; the state of one run does not reach the next (463).
- vulture calls a member of an `Enum` unused when only the whole `Enum` is read, so card 462 names every kind in its table.
- A `concurrent.futures.Future` carries a result, an error, a coroutine's own `TimeoutError` and a cancellation from a thread, and mypy finds the type of the result (468).

Two scripts read the cards and changed none. One looked up each quoted old block in the tree or in the text of an earlier card, and sent each new block through ruff on standard input. The other counted the abbreviated names the blocks of 460 to 468 declare, as `check_names.py` does. They found four blocks ruff lays out otherwise, four docstrings too long and four abbreviated parameters too many, mended by hand; the blocks it still does not find are those an earlier card or a command of the same card writes, each checked by eye.

The review (`reviewer-06.md`) found five faults in cards 445 to 447, 450, 451 and 467, and in 448 through 447. All are corrected in the cards. `git grep -E` does not know `\b` here, so each assertion that needs a word's edge uses `-P`. Before the corrections the directions, the plan, the checklist and the form were read again whole, and the two runtime modules the stops rest on, `runtime.py` and `supervisor.py`.

Cards 460 to 468 were written from a summary of those four documents. After the reading they were read whole again, beside rules 11 to 21 and C1 to C13. 467 changed five modules by hand where C3 allows two, for a reason that was not true; it is now 467, 469 and 470. Facts were mended in 460, 461, 463, 465 and 468. 462, 464 and 466 needed nothing. Each word that an assertion of these cards looks for was searched in today's code and stands there (C11a).

No card was applied to any copy of the tree. mypy, `lint-imports` and the tests have not seen the new code, and no fixture was written: the build is their first run.

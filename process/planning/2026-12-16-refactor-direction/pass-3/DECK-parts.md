# Deck: parts, cards 061–081

The group is `producer/`, `view/`, `predicate/`, `trigger/`, `route/` and `termination/`: 18 files. The cards are written against `8a53e53c`, with the files of cards 001–016 quoted as those cards leave them. All 18 files were read in full, and so was every file outside the group that a card changes, except `docs/specs/` and `process/` files, which no card changes but `FORM-substrate.md`, read in full. Cards 082–120 are unused.

## Concerns

From pass 3 of the plan, the parts that fall in these files:

- The View is one class, beside its old form.
- The Predicate is a rule object with and, or and not; `completed` is one.
- `Budget` and `Cap` move to the Producer.
- `ProducerShape`, `ViewShape` and `EmbeddedShape` go.
- The two error names of `producer/` gain `Error`.
- A part's central module takes the name of what it holds.
- What a View, a Trigger or a Route listens to is its own `on`, not a `Subscription`.
- No private member of a part is read from outside (`SLF001`).
- A contract keeps file, network and clock modules out of the parts that only declare.
- `TermContext` goes into TerminationPolicy; `Firing` into the Trigger; a Topology run inside a Producer replaces `producer/embedded.py`. See "Not carded here".
- Every old public form is marked deprecated.

## Searches

Run from the root of the worktree at `8a53e53c`. `rf` stands for `uv run --locked --extra dev --python 3.12 ruff check`.

### S1. Error names, flags and private members

`rf --isolated --target-version py312 --select N818,SLF001,FBT001,ANN401 --output-format concise src/substrate/{producer,view,predicate,trigger,route,termination,topology,bus,runtime}`: 32 findings. In the group's files, or on a member of its parts:

```
src/substrate/producer/exceptions.py:10:7: N818 Exception name `EmbeddedRunFailed` should be named with an Error suffix
src/substrate/producer/exceptions.py:17:7: N818 Exception name `InnerRootRequired` should be named with an Error suffix
src/substrate/topology/definition.py:94:22: SLF001 Private member accessed: `_on_kinds`
src/substrate/topology/definition.py:101:22: SLF001 Private member accessed: `_on_kinds`
src/substrate/topology/definition.py:156:51: SLF001 Private member accessed: `_on_kinds`
src/substrate/topology/definition.py:179:63: SLF001 Private member accessed: `_on_kinds`
src/substrate/topology/definition.py:239:12: SLF001 Private member accessed: `_on_kinds`
```

The other 25 are in `bus/` and `runtime/`, on the Runtime's private fields. No `FBT001` or `ANN401` is found in the group.

### S2. The shapes

`git grep -nP 'ProducerShape|EmbeddedShape|ProducerFactory|ViewShape' -- src tests research scripts`

```
src/substrate/conformance/performance.py:23,36                    ViewShape
src/substrate/producer/__init__.py:7,10,17,19                     ProducerShape, EmbeddedShape
src/substrate/producer/definition.py:26,30,34,38                  the three Producer types
src/substrate/record/projections/provenance.py:16,44              ViewShape
src/substrate/runtime/run_start.py:31,110                         ViewShape
src/substrate/runtime/trigger_firing.py:30,77                     ViewShape
src/substrate/topology/definition.py:24,266,272                   EmbeddedShape
src/substrate/topology/registration.py:16,19,36,78                ProducerShape, ViewShape
src/substrate/trigger/context.py:16,24                            ViewShape
src/substrate/view/__init__.py:5,18; view/definition.py:17        ViewShape
tests/producer/test_producer_runs_from_declaration.py:13,34       ProducerFactory
```

### S3. The View's old form

`git grep -nP '\bView\(' -- src tests research`: 26 declarations, beside `view/standard.py:112`. 15 are in 11 files under `src` and `research`: `performance.py`, `engine.py`, `game_of_life.py` (two), `pair_coding.py`, `research_sweep.py`, `codesynth.py`, `pipeline.py`, the topologies `best_of_n`, `code_review` and `tool_loop`, and `assemble.py` (four). 11 are in 9 files under `tests`. In substrate-ui: `topologies/session/views/projections.py` (eight), `gen_demo_records.py:116` and `tests/orchestration/applications/test_one_shot_runs_report.py:367`.

`git grep -nP '\.make\b|view_at\('`: `make` is called at `topology/definition.py:138` and `tests/topology/test_joins.py:45`; `view_at` is given only `KindCount` and `PerKindLatest`.

### S4. The Predicate

`git grep -nw Predicate -- src tests`: the alias is read at `trigger/definition.py:17,112`, `trigger/__init__.py`, `src/substrate/__init__.py` and `tests/topology/test_typed_topology.py:69–87`. `completed` is called in `spec_references/ensemble.py`, `code_review/topology.py`, `tests/record/record_topologies.py` and `tests/support/typed_ensemble.py`, always inside `cancel_all_others`.

### S5. `Budget` and `Cap`

`git grep -nP '\bBudget\b|\bCap\b' -- src tests`: defined at `topology/registration.py:22,27`; imported by `src/substrate/__init__.py`, `topology/__init__.py`, `producer/definition.py`, `producer/embedded.py`, `runtime/producer_supervisor.py` and five files of `tests/runtime/`.

### S6. Input and output in the declaring modules

`lint-imports` with a small configuration typed for the purpose: a `forbidden` contract over `event`, `view`, `predicate`, `route`, `termination`, `producer.definition`, `trigger.definition` and `trigger.context` holds today, and a control over `record` fails.

### Found by reading

- `Ctx` decodes a View's value (`trigger/context.py:54`), so it changes with the View. Card 068.
- `view_at` folds into the View it is given, so a declared View would give a larger answer the second time. Card 072.
- `Record.events()` gives a lifecycle payload as a Struct, where the Bus gives a View a dict. `StartedCompletedCounts` reads only the dict and counts nothing under `view_at`. The new `started_completed_counts` reads both. Card 071.
- `topology/definition.py:173–187` and the two `_on_kinds` hold one rule in two parts, and the View's `on` needs it too. The rule is written once, in `event/kinds.py`, and called by all three. Cards 080, 064, 066, 073.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 061 | the-producer-has-its-module | move | `producer/producer.py` (new), `producer/definition.py`, the form's tree | none |
| 062 | embedded-errors-end-in-error | add | `producer/exceptions.py`, `tests/producer/test_exceptions.py` (new) | none |
| 063 | a-producer-gives-its-body-and-exports | add | `producer/producer.py`, `producer/embedded.py` | 010, 061, 062 |
| 064 | the-view-is-one-class | add | `view/view.py` (new), `tests/view/test_view.py` (new), the form's tree | 061, 080 |
| 065 | the-old-path-gives-the-one-view | move | `view/definition.py`, `tests/topology/test_joins.py` | 064 |
| 066 | triggers-and-routes-give-their-kinds | add | `trigger/definition.py`, `route/route.py` | 080 |
| 067 | the-predicate-is-a-rule-object | add | `predicate/predicate.py` (new), `tests/predicate/test_predicate.py` (new), the form's tree | 061 |
| 068 | the-topology-asks-its-parts | retarget | `topology/definition.py`, `trigger/context.py` | 010, 063, 065, 066 |
| 069 | budget-and-cap-are-the-producers | fold | `producer/producer.py`, `topology/registration.py` | 061, 063, 068 |
| 070 | the-producer-shapes-go | finish | `producer/definition.py`, `producer/__init__.py` | 061, 062, 068, 069 |
| 071 | the-standard-views-are-views | add | `view/standard.py`, `tests/view/test_standard.py` (new) | 064, 065, 068 |
| 072 | view-at-leaves-its-view-empty | finish | `record/projections/provenance.py`, `tests/record/test_inspect.py` | 003, 012, 061, 064, 071 |
| 073 | the-trigger-has-its-module | move | `trigger/trigger.py` (new), `trigger/definition.py`, the form's tree | 061, 066, 067, 068, 080 |
| 074 | the-predicate-alias-goes | move | `predicate/definition.py`, `tests/topology/test_typed_topology.py` | 061, 067, 073 |
| 075 | the-trigger-face-and-its-tests | finish | `trigger/__init__.py`, `tests/trigger/test_trigger.py` (new) | 067, 073, 074 |
| 076 | predicate-and-view-faces | finish | `predicate/__init__.py`, `view/__init__.py` | 065, 071, 074 |
| 077 | the-route-drops-its-private-kinds | finish | `route/route.py`, `tests/route/test_routes.py` | 061, 066, 068, 073 |
| 078 | the-public-api-names-the-new-forms | finish | `src/substrate/__init__.py`, `docs/api.md` | 015, 062, 067, 069–074 |
| 079 | the-tool-checks-know-the-parts | finish | `pyproject.toml` | 016, 061, 062, 064, 067, 073 |
| 080 | one-rule-for-what-a-part-listens-to | add | `event/kinds.py`, `tests/event/test_kinds.py` | 009 |
| 081 | the-event-face-states-the-rule | finish | `event/__init__.py` | 011, 080 |

Build order: 061–063, 080, 081, 064–079. Cards 080 and 081 were cut from card 066 after the review, and cards 064 and 066 call what they add. Four files are changed by more than one card, each in a chain that keeps the code working: `producer/producer.py` (061, 063, 069), `producer/definition.py` (061, 070), `trigger/definition.py` (066, 073) and `route/route.py` (066, 077). `FORM-substrate.md` gains one line of the tree in 061, 064, 067 and 073, in the same commit as the module, because the commit hook's structure test compares the two; card 002 of pass 2 did the same.

No card changes a run record that is committed. Card 062 changes the text of `ProducerFailed.error` for two errors by design, and no committed record holds either.

## Every instance and its card

| Instance | Card |
| --- | --- |
| S1 the two error names | 062; raised in 063; public in 070, 078; the ignore in 079 |
| S1 the five reads of `_on_kinds` | 066, 068; the member goes in 073 and 077; the rule it held is in 080 and 081 |
| S2 `ViewShape` as an old form | marked deprecated in `docs/api.md`, 078 |
| S2 `EmbeddedShape` | 063, 068; removed in 070 |
| S2 `ProducerShape` | 069; removed in 070 |
| S2 `ProducerFactory` | 070 |
| S2 `ViewShape` in `context.py`, `provenance.py` | 068, 072 |
| S2 `ViewShape` in `run_start.py`, `trigger_firing.py`, `registration.py` | group `run` |
| S2 `ViewShape` in `performance.py` | group `callers` |
| S3 the View | 064, 065; the standard ones 071; `view_at` 072 |
| S3 the two calls of `make` | 065, 068 |
| S3 the declarations in the old form | group `callers`, and pass 5 for substrate-ui |
| S4 the Predicate and `completed` | 067, 073, 074 |
| S5 the two classes | 069; public in 070, 078 |
| S5 the imports from `topology.registration` | group `run`, when it removes the module |
| S6 the contract | 079 |

## Every file of the group

| File | Cards |
| --- | --- |
| `predicate/__init__.py` | 076 |
| `predicate/definition.py` | 074 |
| `producer/__init__.py` | 070 |
| `producer/definition.py` | 061, 070 |
| `producer/embedded.py` | 063; then the group `run` replaces it |
| `producer/exceptions.py` | 062 |
| `producer/failure.py` | none; see "Not carded here" |
| `route/__init__.py` | needs none; it already imports from `route/route.py` |
| `route/route.py` | 066, 077 |
| `termination/__init__.py` | needs none |
| `termination/policy.py` | needs none here; see `TermContext` below |
| `termination/recipes.py` | needs none; a Predicate fits both `when` parameters |
| `trigger/__init__.py` | 075 |
| `trigger/context.py` | 068 |
| `trigger/definition.py` | 066, 073 |
| `view/__init__.py` | 076 |
| `view/definition.py` | 065 |
| `view/standard.py` | 071 |

## Not carded here

- **A Topology run inside a Producer, as a Producer.** The plan replaces `producer/embedded.py` with it. It runs a Topology, so it needs `Topology.run()`, which the group `run` writes. What this group leaves ready: a Producer answers `body_for_run()` and `export_map`, so the new form is a plain Producer that gives both, and the Topology tests no type.
- **`Firing` into the Trigger.** `runtime/trigger_firing.py` is on the list of `run`. It reads `TriggerReg`, the subscription index and the Bus's queues, all of which `run` replaces; folding it first would write it twice. Its place is `trigger/`. The policies' `admit`, with its five parameters over the state of every Trigger at once, changes with it.
- **`Subscription` in the View.** `View.subscription` is worked out from `on` and stays while the Bus, `run_start.py` and `view_at` read it. `Trigger.kinds` and `Route.kinds` are ready for the index that replaces them.
- **Comment 14**, in `producer/failure.py`. The plan gives it to pass 1 as "Named for what it does, beside Producer"; `FORM-substrate.md` kept the file's name, and the comment still stands there. Pass 3 does not name it, no later pass does, and a writer does not choose a module's place or name, so no card touches it.

## Breaks of rules 11 to 20 that no card mends

| Place | What is there | Rule |
| --- | --- | --- |
| `Producer.kind`, `View.wire_name`, `Slot.wire_name`, `Route.id`, `Trigger.id` | each writes out how a namespace is put before a name | 12 |
| `producer/embedded.py`, `embedded_substrate` | one function of 62 lines starts the inner run, follows its record, translates and cleans up | 14 |

The second goes when `run` replaces the file. The first is not among the places the plan names.

## Cross-package

Files outside the group that a card changes. The group that owns each quotes it as the card leaves it:

| File | Card | Group |
| --- | --- | --- |
| `topology/definition.py` | 068 | run |
| `topology/registration.py` | 069 | run |
| `record/projections/provenance.py` | 072 | record |
| `event/kinds.py`, `tests/event/test_kinds.py` | 080 | record |
| `event/__init__.py` | 081 | record |
| `src/substrate/__init__.py` | 078 | record |
| `docs/api.md` | 078 | callers |
| `tests/topology/test_typed_topology.py` | 074 | callers |
| `tests/topology/test_joins.py`, `tests/route/test_routes.py`, `tests/record/test_inspect.py` | 065, 077, 072 | in no list of a later group but `test_inspect.py`, which is in `callers` |
| `pyproject.toml` | 079 | in no group's list |

For `run`: `Registration.views` holds Views after card 068, so `bus.py`, `run_start.py` and `trigger_firing.py` can be typed by `View`. A new View for a run is `view.for_new_run()`; a Producer's body for a run is `producer.body_for_run()`; a Trigger's Predicate is its `when`. The modules of `topology/` and `runtime/` still import from `view.definition`, `producer.definition` and, through the face, `trigger`; their cards take the new paths. The contract of card 079 gains the Topology's declaring module.

For `callers`:

- The old View form: the files of S3 outside this group, and `docs/tutorial.md:221–226`, `conformance/record_checks.py:21,92,93`, `tests/record/test_record_sources_agree.py`.
- A bare function as `when`: 15 files under `src` and 12 under `tests` pass one to a Trigger. `git grep -lP 'when=' -- src tests` lists them, with `tests/record/test_record_integrity.py` and `tests/runtime/test_cancel_producer.py`, whose `when=` is a policy's.
- The old module paths: at `8a53e53c`, 77 files under `src`, `tests` and `research` name one (`git grep -lP '(producer|view|trigger|predicate)\.definition'`), this group's own among them. Cards 065, 072, 074 and 077 move `test_joins.py`, `test_inspect.py`, `test_typed_topology.py` and `test_routes.py` off these paths. The paths work until pass 6 removes them; the list in `CHUNKS.md` holds only some of the files.

For the cards that close the pass, `process/WORKING_AGREEMENT.md`: the rows that name `producer/definition.py`, `view/definition.py`, `predicate/definition.py` and `trigger/definition.py` (the typed declaration, the firing policies, the naming rule), the row of `Registration` (it gives `Budget` and `Cap` to `topology/registration.py`), the row of the standard Views, the row of `Embedded` and the row of the Protocols (`ProducerShape`, `EmbeddedShape`).

## Settlements

- **A View is built from functions, not subclassed.** `View(name, make, decode, namespace, on=…, fold=…)`. Grounds: technical spec §16 gives it a subscription, `update(event)` and `value()`; direction 21, "every part is an instance of a class substrate ships". The old `View(name, make, decode)` is the same constructor without `on` and `fold`, so one class serves both until pass 6.
- **`for_new_run()` gives each run its own state.** Ground: one Topology is run many times (`test_declaration_runs_twice`), and a View now holds its state (rule 15).
- **`ViewShape` stays until pass 6.** It is the type of the object `make` returns in the old form, and the plan keeps that form until pass 6. No new form names it. It is not in `substrate.__all__`, so it has no heading of its own in `docs/api.md`; the section of the View marks it deprecated with the old form.
- **What an `on` means is written once**, as `sources_in` and `recorded_kinds` in `event/kinds.py`, beside `recorded_kind`. Ground: rule 12; the Trigger, the Route and the View change for the same reason.
- **The buffers' folds change the list they are given.** Ground: card 071; a copy at every event costs quadratic time, and `for_new_run()` gives each run its own list.
- **A standard View is a function that returns a View**, named like the one that exists, `kind_buffer`. Ground: F-VIEW-2 names the four others.
- **A Predicate combines by `&`, `|` and `~`.** Grounds: the plan, "`and`, `or`, `not`"; Python's data model, which has no method for those three words and has `__and__`, `__or__` and `__invert__`.
- **`Predicate[C]` is generic over its context**, because `completed` is asked by a TerminationPolicy and `when` by a Trigger.
- **`TermContext` stays in `termination/policy.py`.** It is already in the part. The two modules outside it that use it, `run_terminator.py` and `run_finalisation.py`, are the ones the plan puts into TerminationPolicy, in the group `run`.
- **`termination/policy.py` and `route/route.py` keep their names.** Ground: rule 17 as the plan applies it; both already say what they hold.
- **An old module path is a module that re-exports**, its docstring saying "deprecated". Ground: pass 2's `runtime/lifecycle_events.py`.
- **An old error name is a plain alias**, as `DECK-record.md` settles.
- **Tests.** No test is removed. Four lines of `test_trigger_import_orders_and_exports`, which expand the alias that goes, are removed in card 074, and the card says what holds their place.

## Checks made

- Every old block was compared with its file in memory, or with the text of the earlier card that writes it: each occurs once, at the line the card gives, but for the one text in `pyproject.toml` that card 079 says stands twice.
- Every whole new Python file was given to `ruff format` and `ruff check` on standard input, with no finding, and so were the larger replaced blocks to `ruff format`.
- `mypy --strict` passes on small files typed for the purpose with the new `View`, its old form and the standard Views, the `Predicate` and a Trigger that takes one, `body_for_run`, and the types of the registered body. A wrong attribute in a `lambda` given as `when` is still found.
- Small files run for the purpose: a View for a new run starts empty; combined Predicates answer; `InstanceCounts` counts a Struct payload and a dict payload.

- The existing tests the cards run pass today: `tests/` `producer`, `topology`, `route`, `event`, `record`, `runtime`, `topologies`, `examples`, `cli` and `conformance`, with `test_structure.py`, `test_public_api.py`, `test_guides_import.py` and `test_exceptions.py`, gave 881 passed and 1 skipped.

No card was applied to any tree, so the new code has not been run inside the library.

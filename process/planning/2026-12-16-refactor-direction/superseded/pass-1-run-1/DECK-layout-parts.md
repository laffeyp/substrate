# DECK: pass 1, the layout fix, step 1 — the seven part modules become packages

*2026-12-17. Cards 700–723. Written against substrate `61e620a5` (pass 1, card 669 the last built). Serves `PLAN-2026-12-16-refactor-direction-r4.md`, pass 1, "The layout": every part is a package; inside a part, `__init__.py` states the part's public names in `__all__` and every other module is private, with a leading underscore. This step covers `predicate.py`, `producer.py`, `view.py`, `trigger.py`, `bus.py`, `event.py`, `route.py`. It does not move anything out of `exceptions.py`, `limits.py`, `names.py`, `encoding.py`, `embedded.py` or `runtime/`; later steps do.*

## Concerns copied from the plan (A1)

1. "Every part is a package, whatever its size."
2. "Inside each part: `__init__.py` states the part's public names in `__all__`; every other module is private, with a leading underscore, as trio's `_core`, httpx's `_client` and pip's `_internal` are."
3. "Every path substrate-ui imports keeps working."
4. "Tests that name the current layout … Each changes in the card that changes what it names."
5. Import-linter contracts that name a moved module.
6. Registry rows in `process/WORKING_AGREEMENT.md` and `docs/api.md` that name a moved file.
7. "Every module docstring opens with one plain sentence" (pass-1 gate), for each new module.

## Inventory (A2–A4)

### What each part module holds today

Command, at `61e620a5`: `wc -l src/substrate/{predicate,producer,view,trigger,bus,event,route}.py`, then each file read in full.

| Module | Lines | `__all__` today | Every public name it defines, by concern |
| --- | --- | --- | --- |
| `predicate.py` | 38 | `Predicate`, `completed` | the type: `Predicate` (with the NOTE comment); the rule: `completed` |
| `producer.py` | 92 | `Producer`, `Body`, `ContextBody`, `on_failure` | the declaration: `ProducerKind`, `Body`, `ContextBody`, `Producer`; the runtime shapes: `ProducerShape`, `ProducerFactory`, `EmbeddedShape`; the failure wrapper: `on_failure` (with the NOTE comment) |
| `view.py` | 155 | `View`, `BufferView`, `KindBuffer`, `KindCount`, `PerKindLatest`, `StartedCompletedCounts`, `kind_buffer` | the declaration: `ViewName`, `View` (with the NOTE comment); the runtime shape: `ViewShape`; the standard Views: `BufferView`, `KindBuffer`, `KindCount`, `PerKindLatest`, `StartedCompletedCounts`, `kind_buffer` |
| `trigger.py` | 201 | `Trigger`, `Ctx`, `Predicate`, `Once`, `PerEvent`, `PerKey`, `WhileTrue`, `Logical`, `WallClock`, `Cooldown`, `FiringPolicy` | the context: `Ctx` (with the NOTE comment), `TriggerContext`; the firing policies and cooldowns: `Logical`, `WallClock`, `Cooldown`, `Once`, `PerEvent`, `PerKey`, `WhileTrue`, `FiringPolicy`; the declaration: `TriggerId`, `always`, `Trigger`; and a module `__getattr__` that serves `Predicate` from `substrate.predicate` on first use |
| `bus.py` | 274 | none | `Bus` (with the NOTE comment), and the private `_STUCK_QUIESCENT_POLLS` |
| `event.py` | 163 | none | the Event: `ProducerRef`, `BlobRef`, `Event` (with the NOTE comment), `build_envelope`; `Subscription` (with the NOTE comment); the kind vocabulary: `VOCAB_VERSION`, `InvalidReason`, `RESERVED_PREFIX`, the twelve kind constants, `LIFECYCLE_SCHEMA_VERSION`, `LIFECYCLE_KINDS`, `is_reserved`, `RunStatus`, `RunFailureReason`, `FAILURE_KINDS`, `RunPhase` |
| `route.py` | 53 | none | `Slot`; `RouteId`, `Route` |

### Who imports what

- Command: `git grep -hnoE "from (substrate|\.\.?|\.\.\.)\.?<part> import …" -- src tests research scripts examples`, per part, at `61e620a5`. Every name imported is in the table above. Names imported that are not in today's `__all__`: `ProducerShape` (`topology/registration.py:22`), `EmbeddedShape` (`topology/definition.py:9`), `ProducerFactory` (`tests/kernel/test_producer_runs_from_declaration.py:16`), `ViewName` (`substrate/__init__.py:71` and test and example files), `ViewShape` (`conformance/performance.py:23`, `record/projections/provenance.py:16`, `runtime/run_start.py:28`, `topology/registration.py:24`), `TriggerContext` (`bus.py:26`, `runtime/trigger_firing.py:17`, `topology/join.py:13`, `topology/registration.py:23`).
- Command: `git -C ../substrate-ui grep -hoE "substrate\.(predicate|producer|view|trigger|bus|event|route) import [A-Za-z_, ]*"`. Output: `substrate.event import Subscription` (1), `substrate.trigger import PerEvent, Ctx` (1). Both names stay served at the same path.
- Command: `git grep -n "import \*"` over `src tests research`, and over substrate-ui for these seven modules: no hits. No importer depends on the star-export of a module without `__all__`.
- Module-attribute access: `tests/kernel/test_declaration_state_shared.py:12` does `import substrate.producer as _prod` and reads `_prod.Body`, `_prod.Producer`, both served by the package. No `monkeypatch.setattr` or `mock.patch` targets a name in these seven modules (`git grep -n "monkeypatch.setattr(\"substrate\."` over `tests research`).

### Tests that name a moved file (concern 4)

- Command: `git grep -nE "(predicate|producer|view|trigger|bus|event|route)\.py" -- tests research/tests scripts` and `git grep -nE "substrate/(predicate|producer|view|trigger|bus|event|route)\b"`: no test names a file path of the seven modules. None changes.
- Read for the instance the search cannot find: `tests/kernel/test_typed_topology.py` lines 38–107 imports `substrate.trigger` and `substrate.predicate` in a subprocess, under a bare `substrate` package, and checks the import order, `__all__` of `substrate.trigger` as a set, each name in the module's `__dict__`, `Predicate`'s argument type, and that an unknown name raises `AttributeError`. It names module paths, which do not change. Cards 715, 716, 718–721 run it by name.

### Import-linter contracts (concern 5)

- Command: `grep -nE "substrate\.(predicate|producer|view|trigger|bus|event|route)\b" pyproject.toml`. Lines 181 (a comment), 197, 209–213, 223, 230, 255, 262 name the seven as modules. import-linter reads a name that is a package as the package and all its descendants (layers and forbidden contracts alike), so each contract covers the same code after the move. `pyproject.toml` does not change, and no card runs `lint-imports` (checklist C8); it runs at the pass close (G1).

### Registry rows (concern 6)

- Command: `grep -nE "\b(predicate|producer|view|trigger|bus|event|route)\.py\b" process/WORKING_AGREEMENT.md docs/api.md`. `process/WORKING_AGREEMENT.md` lines 68, 69, 70, 88, 116, 117, 126; `docs/api.md`: none.
- Read for instances the search cannot find: line 61 names `substrate/{producer,view,predicate,trigger,route,names}.py` (brace form); line 59 names `substrate/kernel/envelope.py` for `Event`, `BlobRef`, `ProducerRef`, `Subscription` (a path that did not exist at `61e620a5`); line 68 names `substrate/kernel/bus.py` likewise. All nine go to card 723.
- `docs/api.md` names no file of the seven parts; it is not changed.

### Probes (K3)

- Ruff 0.15.17 on a three-file package typed in the scratchpad: `from ._a import X as X` in a non-`__init__` module and `from ._b import X` with `__all__ = ["X"]` in `__init__.py` both pass `ruff check`. A name imported only for an annotation under `from __future__ import annotations` passes `ruff check` (F401 counts annotation uses).
- `git mv` into a folder that does not exist fails, so each package card runs `mkdir` first. No `src/substrate/<part>/` folder exists at `61e620a5` (`ls -d`).

### Leaves first by the import graph (A5)

At module level: `event` imports nothing in substrate; `route` imports `names`; `producer` imports `names`, `event`; `view` imports `names`, `event`; `trigger` imports `encoding`, `names`, `event`, `producer`; `predicate` imports `event`, `trigger`; `bus` imports `event`, `encoding`, `exceptions`, `trigger`, `record.sidecar` and three `runtime` modules. Card order follows: event, route, producer, view, trigger, predicate, bus. Each part's chain touches only its own files, and every importer reaches a part by its unchanged module path, so the chains do not depend on each other; the order is the graph's, not a requirement.

### Cross-package (A6)

- Files outside the seven modules that a card changes: `process/WORKING_AGREEMENT.md` (card 723).
- Lines inside the seven that import a module a later step moves: `exceptions` (`bus.py:25`), `encoding` (`trigger.py:15`, `bus.py:24`), `names` (`producer.py:13`, `view.py:15`, `trigger.py:16`, `route.py:13`), `runtime.*` (`bus.py:30–32`, `36`), `topology.registration` (`producer.py:17`, `bus.py:37`). Each keeps its target and gains one dot.

## The split (B5: private module names within a part)

| Part | `__init__.py` `__all__` | Private module (concern) | Names |
| --- | --- | --- | --- |
| event | 27 names, every public name `event.py` defines | `_event.py` (the Event and what is stored with it; `git mv` target) | `ProducerRef`, `BlobRef`, `Event`, `build_envelope` |
| | | `_subscription.py` (what a View, Trigger or Route receives) | `Subscription` |
| | | `_kind_vocabulary.py` (the kind vocabulary) | `VOCAB_VERSION`, `InvalidReason`, `RESERVED_PREFIX`, the twelve kinds, `LIFECYCLE_SCHEMA_VERSION`, `LIFECYCLE_KINDS`, `is_reserved`, `RunStatus`, `RunFailureReason`, `FAILURE_KINDS`, `RunPhase` |
| route | `RouteId`, `Slot`, `Route` | `_route.py` (the Route; `git mv` target) | `RouteId`, `Route` |
| | | `_slot.py` (where a Route stages a value) | `Slot` |
| producer | today's four; `ProducerKind`, `ProducerShape`, `ProducerFactory`, `EmbeddedShape` re-exported as `X as X` | `_producer.py` (the declaration; `git mv` target) | `ProducerKind`, `Body`, `ContextBody`, `Producer` |
| | | `_shapes.py` (the shapes the runtime drives) | `ProducerShape`, `ProducerFactory`, `EmbeddedShape` |
| | | `_on_failure.py` (the failure wrapper) | `on_failure` |
| view | today's seven; `ViewName`, `ViewShape` re-exported as `X as X` | `_view.py` (the declaration; `git mv` target) | `ViewName`, `View` |
| | | `_view_shape.py` (the shape the runtime drives) | `ViewShape` |
| | | `_standard_views.py` (the standard Views) | `BufferView`, `KindBuffer`, `KindCount`, `PerKindLatest`, `StartedCompletedCounts`, `kind_buffer` |
| trigger | today's eleven; `TriggerContext`, `TriggerId`, `always` re-exported as `X as X`; the lazy `Predicate` `__getattr__` | `_trigger.py` (the declaration; `git mv` target) | `TriggerId`, `always`, `Trigger` |
| | | `_context.py` (the trigger context) | `Ctx`, `TriggerContext` |
| | | `_firing_policy.py` (firing policies and cooldowns) | `Logical`, `WallClock`, `Cooldown`, `Once`, `PerEvent`, `PerKey`, `WhileTrue`, `FiringPolicy` |
| predicate | `Predicate`, `completed` | `_predicate.py` (the type; `git mv` target) | `Predicate` |
| | | `_completed.py` (the completed rule) | `completed` |
| bus | `Bus` | `_bus.py` (the single writer and its append cycle; `git mv` target) | `Bus` |

Each NOTE comment moves with the code it sits above: event's envelope NOTE stays in `_event.py`, its Subscription NOTE goes to `_subscription.py`; trigger's `Ctx` NOTE to `_context.py`; producer's `on_failure` NOTE to `_on_failure.py`; view's, predicate's and bus's stay in the `git mv` target.

## Cards (B4)

Every card: at most two files, one concept; checks are `ruff check` and `ruff format --check` on the changed Python files, `mypy` on the changed `src/substrate` files, `pytest tests research/tests --collect-only -q` (imports every test module), and `pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`, the tests over the parts; card 723 changes no Python file and checks its edits by `grep`.

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 700 | event-becomes-a-package | move | `event.py` → `event/_event.py`; `event/__init__.py` (new) | none |
| 701 | event-subscription-module | move (copy) | `event/_subscription.py` (new); `event/__init__.py` | 700 |
| 702 | event-kind-vocabulary-module | move (copy) | `event/_kind_vocabulary.py` (new); `event/__init__.py` | 700, 701 |
| 703 | event-body-holds-the-event-only | remove | `event/_event.py` | 700–702 |
| 704 | route-becomes-a-package | move | `route.py` → `route/_route.py`; `route/__init__.py` (new) | none |
| 705 | route-slot-module | move (copy) | `route/_slot.py` (new); `route/__init__.py` | 704 |
| 706 | route-body-holds-the-route-only | remove | `route/_route.py` | 704, 705 |
| 707 | producer-becomes-a-package | move | `producer.py` → `producer/_producer.py`; `producer/__init__.py` (new) | none |
| 708 | producer-shapes-module | move (copy) | `producer/_shapes.py` (new); `producer/__init__.py` | 707 |
| 709 | producer-on-failure-module | move (copy) | `producer/_on_failure.py` (new); `producer/__init__.py` | 707, 708 |
| 710 | producer-body-holds-the-producer-only | remove | `producer/_producer.py` | 707–709 |
| 711 | view-becomes-a-package | move | `view.py` → `view/_view.py`; `view/__init__.py` (new) | none |
| 712 | view-shape-module | move (copy) | `view/_view_shape.py` (new); `view/__init__.py` | 711 |
| 713 | view-standard-views-module | move (copy) | `view/_standard_views.py` (new); `view/__init__.py` | 711, 712 |
| 714 | view-body-holds-the-view-only | remove | `view/_view.py` | 711–713 |
| 715 | trigger-becomes-a-package | move | `trigger.py` → `trigger/_trigger.py`; `trigger/__init__.py` (new) | none |
| 716 | trigger-context-module | move (copy) | `trigger/_context.py` (new); `trigger/__init__.py` | 715 |
| 717 | trigger-firing-policy-module | move (copy) | `trigger/_firing_policy.py` (new); `trigger/__init__.py` | 715, 716 |
| 718 | trigger-body-holds-the-trigger-only | remove | `trigger/_trigger.py` | 715–717 |
| 719 | predicate-becomes-a-package | move | `predicate.py` → `predicate/_predicate.py`; `predicate/__init__.py` (new) | none |
| 720 | predicate-completed-module | move (copy) | `predicate/_completed.py` (new); `predicate/__init__.py` | 719 |
| 721 | predicate-body-holds-the-alias-only | remove | `predicate/_predicate.py` | 719, 720 |
| 722 | bus-becomes-a-package | move | `bus.py` → `bus/_bus.py`; `bus/__init__.py` (new) | none |
| 723 | registry-names-the-part-packages | retarget (doc) | `process/WORKING_AGREEMENT.md` | 700–722 |

Run order: the seven chains touch disjoint files and may run side by side (checklist E2), one builder per chain; card 723 runs after all seven.

## Coverage (B2, B3)

Every public name of the seven modules is in one row of "The split" and moved by one card: the `git mv` target's names by the package card (700, 704, 707, 711, 715, 719, 722); each other concern by one copy card (701, 702, 705, 708, 709, 712, 713, 716, 717, 720) and its removal from the target by one remove card (703, 706, 710, 714, 718, 721). The trigger module `__getattr__` moves by card 715. The nine registry rows are card 723's. No test changes (concern 4); `pyproject.toml` and `docs/api.md` do not change (concerns 5, 6).

## Settled (B5)

1. **A private module is named for the main name it holds, or for its concern when it holds several of a kind**: `_event.py`, `_route.py`, `_bus.py`, `_slot.py`, `_context.py`, `_firing_policy.py`, `_standard_views.py`, `_kind_vocabulary.py`. Grounds: plan, pass 1 layout (leading underscore, one module per concern); practice — httpx's `_client.py` (holds `Client`), `_models.py`, `_exceptions.py`; trio's `_core/_run.py`. The brief's examples `trigger/_context.py` and `trigger/_firing_policy.py` are used as given. `_kind_vocabulary.py` takes the name `process/WORKING_AGREEMENT.md` line 116 already gives the group ("The kind vocabulary").
2. **A part's `__init__.py` serves every public name its module defined; `__all__` keeps today's list where one existed, and lists every public name the module defined where none existed** (`event`, `route`, `bus`). Names served outside `__all__` are imported as `X as X`. Grounds: the brief ("the same names the module exports today, so every import … keeps working unchanged"); Python reference, `import` statement — without `__all__` a module's public names are those not beginning with an underscore; mypy `--strict` sets `no_implicit_reexport`, under which `from m import X as X` is the explicit re-export (mypy docs, `--no-implicit-reexport`); ruff treats the redundant alias as an explicit re-export (probe above). `tests/kernel/test_typed_topology.py` asserts `substrate.trigger.__all__` as a set of eleven, so `TriggerContext`, `TriggerId`, `always` cannot join it.
3. **A concern leaves the `git mv` target by Fowler's *Move Function* mechanics**: copy it to the new private module, point `__init__.py` at the copy (one card, two files), then delete the source copy (one card, one file). Grounds: Fowler, *Refactoring* 2nd ed., Move Function ("copy the function to the target context … change the source into a delegating function … consider inlining"); hard rule 6 (two files a card). The other order, the target re-exporting from the new module, makes a cycle in the Event part (`_subscription.py` needs `Event` from `_event.py`) and in the View part, so one mechanism is used for all seven. Between the two cards the source copy is unused: every importer reaches the part through `substrate.<part>`, and the target's own uses are annotations.
4. **The run-status names (`RunStatus`, `RunFailureReason`, `RunPhase`) stay with the kind vocabulary** in `event/_kind_vocabulary.py`, as `process/WORKING_AGREEMENT.md` line 116 groups them; `FAILURE_KINDS` reads the kind constants and `RunPhase` reads `RunStatus`, so a split would add imports inside one concern. Grounds: project — the registry row; Common Closure Principle (Martin): the names change together with the vocabulary version.
5. **The lazy `Predicate` of `substrate.trigger` moves to `trigger/__init__.py`.** It is part of the package's public face (PEP 562 module `__getattr__`), and `tests/kernel/test_typed_topology.py` requires that importing `substrate.trigger` does not import `substrate.predicate` and that `Predicate` then sits in the package's `__dict__`. Grounds: the test; PEP 562.
6. **Each package card's `__init__.py` opens with one sentence: "The <Part> part: its public names, from the private modules beside this file."** The `git mv` target keeps its old docstring until its remove card, which gives it one sentence for what it then holds; each new module opens with one sentence. Grounds: plan, pass 1 ("Each file opens with one plain sentence"); PEP 257; `process/WORKING_AGREEMENT.md` "Comments" (one description at the top, no other comment).
7. **`pyproject.toml` does not change.** import-linter resolves a contract's module name to the module and, for a package, all its descendants (import-linter docs, "Contract types"), so the contracts cover the same code. `lint-imports` runs at the pass close (checklist G1), not in a card (C8).
8. **Checks per card** are those of checklist C8 and direction 25: ruff and mypy on the changed files; `pytest --collect-only` over `tests research/tests`, because a package move can break any importer at import time and collection imports every test module; and the kernel, library, topology and public-API tests, which exercise the seven parts. The same set as card 128, the last card that changed the form of a part module.
9. **The two registry rows with paths that never existed** (`substrate/kernel/envelope.py`, `substrate/kernel/bus.py`) are corrected in card 723 with the others, since they are the rows of the Event and the Bus. Grounds: hard rule 7 (the registry names where each type lives).

## Not in this step

- `exceptions.py`, `limits.py`, `names.py`, `encoding.py`, `embedded.py`, `runtime/` (brief: later steps).
- The `__pycache__` folder under `src/substrate/` keeps stale `predicate.cpython-312.pyc` and the like; the import system loads a `__pycache__` file only beside its source, so a package of the same name wins. No card removes them; they are untracked.

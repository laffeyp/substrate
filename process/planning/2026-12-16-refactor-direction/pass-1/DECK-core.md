# Deck: core, cards 001–048

The 32 files of the group, read in full on branch `pass1-run2` at `049546fe`. No source file under `src/substrate` changed up to `6abba0da`; `pyproject.toml` did, and card 039 quotes it as it stands there. Cards 049–060 are unused.

## The concerns, from pass 1 of the plan

- Every part is a package that states its names.
- `_support/` empties into the homes the form gives each piece. Each old place re-exports, so one definition exists at every commit and every importer keeps working. The closing cards remove the folder.
- The library's errors live in `exceptions.py`, and one part's own in that part's `exceptions.py`, all under `SubstrateError`.
- Imports sit at the top of the module.
- Each module docstring is one plain sentence with no history.

## Build order

Number order, with two cards of `tests-kernel` inside it:

- **221 directly after 033.** `tests/kernel/test_errors_name_the_value.py:95` reads `bus.py` from disk.
- **250 directly after 048.** `tests/kernel/test_typed_topology.py:93-95` reads `Predicate.__value__`, and lines 83–89 list the names of the `trigger` face.

## Every file and its card

| File | Home cards | Finish card |
| --- | --- | --- |
| `__init__.py` | | 047 |
| `__main__.py` | | 046 |
| `_support/__init__.py` | | none: removed with the folder by the closing cards |
| `_support/contracts.py` | 025, 026, 029 | none: only re-exports after 029 |
| `_support/encoding.py` | 007, 008 | none: only re-exports after 008 |
| `_support/errors.py` | 002, 004, 005, 034 | none: only re-exports after 034 |
| `_support/kinds.py` | 003, 009, 012, 013, 014 | none: re-exports, and `FAILURE_KINDS`, after 014 |
| `_support/limits.py` | 010, 016–021 | none: only re-exports after 021 |
| `_support/names.py` | 001, 015, 023, 024, 028, 030, 032 | none: only re-exports after 032 |
| `bus.py` → `bus/bus.py` | 033 | 035 |
| `event.py` → `event/event.py` | | 011 |
| `route.py` → `route/route.py` | 022 | 023 |
| `predicate/__init__.py` | | 042 |
| `predicate/definition.py` | | 048 |
| `producer/__init__.py` | | 040 |
| `producer/definition.py` | 024 | 025 |
| `producer/embedded.py` | | 036 |
| `producer/failure.py` | | 040 |
| `termination/__init__.py` | | 042 |
| `termination/policy.py`, `termination/recipes.py` | | 041 |
| `topology/__init__.py` | | 044 |
| `topology/builder.py` | | meets the form: `ruff check --config ruff-form.toml` and `pytest tests/test_structure.py --runxfail -k "topology/builder.py"` both exit 0 on it today, and it imports nothing from `_support` |
| `topology/definition.py` | | 032 |
| `topology/join.py` | | 043 |
| `topology/registration.py` | | 031 |
| `trigger/__init__.py` | | 048 |
| `trigger/context.py` | | 029 |
| `trigger/definition.py` | | 030 |
| `view/__init__.py`, `view/standard.py` | | 027 |
| `view/definition.py` | 026 | 028 |

New files, with the card that last changes each: `utils.py` 002, `encoding.py` 010, `exceptions.py` 031, `event/__init__.py` 045, `event/kinds.py` 012, `route/__init__.py` 045, `bus/__init__.py` 035, `bus/exceptions.py` 034, `producer/exceptions.py` 036, `record/exceptions.py` 006, `runtime/exceptions.py` 038.

## Cards and prerequisites

| Card | What it does | Depends on |
| --- | --- | --- |
| 001 | `utils.py`: `kebab` | |
| 002 | `utils.py`: `describe_error` | 001 |
| 003 | `_support/kinds.py` states its names in `__all__`, so it can re-export what leaves it | |
| 004 | `exceptions.py`: nine classes | 002 |
| 005 | `record/exceptions.py`: five classes | 004 |
| 006 | `record/exceptions.py`: `ReplayError` | 005 |
| 007 | `exceptions.py`: `NonCanonicalValueError` | 004 |
| 008 | `encoding.py` | 007 |
| 009 | `encoding.py`: `InvalidReason` | 003, 008 |
| 010 | `encoding.py`: the JSON-safe range; four unread limits deleted | 009 |
| 011 | `event/` | |
| 012 | `event/kinds.py`: the kind strings, the versions, `RESERVED_PREFIX`, `is_reserved` | 009, 011 |
| 013 | `runtime/run_result.py`: `RunStatus`, `RunPhase` | 012 |
| 014 | `runtime/lifecycle_events.py`: `RunFailureReason` | 013 |
| 015 | `InstanceId`, `ContentHash` and `CanonicalValue` deleted: no code reads them | 001 |
| 016 | `record/framing.py`: `FRAME_MAX_BYTES` | 005, 010 |
| 017 | `record/record_writer.py`: `SEGMENT_MAX_BYTES` | 016 |
| 018 | `record/live.py`: `POLL_INTERVAL_MS` | 014, 017 |
| 019 | `runtime/payload_resolution.py`: `BLOB_THRESHOLD_BYTES` | 018 |
| 020 | `runtime/lifecycle_events.py`: `INITIAL_TRIGGER_ID` | 014, 019 |
| 021 | `runtime/execution.py`: `BUDGET_US`, `HYSTERESIS_K` | 020 |
| 022 | `route/` | 001 |
| 023 | `route/route.py`: `RouteId`; finish | 015, 022 |
| 024 | `producer/definition.py`: `ProducerKind` | 023 |
| 025 | `producer/definition.py`: the three shapes; finish | 011, 024 |
| 026 | `view/definition.py`: `ViewShape` | 025 |
| 027 | `view/standard.py`, `view/__init__.py`; finish | 001, 012, 026 |
| 028 | `view/definition.py`: `ViewName`; finish | 027 |
| 029 | `trigger/context.py`: `TriggerContext`; finish | 023, 026, 028 |
| 030 | `trigger/definition.py`: `TriggerId`, `always`; finish | 010, 028, 029 |
| 031 | `exceptions.py`: `RegistrationError`; `topology/registration.py` finish | 007, 025, 028, 029 |
| 032 | `topology/definition.py`: `_wire_kind`; finish | 002, 012, 030, 031 |
| 033 | `bus/`; **221 next** | 002, 012 |
| 034 | `bus/exceptions.py` | 005, 033, 221 |
| 035 | `bus/bus.py`, `bus/__init__.py`; finish | 010, 014, 019, 029, 034 |
| 036 | `producer/exceptions.py`; `producer/embedded.py` finish | 004, 012, 013 |
| 037 | `runtime/exceptions.py`: `RecordNotAtRestError` | 004 |
| 038 | `runtime/exceptions.py`: `_EventCapExceededError` | 037 |
| 039 | `pyproject.toml`: the import contracts name the new modules | 005, 010, 031, 036, 038 |
| 040 | `producer/__init__.py`, `producer/failure.py`; finish | 025, 036 |
| 041 | `termination/policy.py`, `termination/recipes.py`; finish | |
| 042 | `termination/__init__.py`, `predicate/__init__.py`; finish | |
| 043 | `topology/join.py`; finish | 029 |
| 044 | `topology/__init__.py`; finish | 032, 043 |
| 045 | `event/__init__.py`, `route/__init__.py`; finish | 012, 023 |
| 046 | `__main__.py`; finish | |
| 047 | `__init__.py`; finish | 002, 006, 012, 013, 019, 028, 031, 034, 036, 037 |
| 048 | `predicate/definition.py`, `trigger/__init__.py`; finish; **250 next** | 012, 030 |

## Lines of `record/` and `runtime/` these cards change

The `record-runtime` writer quotes each file as it stands after these edits. "Before" is the file at `6abba0da`. Every other line of `record/` and `runtime/` is untouched.

| File | Card | Lines before | Change |
| --- | --- | --- | --- |
| `record/exceptions.py` | 005, 006 | new | six classes; complete |
| `record/replay.py` | 006 | 39 | `SubstrateError` leaves the `_support.errors` import |
| | | after 40 | adds `from .exceptions import ReplayError as ReplayError` |
| | | 47–50 | `class ReplayError` and the two blank lines after it go |
| `record/framing.py` | 016 | 31 | the `_support.limits` import goes |
| | | after 38 | adds a blank line and `FRAME_MAX_BYTES = 1 * 1024 * 1024` |
| `record/record_writer.py` | 017 | 34 | the `_support.limits` import goes |
| | | after 39 | adds a blank line and `SEGMENT_MAX_BYTES = 64 * 1024 * 1024` |
| `record/live.py` | 018 | 35 | the `_support.limits` import goes |
| | | after 39 | adds a blank line and `POLL_INTERVAL_MS = 100` |
| `record/read_model.py` | none | | untouched: line 35 still imports `INITIAL_TRIGGER_ID` from `_support.limits`, and its finish card takes it from `runtime.lifecycle_events` |
| `runtime/exceptions.py` | 037, 038 | new | two classes; complete |
| `runtime/run_result.py` | 013 | 3 | the docstring becomes `"""A run's status, phase and result, and the ambient reads of the run a coroutine is in."""` |
| | | after 7 | adds `from enum import StrEnum` |
| | | 13 | the `_support.kinds` import goes |
| | | before 20 | adds `class RunStatus` and `class RunPhase` |
| `runtime/lifecycle_events.py` | 014 | 48–68 | the import block: adds `from enum import StrEnum`; `InvalidReason` from `..encoding`, the kinds from `..event.kinds`; `ProducerRef` still from `..event`; nothing from `_support` |
| | 020 | after 68 | adds a blank line and `INITIAL_TRIGGER_ID = "__initial__"`, between the imports and `RunFailureReason` |
| | 014 | before 71 | adds `class RunFailureReason` |
| `runtime/payload_resolution.py` | 019 | 19 | the `_support.limits` import goes |
| | | after 30 | adds a blank line and `BLOB_THRESHOLD_BYTES = 64 * 1024` |
| `runtime/execution.py` | 021 | 34 | the `_support.limits` import goes |
| | | before 53 | adds `BUDGET_US = 100` and `HYSTERESIS_K = 3` |
| `runtime/external_event.py` | 037 | after 29 | adds `from .exceptions import RecordNotAtRestError as RecordNotAtRestError` |
| | | 73–76 | `class RecordNotAtRestError` and the two blank lines after it go |
| `runtime/producer_supervisor.py` | 038 | before 37 | adds `from .exceptions import _EventCapExceededError` |
| | | 46–53 | `class _EventCapExceeded` and the two blank lines after it go |
| | | 122, 158 | the name becomes `_EventCapExceededError` |

`record/replay.py`, `runtime/external_event.py` and `runtime/producer_supervisor.py` receive no name; each loses a class to its part's `exceptions.py`, which cannot happen without changing them.

**For the `record-runtime` writer:** finish the faces `record/__init__.py` and `runtime/__init__.py` after every other module of both folders. Until then those modules still import `_support`, and `_support` imports `record.framing`, `record.live`, `record.record_writer`, `record.exceptions`, `runtime.run_result`, `runtime.lifecycle_events` and `runtime.payload_resolution`. A face that loads its modules earlier would meet a partly loaded `_support` module.

## Import cycles

Method: each card's new imports were traced by hand against the current load order (`python -X importtime -c "import substrate"`), for each first import named in the brief. `import substrate.bus`, `.predicate`, `.record` and `.runtime` all run `substrate/__init__.py` first, so in a normal process they share that order. `tests/kernel/test_typed_topology.py` also loads `trigger` and `predicate` modules with `substrate/__init__.py` left out, so the trace covers that case too. No card was run.

The rule that keeps each commit free of a cycle: when `_support/X.py` starts to import a home, that home and everything it loads have already stopped importing `_support/X.py`. Three places need more:

- **014.** `lifecycle_events.py` leaves `_support.kinds` completely in the card in which `_support.kinds` starts to import it.
- **026 to 028.** `view/__init__.py` loads `view/standard.py`, so `standard.py` takes `ViewName` from `view/definition.py` one card before the type moves.
- **021 and 034.** `runtime.execution` and `bus` load modules that import `_support.limits` and `_support.errors` back. Those two files therefore load the moved names through a module `__getattr__` (PEP 562), which tests the name before it imports.

Traced again on 2026-12-18 for the names that changed home:

- **`is_reserved`, `RESERVED_PREFIX` (012).** `event/kinds.py` imports nothing of `substrate`, and `event/__init__.py` loads only it and `event/event.py`. `topology/definition.py` (032) and, later, the `runtime/` modules import it; nothing leads back.
- **`INITIAL_TRIGGER_ID` (020).** `_support/limits.py` already loads nothing that imports it back; it now loads `runtime/lifecycle_events.py`, which since 014 imports only `encoding`, `event` and `event.kinds`. `record/read_model.py` still imports `_support.limits`, and `_support.limits` no longer imports `record.read_model`, so that edge runs one way.
- **`TriggerContext`, `TriggerId` in the `trigger` face (048).** Both come from modules the face already loads.
- **`EmbeddedRunFailed`, `InnerRootRequired` in the `producer` face (040).** `producer/exceptions.py` imports only the top `exceptions.py`.

## Searches run

At `049546fe`:

- `git grep -n "_support\b" -- . ':!process' ':!src/substrate/_support'`: every importer, by name.
- A search for imports of `bus`, `event` and `route` over `src`, `tests`, `research` and `scripts`: every importer uses only names the new faces export.
- A search for importers of each error class that moves, over `src`, `tests`, `research`, `scripts` and `../substrate-ui`.
- `git grep -nE "ADMISSION_BOUND|FSYNC_INTERVAL_MS|SIDECAR_FLUSH_MS|WRITER_STATS_INTERVAL_MS" -- src tests research scripts`: the four definitions and nothing else.
- `git grep -nE "except SubstrateError|SubstrateError\)" -- src`: class definitions only. Nothing catches `SubstrateError`, so the added bases change no path.
- An `ast` scan of `src`, `research` and `scripts` for the names imported from each part by code outside it: the ground for each face in 027, 035, 042, 044 and 045.
- `ruff check --config ruff-form.toml` on the group's files.

Every quoted block that no earlier card changes was compared with its source file: the text and the line numbers match. Blocks quoted "as card NNN leaves" a file were followed by hand.

The tests pass today: 436 in `tests/kernel`, `tests/library`, `tests/topology`, `tests/record`, `tests/test_public_api.py` and `tests/command_line/test_main_module.py`. Another run of `tests/conformance`, three command-line and agent files and the `Join` example test gave 51 passed and 1 skipped (the performance check, which is opt-in).

## Readings of the form and the brief

- **`ruff-form.toml` and the structure test** run on a module when it is finished and on each new home. They are not run on `_support/`, nor on the `record/` and `runtime/` modules another group finishes.
- **The import contracts** change in one card, 039. Earlier cards add modules the contracts do not yet name; that fails nothing, and naming them in each card would put three files in a card.
- **The Architect's NOTE in `topology/registration.py`** sat inside the module docstring. Card 031 moves it, word for word, to a `# NOTE:` comment above `class Registration`.

- **Rules 11 to 21.** The plan ("The code inside the files") keeps the bodies pass 1 moves. The import aliases of `topology/definition.py` (`_dc`, `_Producer` and the rest) are used all through its body and stay with it; `trigger/definition.py`'s one alias, `_dataclass`, becomes `dataclass` in card 030, which writes both lines that name it.

## Points the form now settles

- **`producer/__init__.py`** names the package's two errors beside six names of `producer/definition.py` (card 040). `ProducerFactory` is left at its module path: only a test imports it.
- **`trigger/__init__.py`** names thirteen: the eleven of today, `TriggerContext` and `TriggerId` (card 048).
- **`event/__init__.py`** names `is_reserved` and leaves `RESERVED_PREFIX` at `event/kinds.py`: outside the package only a test reads it (card 045).
- **`is_reserved` and `RESERVED_PREFIX`** are in `event/kinds.py` (card 012), and **`INITIAL_TRIGGER_ID`** in `runtime/lifecycle_events.py` (card 020).
- **`InstanceId`, `ContentHash`, `CanonicalValue`** are deleted; no code reads them (card 015).
- **`ProducerKind`** is not imported by `runtime/lifecycle_events.py`.
- **`FAILURE_KINDS`** stays defined in `_support/kinds.py`. Card 101 defines it in `cli/utils.py` and leaves the old one, so that constant has two definitions until `_support/` goes.

## Left for the closing cards

- `docs/api.md:688` says `ViewName` is defined in `substrate._support.names`; it is `substrate.view.definition` after card 028.
- `docs/api.md`, "Errors", says `InnerRootRequired` and `RecordNotAtRestError` do not derive from `SubstrateError`; both do after cards 036 and 037.
- `docs/api.md:12`, `docs/architecture/public-api-migration.md:19` and `docs/architecture/topology-and-runtime.md:30` describe `_support`.
- `process/WORKING_AGREEMENT.md`: its registry rows name `substrate/kernel/…`, paths that were already gone before this pass. No row names a file these cards move, so no card changes it.

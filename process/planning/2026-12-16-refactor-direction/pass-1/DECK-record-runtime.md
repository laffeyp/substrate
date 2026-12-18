# Deck: record-runtime, cards 061–078

The 31 files of `src/substrate/record` and `src/substrate/runtime`, read in full on branch `pass1-run2` at `bd29bf2a`; their source has not changed since `6abba0da`. Each is quoted as the core cards leave it, by the table in `DECK-core.md` and the core cards it names, as corrected on 2026-12-18. The form is the one at `574c6c5c`. Cards 079–100 are unused.

## The concerns, from pass 1 of the plan

- No empty files: each `__init__.py` imports its package's public names and lists them in `__all__`.
- `_support/` goes; each name is imported from the home the form gives it.
- Each error is imported from the module the form gives it.
- Imports sit at the top of the module.
- Each module docstring is one plain sentence with no history.

## Every file and its card

| File | Card | What it needs |
| --- | --- | --- |
| `record/__init__.py` | 076 | docstring, imports and `__all__` |
| `record/blobstore.py` | 078, 061 | `fsync_dir` and `_read_all` leave for `record/utils.py` (078); docstring, `_support` import (061) |
| `record/framing.py` | 061 | docstring, `_support` imports |
| `record/inputs.py` | 062 | docstring, `_support` import |
| `record/live.py` | 064 | docstring, `_support` imports, its copy of `_read_all` goes |
| `record/locking.py` | 063 | docstring, `_support` import, two imports inside functions |
| `record/read_model.py` | 065 | docstring, `_support` imports |
| `record/record_reader.py` | 064 | docstring, `_support` import, `fsync_dir` import |
| `record/record_writer.py` | 063 | docstring, `_support` import, `fsync_dir` import, two imports inside functions |
| `record/replay.py` | 065 | docstring, `_support` imports |
| `record/sidecar.py` | 062 | docstring |
| `record/projections/__init__.py` | 068 | docstring, imports and `__all__` |
| `record/projections/divergence.py` | 066 | docstring, `_support` import |
| `record/projections/graph.py` | 067 | docstring, `_support` import |
| `record/projections/narration.py` | 067 | docstring, `_support` imports |
| `record/projections/provenance.py` | 068 | docstring, `_support` imports |
| `record/projections/summary.py` | 066 | docstring, `_support` import |
| `runtime/__init__.py` | 077 | docstring, imports and `__all__`, `NOTE` comment |
| `runtime/execution.py` | 074 | docstring, `_support` imports, `RegistrationError` import |
| `runtime/external_event.py` | 073 | docstring, `_support` imports, `RegistrationError` import |
| `runtime/lifecycle_events.py` | 075 | docstring |
| `runtime/payload_resolution.py` | 070 | docstring, `_support` imports |
| `runtime/producer_input.py` | 070 | `_support` imports |
| `runtime/producer_supervisor.py` | 073 | docstring, `_support` imports |
| `runtime/run_finalisation.py` | 069 | docstring, `_support` imports |
| `runtime/run_manifest.py` | 072 | `_support` import |
| `runtime/run_result.py` | none | finished by core's card 013, which takes out its one `_support` import and gives it a docstring that covers the two enums it receives |
| `runtime/run_start.py` | 072 | docstring, `_support` imports |
| `runtime/run_terminator.py` | 069 | docstring, `_support` import |
| `runtime/subscription_index.py` | 071 | docstring |
| `runtime/trigger_firing.py` | 071 | docstring, `_support` imports |

One file is new: `record/utils.py` (078). `record/exceptions.py` and `runtime/exceptions.py` are core's, finished by cards 006 and 038.

## Cards and prerequisites

**Build order: 078, 062, 063, 064, 061, 065, 066, 067, 068, 069, 070, 071, 072, 073, 074, 075, 076, 077**, after every core card and the two `tests-kernel` cards inside core's order.

078 comes first because it creates `record/utils.py`. It leaves an explicit re-export of `fsync_dir` in `blobstore.py`, which `mypy --strict` accepts, for the two modules that still import it there. 063 and 064 point those two at `record/utils.py`. 061 then turns the re-export into a plain import. `fsync_dir` is defined once at every commit. `_read_all` becomes `read_all` in the same file: `blobstore.py` takes it in 078 and `live.py` in 064, and between the two `live.py` keeps its private copy, so one public definition exists at every commit. The table is in build order.

| Card | What it does | Depends on |
| --- | --- | --- |
| 078 | `record/utils.py`: `read_all` and `fsync_dir`, from `record/blobstore.py` | the core cards |
| 062 | finish `record/inputs.py`, `record/sidecar.py` | 004 |
| 063 | finish `record/locking.py`, `record/record_writer.py` | 004, 017, 078 |
| 064 | finish `record/record_reader.py`, `record/live.py` | 004, 005, 012, 018, 078 |
| 061 | finish `record/blobstore.py`, `record/framing.py` | 004, 005, 008, 016, 063, 064, 078 |
| 065 | finish `record/read_model.py`, `record/replay.py` | 004, 005, 006, 008, 012, 014, 020 |
| 066 | finish `projections/divergence.py`, `projections/summary.py` | 008, 012 |
| 067 | finish `projections/graph.py`, `projections/narration.py` | 012, 013, 014, 020 |
| 068 | finish `projections/provenance.py`, `projections/__init__.py` | 004, 026, 065, 066, 067 |
| 069 | finish `runtime/run_finalisation.py`, `runtime/run_terminator.py` | 002, 008, 012, 013, 014 |
| 070 | finish `runtime/payload_resolution.py`, `runtime/producer_input.py` | 004, 008, 009, 012, 019 |
| 071 | finish `runtime/trigger_firing.py`, `runtime/subscription_index.py` | 002, 012, 029, 030 |
| 072 | finish `runtime/run_manifest.py`, `runtime/run_start.py` | 002, 012, 020, 026, 031 |
| 073 | finish `runtime/external_event.py`, `runtime/producer_supervisor.py` | 002, 008, 012, 019, 031, 035, 037, 038 |
| 074 | finish `runtime/execution.py` | 002, 004, 012, 013, 021, 031, 035 |
| 075 | finish `runtime/lifecycle_events.py` | 014, 020 |
| 076 | finish `record/__init__.py` | 048, 061–075, 078 |
| 077 | finish `runtime/__init__.py` | 035, 048, 069–076 |

After card 075 nothing in `record/` or `runtime/` names `_support`. Card 076 asserts it.

## Import cycles

Traced by hand, module by module, on the imports as the cards leave them. "→" means "imports at module top".

What each part reaches at run time:

- `record/utils.py` reaches only the standard library. The other `record/` modules reach `event`, `encoding`, `exceptions` and each other. One leaves: `read_model` → `runtime.lifecycle_events`. Three projections leave too (`graph` and `narration` → `runtime`, `termination`; `provenance` → `view`), and nothing below imports a projection.
- `runtime/lifecycle_events.py` → `encoding`, `event`.
- The modules the runtime face loads reach `record.locking`, `record.record_reader`, `record.record_writer`, `record.inputs`, `termination`, `trigger`, `event`, `encoding`, `exceptions`, `utils`. None reaches `bus`, `topology` or `record.read_model`.
- `trigger`, `termination`, `view`, `route`, `event` and `producer/__init__.py` reach neither `record` nor `runtime`.

| First import | Order |
| --- | --- |
| `substrate.record` | `blobstore`, `exceptions`, `framing`, `inputs`, `live`, `locking` load; `read_model` → `runtime.lifecycle_events` runs the runtime face. `external_event` finds `locking` and `record_reader` loaded and loads `record_writer`; the other face modules follow. `read_model`, `replay` and `sidecar` finish. |
| `substrate.runtime` | `exceptions`; `external_event` → `record.locking` runs the record face. Its `read_model` loads `lifecycle_events` directly, since `substrate.runtime` is already in `sys.modules`. The record face finishes, then `external_event` and the rest. |
| `substrate.bus` | `bus/bus.py` → `record.sidecar` runs the record face, as in the first row. Nothing it loads imports `bus`. |
| `substrate` | `producer.embedded` → `record.live` runs the record face, as in the first row; then `runtime.execution` → `bus`, `run_start` and `producer_supervisor`, with both faces loaded. |

In a normal process `substrate/__init__.py` runs before any of its packages, so all four share the last row. `tests/kernel/test_typed_topology.py` leaves it out with a stand-in, and card 077 does the same to check the first three rows.

Between the cards: each card takes `_support` imports out of a module and puts homes in. `_support` loads `record.framing`, `record.live`, `record.record_writer`, `record.exceptions`, `runtime.run_result`, `runtime.lifecycle_events` and `runtime.payload_resolution`. None of these gains an import of a module that still names `_support`, so no card closes a cycle.

Traced again on 2026-12-18 for what changed home:

- **`INITIAL_TRIGGER_ID`.** `read_model`, `narration` and `run_start` take it from `runtime.lifecycle_events`, which imports only `encoding`, `event` and `event.kinds`. `read_model` and `narration` imported that module already; `run_start` gains the edge. Until card 065, `read_model` still imports `_support.limits`. That module loads `framing`, `live`, `record_writer`, `lifecycle_events` and `payload_resolution`, and none of them imports `read_model`.
- **`is_reserved`.** `payload_resolution` and `external_event` take it from `event.kinds`, which imports nothing.
- **`read_all`, `fsync_dir`.** `record/utils.py` imports only the standard library.

The table above stands as it was.

Layers: `replay` and the projections sit in layer 3, above the rest of `record/` and `runtime/`. No module under `src/substrate` imports a name from the package `substrate.record` or `substrate.record.projections` itself; `from ..record import locking` names a module. So the two faces add no import chain from a lower layer to a higher one. Cards 068 and 076 assert this.

## Names in the faces

The ground is an `ast` scan of every tracked `.py` file here and in `../substrate-ui`, for names imported from modules of the two packages by code outside them, tests aside.

The scan was run again on 2026-12-18 and each name checked against it.

- `record/`: 38 names. Outside code imports 27, `ReplayError` among them, and calls two more, `acquire_lock` and `release_lock`, through the module `locking`. Four are types the others take or hold: `Always`, `HashMismatch`, `ReplayLevel`, `RunSpan`. Five are the package's other errors. `replay` is left out.
- `record/projections/`: 24 names: 17 imported outside, and seven types those return or whose fields hold them.
- `runtime/`: 34 names, from the modules the form allows. `INITIAL_TRIGGER_ID`, which `record/` reads, is one. `Fingerprint`, `ProducerKindManifest`, `RouteManifest` and `TriggerManifest` are there only as the types `TopologyManifest` holds.
- Left out, with their module paths unchanged: names only the package uses, and names only tests import: `error_sentinel`, `load_name_map`, `is_blob_hex`, and the `BUDGET_EXCEEDED_…` constants.

## Searches run

`RUN` is `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check --config ruff-form.toml src/substrate/record src/substrate/runtime`: four `PLC0415`, all `import fcntl` (`locking.py:29`, `locking.py:55`, `record_writer.py:59`, `record_writer.py:152`), and one `N818`, which card 038 ends.
- `RUN pytest tests/test_structure.py --runxfail -k "record/ or runtime/"`: 19 docstrings cite history, two faces state no names, 10 modules pass.
- The `ast` scan above.
- `git grep -nE "import substrate\.(record|runtime)|from substrate\.(record|runtime) import|from \.+(record|runtime) import" -- '*.py'`, here and in substrate-ui: every import of a module through its package. None names `replay`.
- `grep -nE "monkeypatch.*(record|runtime|bus)"` over `tests`: every patch names the module that reads the name, and still takes effect.
- A probe of eleven lines typed for the purpose: `mypy --strict` accepts `fcntl = None  # type: ignore[assignment]` after `except ImportError`.

Every quoted old block was compared in memory with its source file after the core cards' edits: text and line numbers match. It was run again after the corrections of 2026-12-18, and each `__all__` equals its face's imports. The comparison wrote no file and ran no code of the changed tree.

The tests pass today: 459 in `tests/kernel`, `tests/library`, `tests/topology`, `tests/record`, `tests/test_public_api.py`, `tests/agents/tools/test_inspect_record.py` and `tests/command_line/test_main_module.py`. `tests/conformance` passed in an earlier run, with one opt-in check skipped.

## Points the form now settles

- **`import fcntl` inside functions.** The four go to the module top inside `try`/`except ImportError`, because Windows has no `fcntl` (card 063).
- **`runtime/exceptions.py`** is among the modules the runtime face imports. Card 077 names `RecordNotAtRestError`; `_EventCapExceededError` is private and is left out.
- **`replay`.** A face leaves out a name that one of its own modules bears. The function stays at `substrate.record.replay.replay` and at `substrate.replay` (card 076).
- **`fsync_dir`** and **`read_all`** go to `record/utils.py` (cards 078, 063, 064, 061).
- **`INITIAL_TRIGGER_ID`** is in `runtime/lifecycle_events.py` (cards 065, 067, 072, 077), and **`is_reserved`** in `event/kinds.py` (cards 070, 073).

## Readings

- **History in strings.** Eight error messages cite `§` sections, and the one for replay level 3b names an amendment. Rule 8 covers docstrings, and a changed message is changed behavior, so they stay.
- **`NOTE` comments.** The one in `runtime/__init__.py` goes: the plan gives comment 19 to pass 1 alone. Those in `trigger_firing.py`, `subscription_index.py`, `external_event.py` and `lifecycle_events.py` stay for passes 2, 3 and 6.

- **Rules 11 to 21.** The cards write docstrings, imports, three faces, the guarded `fcntl` import and `record/utils.py`; the bodies they move stay as they are (plan, "The code inside the files"). Read against the rules, these lines needed one change: `_read_all` had two copies (rule 12).
- **A third reading loop.** `_read_bytes_nofollow` in `record/record_reader.py`, lines 41–46, writes the body of `read_all` inside its own. The form names two copies, and pass 1 changes no body, so it stays; rule 12 asks for it in the pass that rewrites the reader.
- **Docstrings.** Each sentence was read against its module on 2026-12-18. Nine changed: `blobstore`, `inputs`, `sidecar`, `locking`, `record_writer`, `live`, `provenance`, `payload_resolution` and `trigger_firing`. `external_event.py` gains one: its old sentence named one of three ways in.

## Left for the closing cards

- Nothing in `record/` or `runtime/` stands in the way of removing `_support/` after card 075.
- `tests/test_structure.py -k "record/ or runtime/"` passes without `--runxfail` once `OPEN_REASON` is empty.
- No per-file ignore is needed for `record/` or `runtime/` beyond the `N818` one for `record/exceptions.py`, which `ruff-form.toml` already has.
- `substrate.record.utils` joins layer 5 and the sources of "core implementations remain closed" in card 458, as the form's "Layers" now says.
- `docs/api.md` and `docs/architecture` describe no file these cards change, beyond the lines `DECK-core.md` lists.

# Deck: events, cards 001–042

Form §1, §2 and §3, and §6 and §7 in the group's files. The code is branch `pass2` at `2ffa17b3`, whose source is that of `67ae74b2`. Every source file and test of the group was read in full. Cards 043–050 are unused.

## Concerns

- One form of an Event: the Struct. The envelope dict goes (§1).
- One form of a Producer's identity inside the library: `ProducerRef` (§1).
- The lifecycle events beside the Event, and their emitters build the Structs (§2).
- `SafeCanonical` carries its own reason (§3).
- The prefix `"substrate."` read from `event/kinds.py` (§6), and no `Any` in a signature (§7), in the group's files.

## Searches

Run in the worktree at `2ffa17b3`. `git grep -E` on this machine does not read `\b`, so `-P` is used where it matters.

### S1. The envelope

`git grep -nE 'from_envelope|build_envelope|append_envelope' -- ':!process'`

```
docs/architecture/topology-and-runtime.md:44:   calls `append_event`; `append_envelope` assigns the next sequence and writes the record.
src/substrate/bus/bus.py:14:from ..event import Event, ProducerRef, build_envelope
src/substrate/bus/bus.py:182:    def append_envelope(
src/substrate/bus/bus.py:190:        envelope = build_envelope(seq, kind, schema, producer, time.time(), payload)
src/substrate/bus/bus.py:203:        envelope = self.append_envelope(kind, schema, env_producer, disk_payload)
src/substrate/bus/bus.py:237:        envelope = self.append_envelope(RUN_FINALISED, schema, None, payload)
src/substrate/event/__init__.py:5:from .event import BlobRef, Event, ProducerRef, Subscription, build_envelope
src/substrate/event/__init__.py:30:    "build_envelope",
src/substrate/event/event.py:34:    def from_envelope(cls, envelope: dict[str, Any]) -> Event:
src/substrate/event/event.py:71:def build_envelope(
src/substrate/record/projections/provenance.py:67:            out.append(Event.from_envelope(envelope))
src/substrate/record/read_model.py:122:            event = Event.from_envelope(env)
src/substrate/runtime/external_event.py:15:from ..event import build_envelope
src/substrate/runtime/external_event.py:148:                    build_envelope(first + offset, frame_kind, schema, None, time.time(), payload)
src/substrate/runtime/run_start.py:115:            event = Event.from_envelope(env)
src/substrate/runtime/run_terminator.py:70:                rt._bus.append_envelope(
src/substrate/runtime/run_terminator.py:86:            bus.append_envelope(
tests/runtime/test_runtime_liveness.py:145:    assert Event.from_envelope(env) == event
```

The same names in substrate-ui (`git grep -nP 'from_envelope'`, outside `process/` and `_deprecated/`):

```
tests/orchestration/session/test_turn_state_advance.py:161:        state = advance(state, Event.from_envelope(env))
tests/orchestration/session/test_turn_state_advance.py:204:        parked = advance(parked, Event.from_envelope(env))
tests/orchestration/session/test_turn_state_advance.py:210:        ci = advance(ci, Event.from_envelope(env))
tests/orchestration/session/test_turn_state_advance.py:219:            state = advance(state, Event.from_envelope(env))
```

### S2. The lifecycle module

`git grep -nE 'lifecycle_events' -- '*.py' '*.toml' '*.md' '*.yml' ':!process'`

```
src/substrate/__init__.py:49
src/substrate/bus/bus.py:26
src/substrate/conformance/run_checks.py:33
src/substrate/examples/spec_references/pipeline.py:24
src/substrate/record/projections/graph.py:25
src/substrate/record/projections/narration.py:28
src/substrate/record/read_model.py:24
src/substrate/runtime/__init__.py:7
src/substrate/runtime/run_finalisation.py:14
src/substrate/runtime/run_manifest.py:13
src/substrate/runtime/run_start.py:27
tests/event/test_vocabulary_parity.py:12
tests/record/test_record_read_model.py:24
tests/record/test_topology_manifest.py:16
tests/record/test_unsupported_frame_version.py:14,15
tests/runtime/test_cancel_producer.py:25
tests/runtime/test_lifecycle_structs.py:10,11
tests/runtime/test_runtime_liveness.py:26
```

The full lines are imports; only paths and line numbers are copied here. `research/` and `scripts/` have none. `git grep -nE 'from (substrate|\.+)\.?runtime import' -- '*.py'` gives one line, `tests/runtime/test_lifecycle_structs.py:10`: nothing takes a lifecycle name from the face of `runtime/`.

### S3. The class `Lifecycle`

`git grep -cP '\bLifecycle\(' -- src`

```
src/substrate/bus/bus.py:3
src/substrate/runtime/execution.py:4
src/substrate/runtime/producer_supervisor.py:10
src/substrate/runtime/run_terminator.py:3
```

### S4. Dict literals of a lifecycle payload

`git grep -nP '"trigger_id":|"route_id":|"predicate_id":|"policy":|\{"producer": ' -- src/substrate/bus src/substrate/runtime`

```
bus/bus.py:261,270
runtime/external_event.py:95
runtime/producer_supervisor.py:61,67,82,107,109,121,147,172
runtime/run_finalisation.py:32,36,84
runtime/run_start.py:66,75
runtime/trigger_firing.py:120,135,146,169,170
```

Found by reading, with keys the search does not name: `bus.py:230–235` (the View failure), `producer_supervisor.py:124,135` (the two budget failures), `run_finalisation.py:44,68` (the finalisation and the kernel error), `payload_resolution.py:88–94` (the invalid event), `external_event.py:86–91` (the next run's opening).

### S5. `InvalidReason`

`git grep -n 'InvalidReason' -- '*.py'` names `conformance/run_checks.py:14,173`, `encoding.py:21,82,120,126,137`, `runtime/lifecycle_events.py:16,122`, `runtime/payload_resolution.py:12,60,63,68,70`, `tests/runtime/test_lifecycle_structs.py:27,137,139,146,152`.

### S6. The schema string

`git grep -n 'LIFECYCLE_SCHEMA_VERSION' -- 'src/*.py'`: written out at `bus.py:236`, `external_event.py:121,124,131,143`, `payload_resolution.py:44,51,99`, `run_terminator.py:72,88`. `read_model.py:91,92` compares the version and stays.

### S7. The prefix

`git grep -nE "[\"'\`]substrate\.[\"'\` ]" -- src`, in the group's files: `graph.py:161`, `narration.py:177,179,223`, `provenance.py:66`, `external_event.py:55`.

### S8. `Any` in signatures

`uv run --locked --extra dev --python 3.12 ruff check --select ANN401 --output-format concise` over the group's files: 30 findings. `bus.py:93,187,200,201`; `encoding.py:27,57,57,63,71,87,87,95,95,116`; `event.py:77`; `framing.py:47`; `narration.py:78,90`; `provenance.py:42`; `read_model.py:86,86`; `execution.py:75,84,217,273`; `external_event.py:101`; `producer_input.py:21`; `producer_supervisor.py:78`; `run_manifest.py:38,38`.

### S9. Tests that build a frame

`git grep -nE 'framing\.frame\(|RecordWriter\(|\.append\(_env' -- 'tests/*.py'` gives `test_attach.py`, `test_damage_inside_a_record.py`, `test_framing.py`, `test_read_last_envelope.py`, `test_read_range.py`, `test_record_integrity.py`, `test_record_writer.py`.

Tests that give `Record.events`, by way of a projection, a frame without `schema`, `producer` or `t`, found by reading every caller of `Record.of`, `narrate`, `narration_summary` and `run_graph`: `tests/record/projections/test_narrate.py` (ten tests), `tests/record/projections/test_graph.py` (five), `tests/record/test_record_integrity.py` (one). In substrate-ui every caller passes frames read from a record.

### S10. `frame` through `testing_support`

`git grep -nE 'frame as frame|import frame' -- src tests research scripts` gives `src/substrate/record/__init__.py:14` and `src/substrate/testing_support/assertions.py:13`.

`git grep -nP '\bframe(_envelope)?\(|import frame|frame as|framing' -- .` over the whole substrate-ui worktree. The Python hits outside `process/` and `_deprecated/`:

```
tests/orchestration/registry/test_boot_scan_restart.py:106,108,109,120
tests/orchestration/registry/test_lazy_turn_index.py:53,75
tests/orchestration/session/test_session_turn_numbering.py:17,72
tests/orchestration/session/test_model_thinking.py:14    prose in a docstring
```

The other hits are prose, logs, record data and TypeScript about other frames. The three tests import `frame` from `substrate.testing_support.assertions` and give it dicts.

### S11. The other removed or changed names, in substrate-ui

`git grep -nP` over the Python, TypeScript, TOML and JSON files outside `process/` and `_deprecated/`, for `from_envelope`, `build_envelope`, `append_envelope`, `Lifecycle(`, `FailureTerminal`, `matched_payload`, `finalisation_payloads`, `kernel_error_terminal`, `stuck_quiescent_terminal`, `kind_by_instance`, `parent_by_instance`, `_producer_task`, `_kernel_error`, `InvalidReason`, `submit_emission`, `resolve_pending`, `enqueue_control_event`, `opening_frames`, `OpeningFrame`, `fold_views`, `run_manifest`, `producer_input`, `RecordWriter`, `cancel_reasons`, `frame_payload`, `SafeCanonical`, `try_canonical`, `to_canonical_builtins`, `canonical_bytes`, `safe_raw`, `offload_payload`: only `from_envelope`, in the four lines of S1. `append_event` there is substrate-ui's own method. `view_at`, `decisions_between` and `live_instances` are called as before and give the same values.

## Every instance and its card

| Instance | Card |
| --- | --- |
| S1 `bus.py:14,190` | 018 |
| S1 `bus.py:182,203,237` | 018, 019; the method goes in 030 |
| S1 `event/__init__.py:5,30`, `event.py:71` | 032 |
| S1 `event.py:34` and its `NOTE` | 037 |
| S1 `provenance.py:67` | 017 |
| S1 `read_model.py:122` | 016 |
| S1 `external_event.py:15,148` | 020 |
| S1 `run_start.py:115` | 026 |
| S1 `run_terminator.py:70,86` | 021 |
| S1 `docs/architecture/topology-and-runtime.md:44` | 034 |
| S1 `test_runtime_liveness.py:145` | 037; its behavior is covered by 036 |
| S1 substrate-ui `test_turn_state_advance.py:161,204,210,219` | 038 |
| S10 substrate-ui `test_lazy_turn_index.py:53,62–75` | 041 |
| S10 substrate-ui `test_session_turn_numbering.py:17,62–72` | 042 |
| S10 substrate-ui `test_boot_scan_restart.py:105–122` | 039 |
| S10 `testing_support/assertions.py:13` | 040 |
| S2 `runtime/lifecycle_events.py`, and `test_vocabulary_parity.py` | 002, 003 |
| S2 `run_checks.py`, `pipeline.py` | 004 |
| S2 `graph.py`, `narration.py` | 008 |
| S2 `read_model.py` | 016 |
| S2 `bus.py` | 019 |
| S2 `run_finalisation.py` | 021 |
| S2 `run_manifest.py` | 025 |
| S2 `run_start.py` | 026 |
| S2 `runtime/__init__.py`, `substrate/__init__.py` | 035 |
| S2 the tests | 005, 006, 007 |
| S3, S4 `bus.py` | 019 (the View failure), 024 (the Routes) |
| S3, S4 `execution.py` | 025, 026, 028 |
| S3, S4 `producer_supervisor.py` | 027 |
| S3, S4 `run_terminator.py`, `run_finalisation.py` | 021 |
| S4 `external_event.py` | 020 |
| S4 `payload_resolution.py` | 019 |
| S4 `run_start.py` | 026 |
| S4 `trigger_firing.py` | 024 |
| S3 the class itself | 030 |
| S5 | 002, 004, 007, 019, 033 |
| S6 | 001, 019, 020, 021 |
| S7 | 008, 017, 020 |
| S8 | 008, 009, 012, 016, 017, 018, 020, 023, 027, 028, 032; `run_manifest.py:38` goes with its file in `context` |
| S9 frames for the writer | 012, 013, 014, 015, 018 |
| S9 partial frames | 010, 011 |

## Every file of the group and its cards

A file is finished by the last card named.

| File | Cards |
| --- | --- |
| `src/substrate/__init__.py` | 035 |
| `bus/bus.py` | 018, 019, 024, 030; then `context` |
| `encoding.py` | 009, 033 |
| `event/__init__.py` | 001, 002, 032 |
| `event/event.py` | 032, 037 |
| `event/kinds.py` | 001 |
| `event/lifecycle.py`, new | 002 |
| `record/framing.py` | 009, 012, 031 |
| `record/projections/graph.py` | 008 |
| `record/projections/narration.py` | 008 |
| `record/projections/provenance.py` | 017 |
| `record/read_model.py` | 016 |
| `record/record_writer.py` | 013, 031 |
| `runtime/__init__.py` | 035 |
| `runtime/execution.py` | 025, 026, 028; then `context` |
| `runtime/external_event.py` | 020 |
| `runtime/lifecycle_events.py` | 003 |
| `runtime/payload_resolution.py` | 019, 030 |
| `runtime/producer_input.py` | 023, 029 |
| `runtime/producer_supervisor.py` | 027 |
| `runtime/run_finalisation.py` | 021 |
| `runtime/run_start.py` | 026 |
| `runtime/run_terminator.py` | 021 |
| `runtime/trigger_firing.py` | 024; then `context` |
| `conformance/run_checks.py` | 004 |
| `examples/spec_references/pipeline.py` | 004 |
| `runtime/run_manifest.py` | 025; then deleted by `context` |
| `testing_support/assertions.py`, not in `CHUNKS.md` | 040 |

| Test | Cards |
| --- | --- |
| `tests/event/test_vocabulary_parity.py` | 003 |
| `tests/record/test_attach.py` | 015 |
| `tests/record/test_damage_inside_a_record.py` | 014 |
| `tests/record/test_framing.py` | 012 |
| `tests/record/test_read_last_envelope.py` | 015 |
| `tests/record/test_read_range.py` | 014 |
| `tests/record/test_record_integrity.py` | 011, 018 |
| `tests/record/test_record_read_model.py` | 005, 036 |
| `tests/record/test_record_writer.py` | 013 |
| `tests/record/test_topology_manifest.py` | 005 |
| `tests/record/test_unsupported_frame_version.py` | 006 |
| `tests/runtime/test_cancel_producer.py` | 006 |
| `tests/runtime/test_lifecycle_structs.py` | 007 |
| `tests/runtime/test_robustness_ingestion.py` | 033 |
| `tests/runtime/test_runtime_liveness.py` | 007, 037 |
| substrate-ui `tests/orchestration/session/test_turn_state_advance.py` | 038 |
| substrate-ui `tests/orchestration/support/record_frames.py`, new | 041 |
| substrate-ui `tests/orchestration/registry/test_lazy_turn_index.py` | 041 |
| substrate-ui `tests/orchestration/session/test_session_turn_numbering.py` | 042 |
| substrate-ui `tests/orchestration/registry/test_boot_scan_restart.py` | 039 |

Three tests and a helper that `CHUNKS.md` does not list: `tests/record/projections/test_narrate.py` (010), `tests/record/projections/test_graph.py` (011), `tests/runtime/test_resume.py` (022), and the new `tests/record/frames.py` (010).

## Order

**001 to 029 by number, then 035, 030, 031, 032, 033, 034, 036, 037, 040; then, in `../substrate-ui`, 038, 041, 042 and 039.** The table is in that order. The last four are committed in the substrate-ui worktree, on its branch `pass2`, after the substrate cards. They may wait until the cards of `context` are built as well. Until they are committed, the three tests that frame a dict fail from card 031, and the turn-state test from card 037.

| Card | What it does | Depends on |
| --- | --- | --- |
| 001 | `lifecycle_schema` in `event/kinds.py` | none |
| 002 | `event/lifecycle.py` | 001 |
| 003 | the old path re-exports it | 002 |
| 004 | conformance and the pipeline example import from it | 003 |
| 005 | two record tests import from it | 003 |
| 006 | the frame-version and cancel tests import from it | 003 |
| 007 | the Struct and liveness tests import from it | 003 |
| 008 | finish `graph.py` and `narration.py` | 003 |
| 009 | `encoding.py` names its types | none |
| 010 | whole frames in the narration tests | none |
| 011 | whole frames in the graph and integrity tests | 010 |
| 012 | `frame` takes an Event | 009 |
| 013 | `RecordWriter.append` takes an Event | 012 |
| 014 | the damage and range tests append Events | 013 |
| 015 | the attach and last-envelope tests frame Events | 012 |
| 016 | `Record.events` decodes with msgspec | 003, 010, 011 |
| 017 | finish `provenance.py` | none |
| 018 | the Bus appends an Event | 011, 013 |
| 019 | `ResolvedEvent`, and one method that writes a frame | 001, 002, 009, 018 |
| 020 | `append_at_rest` builds Events | 013, 019 |
| 021 | a run ends with Structs | 019 |
| 022 | a test for a pause with no condition | 021 |
| 023 | `ProducerInput` | 009 |
| 024 | the control queue holds Structs | 019, 023 |
| 025 | `run_manifest` returns a `RunStarted` | 003, 019 |
| 026 | a run opens with Structs | 003, 010, 011, 019, 023, 025 |
| 027 | the supervisor holds `ProducerRef`s | 019 |
| 028 | the Runtime sends `ExternalEmission`s | 019, 021, 026 |
| 029 | `ProducerInput` is no longer unpacked | 024, 026 |
| 035 | the faces of `runtime/` and the library | 003, 019 |
| 030 | `Lifecycle` and `append_envelope` go | 021, 024–028, 035 |
| 031 | the record takes Events only | 014, 015, 018, 020 |
| 032 | `build_envelope` goes | 018, 020 |
| 033 | `EncodingFailure` | 003, 004, 007, 009, 019 |
| 034 | the architecture page | 002, 030 |
| 036 | the decoding test compares the Producer | 005, 016 |
| 037 | `Event.from_envelope` goes | 007, 016, 017, 026, 032, 036 |
| 040 | `testing_support` does not re-export `frame` | none |
| 038 | substrate-ui's turn-state test decodes with msgspec | 037 |
| 041 | one helper builds the frames substrate-ui's tests write; the lazy-index test uses it | 031, 038, 040 |
| 042 | substrate-ui's turn-numbering test uses it | 041 |
| 039 | substrate-ui's boot-scan test uses it | 041, 042 |

### The parallel changes, and the card that ends each

| What stands for a time | Begins | Ends |
| --- | --- | --- |
| two sets of the lifecycle Structs | 002 | 003 |
| `frame` and `append` take a dict too | 012, 013 | 031 |
| `Lifecycle`, `append_envelope`, a dict in `submit_emission` | 019 | 030 |
| a `ProducerInput` can be unpacked | 023 | 029 |
| `InvalidReason` in `encoding.py` too | 002 | 033 |

## Cross-package

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`: one line of the tree, card 002.
- `docs/architecture/topology-and-runtime.md` (034) and `docs/api.md:504` (017).
- `readers` changes `docs/api.md` at lines 229–233 and 440, and `producer/definition.py`, whose `ProducerShape` the supervisor calls. Card 027 passes the body's result as `AsyncIterable[object]`, which fits the Protocol before and after that change.
- Card 020 makes `resolve_blob_payload`'s result go into `msgspec.convert`, and card 016 into a payload, so the first open point of `DECK-readers.md` can be closed by its one line, `-> object`, once both groups are merged.

- substrate-ui's commit hook runs `scripts/check_names.py` over the source of both repositories and fails when a file declares more abbreviated names than its baseline holds. `ref`, `env` and `obj` are on its list. No card here raises a file's count: card 027 names a Producer `producer`, not `ref`.

## Open points

None. The form as of `bb3f75e3` settles `Event.from_envelope`: it goes (037), and the tests that used it or gave `frame` a dict change (037, 038, 041, 042, 039).

## Where the form did not match the code, and what the cards do

1. **Partial frames.** `msgspec.convert(frame, Event)` raises `ValidationError` for a frame without `schema`, `producer` or `t`; `from_envelope` filled them. No record has such a frame. Sixteen tests in three files wrote them by hand, so cards 010 and 011 make those frames whole. The assertions do not change.
2. **`FailureTerminal.error` had one use**, a write to `Runtime._kernel_error`, which no code reads. `RunFinalised.error` is `str | UnsetType`, which that attribute's type does not admit. The attribute goes (cards 021, 028), by rule 11.
3. **`run_manifest.py` changes its return type** in card 025, not only its import as `CHUNKS.md` says, because `opening_frames` is to take the `RunStarted` it builds.

## Settlements

- The four functions of `run_finalisation.py` are `build_termination_matched`, `build_finalisation`, `build_kernel_error_finalised` and `build_stuck_quiescent_finalised`. Ground: the form has them renamed for what they return; rule 17, functions are verbs.
- The Bus's one writing method is `write_event`. It returns the Event it appended, with the recorded payload, and `append_event` puts the live payload in. Ground: form §2, "appends it to the record and returns it".
- `ResolvedEvent.recorded_event(seq, t)` builds the Event that goes to the record, for the Bus and for `append_at_rest`. Ground: rule 12.
- `resolve_lifecycle` is public in `payload_resolution.py`. Ground: `RunTerminator` and `append_at_rest` write lifecycle events outside the append cycle and need the same form.
- `CanonicalValue` names the type `to_canonical_builtins` returns. Ground: form §7, case 1; technical spec §4.2 lists the values.
- After card 031 `frame` encodes with `canonical_bytes`, which is `rfc8785.dumps(to_canonical_builtins(event))`, and its guards read the fields of the Event's type. Ground: form §1 names that pipeline; rule 12.
- `ProducerSupervisor.producer_by_instance` takes the place of `kind_by_instance` and `parent_by_instance`. Ground: form §1, the supervisor holds a `ProducerRef`; rule 16. No code outside the file reads the two tables.
- The inline-or-blob choice stays written out in `external_event.py` and `producer_input.py`. Ground: the form leaves its three copies to pass 3.

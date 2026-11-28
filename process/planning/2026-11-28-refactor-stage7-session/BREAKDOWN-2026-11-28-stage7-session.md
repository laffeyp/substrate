# Stage 7 (session) — breakdown

2026-11-28. Step 3 of the method, following `REQUIREMENTS-2026-11-28-stage7-session.md`. Each work item is a sprint card at two files and one concept, or a chain where one concept spans more; estimated in points of 1, 2, 3, 5 or 8, with anything above 5 split. The order is the Requirements waves, readers before writers, a real check last. A paired substrate-ui card sits beside each substrate card that changes a name substrate-ui imports. Cards are written one at a time, each before its sprint runs; substrate numbers follow the last kernel card, substrate-ui follows its last.

## Wave A — SessionConfig

Introduce Parameter Object, then Preserve Whole Object one caller at a time. Depends on nothing; starts the epic.

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| A1 | Define the frozen `SessionConfig` Struct (the 32 fields); `session_topology(config)` reads its fields, body otherwise unchanged (expand: it still accepts today's keyword arguments through a thin adapter) | `session/config.py` (new), `session/__init__.py` | 5 | — |
| A2 | `start_build` builds a `SessionConfig` and passes it whole | `runs/build.py` | 2 | A1 |
| A3 | `ci_session_topology` and `runs/review.py` build a `SessionConfig` | `session/ci.py`, `runs/review.py` | 2 | A1 |
| A4 | `_session_started_factory` takes `SessionConfig`; remove the keyword-argument adapter (contract) | `session/__init__.py` | 3 | A2, A3, A-ui |
| A5 | One `SessionConfig` builder in `tests/support/`; the kwargs-restating tests use it (chain if the count forces it) | `tests/support/`, the test files | 3 | A1 |
| A-ui | `substrate_boundary.py` builds `SessionConfig` from today's keyword arguments and keeps `session_topology`'s signature | `substrate-ui/substrate_boundary.py` | 2 | A1 |

## Wave B — the turn as a View

Readers before writers: the reducer View lands and is proved to agree with the predicates before any Trigger moves onto the phase.

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| B1 | Name each remaining inline predicate conjunction as a function, beside the existing `_step_of`/`_turn_index`/`_turn_message`/`_producer_kind_from_ref`/`_answers_reply`/`_turn_open`/`_final_reply` (the two `model-on-tool-result` lambdas on `_step_of`+1 vs `turn_max_steps` among them) | `session/__init__.py` | 3 | — |
| B2 | Define `Phase` (closed enum), `TurnState` (frozen Struct), and the pure `advance(state, event) -> TurnState` | `session/turn.py` (new) | 5 | B1 |
| B3 | Add the reducer View running `advance` beside the seven Views; Characterization test that the View and the predicates agree over committed session records | `session/__init__.py`, `tests/session/test_turn_state_view.py` | 5 | B2 |
| B4…Bk | Substitute Algorithm: move the 20 Triggers onto `phase_is(Phase.X)`, in groups of one phase per card | `session/__init__.py` | 3 each | B3 |

The reducer View is a registered topology View, so its name joins the manifest's `views` list (`runtime.py:626`) and every session record gains it. Two gating cards therefore lead Wave B, before B3 adds the View:

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| B-spec | A spec-amendment card if a spec describes the session surface stage 7 reshapes — the parameter contract or the record's `views` list; stage 7 preserves behaviour, so the added View name is the record change — a new round with the prior preserved | the spec drafts | 2 | — |
| B-vocab | Ratify the reducer View's new manifest name as a typed proposal in `process/signals/proposals.json` with a version bump | `process/signals/`, session vocabulary | 1 | B-spec |

## Wave C — the registry split

Move Field and Extract Class, in place; the file path and the exported name stay until stage 12. Each service is one card; a final facade card keeps the 23 methods `server.py` calls.

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| C1 | Extract the name index (the `by_name`/`create`/`set_name`/`boot_scan`/list/`delete` methods and `_FlockedIndex`) into its own class | `session_registry.py` | 5 | — |
| C2 | Extract the manifest store (the `set_*`/`update_status`/`append_event` methods, `SessionManifest`, `manifest_from_dict`, `scan_record_status`) | `session_registry.py` | 5 | C1 |
| C3 | Extract the turn dispatcher (`turn_sync`, the enqueue/dequeue/index/`interrupt` methods, `TurnHandle`, the worker threads) | `session_registry.py` | 5 | C2 |
| C4 | `SessionRegistry` becomes a facade composing the three services, keeping the methods `server.py` calls | `session_registry.py` | 3 | C1, C2, C3 |
| C-ui | The two private-read tests move onto the new surface | `substrate-ui/tests/test_server_session_queue_cap.py`, `test_session_registry_first_turn_uses_run.py` | 2 | C4 |

## Wave D — the turn definition

Combine Functions into Class, then Substitute Algorithm at the three call sites.

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| D1 | `SessionRecord` with `.turns()` built on today's reader functions (the stage-10 rebase onto `Record` is noted, not done here) | `session/record.py` (new), `session/vocabulary.py` | 5 | — |
| D2 | Move `turn_replies`, `slice_kind_matches` and `turn_pairings` onto `SessionRecord.turns()` (chain, one reader per card) | `session/vocabulary.py`, `session/context_slice.py`, `session/language_lines.py` | 3 | D1 |

## Wave E — integration

The spec-amendment and vocabulary cards lead Wave B (B-spec, B-vocab above); Wave E is the integration check only.

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| E1 | The epic's observation contract in full: the comparator over every session record, which regenerates with the one added View name, the parked-session fixture, `ci_local.sh 3.14` with realmodel, `substrate conformance --no-perf`, substrate-ui build-table 1–7, and the packaged app's harnesses 8–16 (milestone) | a check card, no source | 3 | all |

## Ordering

A before B before C before D, because each leaves the shape the next reads; the SEQUENCE's stage-7 order. Within a wave, the table's `depends on` column fixes the order. The paired substrate-ui card lands with its substrate card, tested in the worktree pair and merged together. Inside Wave B the gating cards lead: B-spec, then B-vocab, then B1–B3, then the Trigger moves — because the reducer View adds a name to the record's `views` list, and the method ratifies that name and amends the spec before the card that records it. Every session record then regenerates with the one added name, and the comparator runs. The integration card is last.

No card exceeds 5 points. The three registry-extraction cards (C1–C3) are each one service and sit at 5 because the methods carry file locks, a worker thread and atomic writes; if a card's own requirements, read from the code when it is written, put it over two files or one concept, it splits into a chain then.

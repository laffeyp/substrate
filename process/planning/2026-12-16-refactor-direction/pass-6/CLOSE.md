# Pass 6: closed

*2026-12-22. Branch `pass6` in substrate (`596a960a` at G1) and in substrate-ui (`ba5dc60e`). Nothing is pushed or merged to `main`.*

## Built

92 cards, covering `pass-6/BUILD-ORDER.md` lines A–H. Unused numbers the decks name remain unused: 025–040, 051–080, 096–130, 138–160, 166–190, 203–220, 229–250, 256–260.

G0: every file on `pass-6/CHUNKS.md` (95 paths) was carded. Cards 050 and 221–228 changed no file and made no empty commit. Cards 092 and 094 made empty commits `7eb3374f` and `ce01fbb5`; that is a recorded G0 departure, not leftover files.

One mend after the last card, not on a card number:

- substrate `596a960a`: committed records no longer write `RunStarted.baseline`; reserved-kind refusal restored on the input door (`refuse_reserved_input` on `Initial`, called from `Topology.refuse_undeclared` and `append_input`); projection classes `BufferView` / `KindBuffer` / `KindCount` / `PerKindLatest` / `StartedCompletedCounts` left `substrate.__all__` (card 199 / `docs/api.md`); threshold and narration tests match the input-producer recorded shape
- substrate-ui `ba5dc60e`: session and daily records no longer write `RunStarted.baseline`

What changed, in terms of the plan:

- The forms deprecated in pass 3 left `src/substrate/`: the `runtime/` package, every `definition.py` beside a part's central module, `producer/embedded.py`, `producer/failure.py`, `topology/builder.py`. Fourteen modules gone. `topology/runtime.py`, `topology/at_rest.py`, `producer/topology_producer.py`, and Predicate the class stay.
- Names that left staying modules: Fragment, `Topology.as_fragment`, `Topology.external`, `Topology.baseline`, `RunStarted.baseline` (the type; a record that holds the field still reads), ExternalEvent, `append_at_rest`, `Runtime.inject_event`, `Runtime.resume(resume_event=)`, the nine error names without `Error`, leftover re-exports of those paths.
- `Topology.run` is the way to run a topology. `Runtime.run` on a Runtime constructed to hold a live first run stays (Sato Parallel Change; three production callers in substrate-ui, no replacement).
- Specs the plan named were amended to that code: technical draft6 §2/§16/§6.2/§6.5/§3.4/§7/§20, kernel v17 decision 5, product draft8 F-PRED-1 / F-PROD-1 / F-COMP-1..3 / F-API-1, design draft2 §6.5, `docs/api.md`.
- Committed example, swebench, fixture, and session records were regenerated so they no longer write `RunStarted.baseline`.

## The checks, run on the finished code (substrate `596a960a`; substrate-ui `ba5dc60e`)

G1 ran twice. The first run failed on seq-0 `baseline` still present in committed records, reserved-kind `RegistrationError` not raised (it had lived on deleted `ExternalEvent.refuse_reserved`), a threshold test still expecting `resume_event=` order, a narration count of `PRODUCER_STARTED`, and five projection classes still in `substrate.__all__`. Those were mended (`596a960a` / `ba5dc60e`). The table is the second run, after that mend, plus the live-model command at the paths pass 5 actually used.

| Check | Exit | Result |
| --- | --- | --- |
| `ruff check .`, `ruff format --check .` | 0 | 656 files formatted |
| `mypy` | 0 | 264 source files |
| `lint-imports` | 0 | contracts kept |
| `scripts/strip_comments.py --check` | 0 | |
| `tests/test_structure.py` | 0 | 1,212 passed |
| `scripts/diff_regenerated_records.py` | 0 | 21 of 21 topologies match |
| `substrate conformance`, the speed check included | 0 | 16 passed, 1 deferred by the spec (A1.1) |
| substrate: `pytest tests research/tests` | 0 | 3,804 passed, 8 skipped (opt-in) |
| substrate-ui: `pytest tests` | 0 | 3,509 passed, 11 skipped (opt-in; the live ones run below) |
| substrate-ui: build, web unit tests, the harness's own tests | 0 | 483 web tests; 22 of the harness, 1 skipped |
| the app's gates in its windows | 1 then 0 | 172 ok, 1 failed: `collapse_follows_bottom` first check 36px above the bottom. Covering re-run of that gate: 1 ok, 0 failed (0px). Later checks in the same failing run had already reached gap ≤24. Pass 5 pattern after a G1a electron flake: the one gate again, not the other 171 |
| the app's gates without a window | 1 | 22 ok, 3 failed: `image_chip_claude`, `reply_code_claude`, `tool_output_claude` — Claude weekly limit |
| `file_service_parity` | 0 | 1 ok |
| live tests (actual paths: `tests/topologies/session/model_drivers/test_harness_driver_profiles.py`, `tests/topologies/session/prompt_assembly/test_length_tone_real_model.py`, `tests/topologies/session/prompt_assembly/test_compaction_real_drivers.py`; `-k "not cursor-agent"`) | 1 | 8 passed, 6 failed, 2 deselected. Claude weekly limit; Codex out of credits. Ollama passed. The RUNBOOK still names `tests/orchestration/...`; those paths do not exist |
| `fetch-python-runtime.sh` | 0 | kernel 2.0.0 at `596a960a`, releasable |
| `electron-builder --mac`, `codesign --verify --deep --strict` | 0 | Developer ID Application: Green Rose Systems, LLC ZVL8XB9XGU |
| packaged smoke, lifecycle | 0 | |
| 35 conversations and flows | 1 | 35 ran; bugs 5: `cli_discovery` Claude weekly limit, Codex credits, cursor-agent not logged in; `cli_version_picker` Claude produced no ModelReply (same limit); `tool_grep` `wrong_tool_called` (model called `list_dir`; RUNBOOK: tool_grep fails now and then) |
| on the visible desktop: `new_window`, `two_installs` | 0 | both passed (`two_installs` screen capture refused; lock and store checks passed) |

Tests collected in substrate: 3,908 collected after pass 5 (3,900 passed, 8 skipped); 3,804 passed, 8 skipped here. Four test modules of old forms went (`tests/topology/test_builder_equivalence.py`, `tests/producer/test_exceptions.py`, `tests/substrate_language_models/test_exceptions.py`, `tests/substrate_tools/test_exceptions.py`); remaining files dropped alias-only cases. mypy 278 source files after pass 5, 264 here: the fourteen old-form modules.

## The plan's gate

No deprecated module path, `ExternalEvent`, `append_at_rest`, `inject_event`, `Topology.external`, `Runtime.resume(resume_event=)`, Fragment, `as_fragment`, or Error-less alias remains in `src/`, `tests/` bodies, `docs/api.md`, or `pyproject.toml`. The empty leftover `src/substrate/runtime/` directory is gone.

`uv run --project . python ../substrate/scripts/compare_offers.py main HEAD scripts/checks/offer_changes.toml --tool-events ../substrate pass1-before-build` from substrate-ui, exit 0: 385 offers before, 0 changes named. No line begins with `LOST` or `CHANGED`. Pass 5's offer gate still holds.

- `Topology.run` is the way to run a topology. Held `Runtime.run` stays. The three production callers are unchanged: `dispatcher.py`, `run_table.py`, `one_shot_runs.py`.
- Specs the plan named describe that code. `docs/api.md` public names match `substrate.__all__` (112).
- `SessionStarted.baseline` remains the session's home. New kernel runs do not write `RunStarted.baseline`; a record that still has the key still reads.

## Beside G1, the searches compare_offers does not read

Live `src/` / `tests/` / current specs the plan named, against T0's gone list. A hit that is not a comment or the plan would have been a fault.

| Kind | Result |
| --- | --- |
| `substrate.runtime`, `*.definition`, `producer.embedded`, `producer.failure`, `topology.builder` | none in `src/`, `tests/`, `docs/api.md`, `pyproject.toml` |
| `ExternalEvent`, `append_at_rest`, `inject_event`, `Topology.external`, `as_fragment`, Fragment, Error-less aliases | none there |
| UI `resume_event=` | `TurnDispatcher.turn_sync(..., resume_event=)`, the app's own kwarg; not `Runtime.resume(resume_event=)`. Call sites: `dispatcher.py` definition, `ending.py`, six tests |
| leftover test filenames | `tests/runtime/test_append_at_rest.py`, `test_inject_event.py`, `test_external_event.py` — bodies call `append_input` / `start_producer` / `runtime.run` |
| design draft2 §3–§4 | still teaches `TopologyBuilder` and `rt.run(topology)` as the API. The plan's amend list named design §6.5 (card 165); §6.5 now names `Topology.resume` / `append_input` |
| product draft8, technical draft6 | `TopologyBuilder` only as what a topology is not, or in the changelog of the drop |
| `docs/specs/*/history/`, `docs/cradle-x-substrate/`, `_deprecated/`, `process/` other than the two FORM files | still name old forms; out of pass-6 scope (T0, CHUNKS.md) |

## Not run

- Any test through `cursor-agent`, until it is logged in.
- The SWE-bench tests in `research/`, which need Docker and do not test the app or the library.
- The gate index's entries of kind `measurement`.
- Claude and Codex live turns on this machine until credits return (Claude weekly limit resets 2026-12-23 11:00 America/Los_Angeles; Codex workspace out of credits).

## Left for later passes

- After pass 6: the annotations come out of both repositories (direction 27).
- design draft2 §3–§4 still describes `TopologyBuilder` as current API.
- Test filenames `test_append_at_rest.py`, `test_inject_event.py`, `test_external_event.py`.
- Conformance check 06 Level 3(b), deferred by spec amendment A1.1.
- Builder worktrees under `worktrees/pass6-build/` (PROCESS E2: remove after merge).
- The unused card numbers the decks name.

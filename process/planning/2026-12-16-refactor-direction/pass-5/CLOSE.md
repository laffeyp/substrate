# Pass 5: closed

*2026-12-21. Branch `pass5` in substrate (`86d787ef` at G1) and in substrate-ui (`f188eacc`). Nothing is pushed or merged to `main`.*

## Built

639 active cards, one commit each or as the recut decks name, covering `pass-5/BUILD-ORDER.md` lines A–S. Six originals were superseded under E5 and not built: 116, 134, 180, 227, 238, 401. Their replacements are 1124–1125, 1126–1127, 1141–1142, 1146–1148, 1152–1154, 1143–1145. Additive 1151 owns the record follower. The unused numbers the decks name remain unused.

Three mends after the last card, not on a card number:

- substrate `86d787ef`: a gate's summary holds no terminal color
- substrate-ui `3eded2ca`: close-suite faults in bundles, the fetch stub, and a blocked append
- substrate-ui `f188eacc`: InterruptRequested is session_input; the window trace holds today's envelope count

What changed, in terms of the plan:

- The packages that are not the library left `substrate`: command line, language-model adapters, tools, testing support, conformance, installation helpers, evaluation.
- `examples/` and the four topologies that stood in the library are `example_topologies/` at the repository root, each a named class, once. `src/substrate/topologies/` and `src/substrate/examples/` are gone.
- The tools import no example topology. The session declares its own tool events and runs tools through `ToolRunner`; it imports no example topology.
- Session input is a Producer (`session_input`). `InterruptRequested` and `SessionEndRequested` come from it. Predicates are Predicates. The session topology is `SessionTopology`. `Topology.baseline` is unused; `SessionStarted.baseline` is the home.
- `daemon/` is `backend/`. `launch/` is `backend/applications/`. Electron is `src/main/`, `src/preload/`, `src/renderer/`. No source file of the app that the 500-line check reads is newly over the limit; the ten files the plan named are split.
- Every ruff code of the standard is on. Tree ignores left for rules 11–21 are the frozen harness fixtures and INP001 on tests, scripts and research, which the form says are not packages.

## The checks, run on the finished code (substrate `86d787ef`; substrate-ui `f188eacc`)

Later commits in substrate change planning documents only.

| Check | Exit | Result |
| --- | --- | --- |
| `ruff check .`, `ruff format --check .` | 0 | 674 files formatted |
| `mypy` | 0 | 278 source files |
| `lint-imports` | 0 | 10 contracts kept |
| `scripts/strip_comments.py --check` | 0 | |
| `tests/test_structure.py` | 0 | 1,271 passed |
| `scripts/diff_regenerated_records.py` | 0 | 21 of 21 topologies match, `coding_flow` among them |
| `substrate conformance`, the speed check included | 0 | 16 passed, 1 deferred by the spec (A1.1); 62,626 appends a second |
| substrate: `pytest tests research/tests` | 0 | 3,900 passed, 8 skipped (opt-in) |
| substrate-ui: `pytest tests` | 0 | 3,509 passed, 11 skipped (opt-in; the live ones run below) |
| substrate-ui: build, web unit tests, the harness's own tests | 0 | mypy 200 files; 483 web tests; 22 of the harness, 1 skipped |
| the app's gates in its windows | 0 | 171 then, after G1a, the two that had failed: `structure_lists_producers` and `window_trace_characterization`, 2 ok |
| the app's gates without a window | 1 | 22 ok, 3 failed: `image_chip_claude`, `reply_code_claude`, `tool_output_claude` — Claude weekly limit |
| `file_service_parity` | 0 | 1 ok |
| live tests (actual paths: `tests/topologies/session/model_drivers/test_harness_driver_profiles.py`, `tests/topologies/session/prompt_assembly/test_length_tone_real_model.py`, `tests/topologies/session/prompt_assembly/test_compaction_real_drivers.py`; `-k "not cursor-agent"`) | 1 | 8 passed, 6 failed, 2 deselected. Claude weekly limit; Codex out of credits. Ollama passed. |
| `fetch-python-runtime.sh` | 0 | kernel 2.0.0 at `86d787ef`, releasable |
| `electron-builder --mac`, `codesign --verify --deep --strict` | 0 | Developer ID Application: Green Rose Systems, LLC ZVL8XB9XGU |
| packaged smoke, lifecycle | 0 | |
| 35 conversations and flows | 1 | 35 ran; bugs 4, all this machine's: `cli_discovery` Claude weekly limit, Codex credits, cursor-agent not logged in; `cli_version_picker` Claude produced no ModelReply (same limit) |
| on the visible desktop: `new_window`, `two_installs` | 0 | both passed |

G1a, first: coding_flow's ruff summary had held terminal color; the guidance-text floor was 12 against 10 folders; the fetch stub had no `headers`; a blocked append slept. Those four were mended, then G1 ran again.

G1a, electron: SESSION_INPUT now emits InterruptRequested, so the structure page names `session_input`, not `outside`. The window-trace fixture was 59 envelopes on a 65-envelope record. Both gates 2 ok after the mend. The other 171 were not run a second time.

Tests collected in substrate: 2,317 after pass 4, 3,908 collected here (3,900 passed, 8 skipped). The packages, the example topologies and their flags, and the structure test of the new tree account for the rest.

Speed: 62,626 appends a second. Pass 4 gave 62,116.

## The plan's gate

`uv run --project . python ../substrate/scripts/compare_offers.py main HEAD scripts/checks/offer_changes.toml --tool-events ../substrate pass1-before-build` from substrate-ui, exit 0:

```
"`scripts/` holds 41 files, one folder per group"
    option scripts/assay_length_drift.py --models: option scripts/archive/assay_length_drift.py --models
    … 26 more options of those five scripts, each to its folder …
363 offers before, 28 changes named by a line above
```

No line begins with `LOST` or `CHANGED`.

- `src/substrate/topologies/`, `src/substrate/examples/` and `examples/` are gone. Every example topology is in `example_topologies/`, once (23 named topologies).
- The session topology imports no `example_topologies`. `src/substrate_tools` imports none. Import-linter: "adapters import no product topology, examples or CLI" KEPT.
- Live substrate-ui source uses no `substrate.models`, `substrate.tools`, `substrate.topologies` or `substrate.examples`. `_deprecated/` and `process/` still hold old copies and are excluded from ruff.
- No empty `__init__.py` in tracked source of either repository. No folder named `launch/`.
- No source file over 500 lines except what the check already names: UI `tests/scripts/test_sync_kernel.py` (542, held in `file_size.json`); generated `signals.gen.ts`; frozen `harness/fixtures/code/`. `check_file_size.py` exits 1 on the sibling `substrate/research/scripts/assay_swebench_confirmatory.py` (517). Cards 876–891 assert that line and that exit: a baseline entry for the sibling goes stale in the app's hook.
- Ruff codes of the standard are on in both repositories. Remaining per-file ignores of those codes: INP001 on tests, scripts and research (the form); PLC0415 on four optional-extra swebench modules and `ollama/connection.py`; ANN401/N818/PLC0415 on frozen harness fixtures.

## Beside G1, the searches compare_offers does not read

Compared `main` of substrate-ui (`ca6087b5`) with `f188eacc`. A difference neither a comment nor the plan names would have been a fault.

| Kind | Before | After | Lost |
| --- | --- | --- | --- |
| query keys the server reads | 24, including `run_id`, `fuzzy`, `exclude_sessions`, `max_wait_ms` | the same 24, some through `_query`, `_is_on`, `_asked` | none |
| body keys | 36 as `body.get` | `bundle` is `body["bundle"]`; `source` is `read_json_body().get("source")`; `old_text`/`new_text` stay | none |
| `SUBSTRATE_*` in product source | 28 names | 28 names | none |
| `config.toml` keys read | `[defaults]` driver/workspace, `[daemon]` server_path, `[session]` turn_queue_cap, `[driver.<name>]` context_tokens | the same | none |
| terminal slash | `/exit /help /model /tools /list /context /inspect /replay /run` | the same 9 | none |
| window slash | 21 names, `/driver` for `/model` | 21 | none |
| menu commands | 13 | 13 | none |
| native channels | signal, signals, pane-link, close-window, open-record, pick-folder | 6 | none |
| `package.json` scripts | 58 | 58 | none |
| record projections | events, run_graph, topology_graph, summary, narrate, narrate_full, io | 7 | none |
| session Enum classes outside `events.py` | 29 | 34 (added AttachmentKind, ContextSource, McpStyle, ModelClass, RecordState) | none |
| manifest keys | 13, 3 files | 35, 9 files; the added keys are the applications' inputs that moved from substrate | none |
| guidance shipped / templates | 8 basenames | 11; added `best_of_n_verified.tmpl.md`, `code_review.tmpl.md`, `research_sweep.tmpl.md` | none |

## Not run

- Any test through `cursor-agent`, until it is logged in.
- The SWE-bench tests in `research/`, which need Docker and do not test the app or the library.
- The gate index's entries of kind `measurement`.
- Claude and Codex live turns on this machine until credits return (Claude weekly limit resets 2026-12-23 11:00 America/Los_Angeles; Codex workspace out of credits).

## Left for later passes

- Pass 6: remove the old forms the plan names (`Runtime.run` as a public entry, `Fragment`, the external-event path, `Topology.baseline`, the embedded inner/outer machinery, the callable-alias `Predicate`).
- Conformance check 06 Level 3(b), deferred by spec amendment A1.1.
- `research/scripts/assay_swebench_confirmatory.py` at 517 wrapped lines, which the app's file-size check cannot hold in its baseline.
- The unused card numbers the decks name.

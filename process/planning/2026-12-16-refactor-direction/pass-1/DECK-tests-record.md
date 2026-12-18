# DECK: tests-record, cards 251–275

Group `tests-record` of pass 1, run 2: 50 files, read at commit `049546fe` on branch `pass1-run2`. 43 files have a card; 7 meet the form. Cards 276–290 are unused. Card 275 runs after cards 313 and 317.

## What the files need

- Imports of `substrate._support` move to the home the form gives each name: 16 files.
- Imports of `substrate.cli._common` move to `substrate.cli.utils`: 2 files.
- The module docstring becomes one plain sentence on one line, with no history: 41 files.
- `tests/support/__init__.py` holds only a header and a docstring, and is removed.
- `tests/support/manifest_field.py` is imported by nothing, and is deleted (rule 11).
- Two modules take the name of what they hold, with their importers: `tests/record/support.py` becomes `record_topologies.py` (rule 7), `tests/support/tool_bytes.py` becomes `tool_schemas.py`.

## Files and cards

| File | Card |
| --- | --- |
| `conftest.py` | 251 |
| `tests/command_line/test_command_line.py` | 252 |
| `tests/command_line/test_damaged_record.py` | 253 |
| `tests/command_line/test_failure_surfacing.py` | 252 |
| `tests/command_line/test_main_module.py` | 253 |
| `tests/command_line/test_python_home.py` | 254 |
| `tests/conformance/test_conformance.py` | 255 |
| `tests/conformance/test_performance.py` | 255 |
| `tests/conftest.py` | meets the form |
| `tests/record/support.py` | 256, then 274 (renamed `record_topologies.py`, with seven importers) |
| `tests/record/test_blob_claim_check.py` | 256 |
| `tests/record/test_blob_path_traversal.py` | 257 |
| `tests/record/test_damage_inside_a_record.py` | 257 |
| `tests/record/test_encoding.py` | 258 |
| `tests/record/test_framing.py` | 258 |
| `tests/record/test_graph.py` | 259 |
| `tests/record/test_inspect.py` | 260 |
| `tests/record/test_narrate.py` | 259 |
| `tests/record/test_read_first_envelope.py` | 261 |
| `tests/record/test_read_last_envelope.py` | 261 |
| `tests/record/test_read_range.py` | 262 |
| `tests/record/test_record_comparator.py` | 260 |
| `tests/record/test_record_integrity.py` | 263 |
| `tests/record/test_record_read_model.py` | 264 |
| `tests/record/test_record_sources_agree.py` | 264 |
| `tests/record/test_record_writer.py` | 262 |
| `tests/record/test_replay.py` | 263 |
| `tests/record/test_runs_on_a_record.py` | 265 |
| `tests/record/test_sidecar.py` | 265 |
| `tests/record/test_topology_manifest.py` | 266 |
| `tests/record/test_unsupported_frame_version.py` | 266 |
| `tests/scripts/test_format_staged.py` | meets the form |
| `tests/scripts/test_run_tool_agent.py` | meets the form |
| `tests/scripts/test_strip_comments.py` | meets the form |
| `tests/scripts/test_wrap_typescript.py` | meets the form |
| `tests/support/__init__.py` | 273 (removed) |
| `tests/support/best_of_n_parts.py` | 267 |
| `tests/support/frozen_model_calls.py` | 268 |
| `tests/support/host_tools.py` | 269 |
| `tests/support/manifest_field.py` | 268 (deleted) |
| `tests/support/model_call_stubs.py` | 267 |
| `tests/support/pause_resume.py` | 270 |
| `tests/support/python_home.py` | 254 |
| `tests/support/shell_exclusions.py` | meets the form |
| `tests/support/tool_argument_suite.py` | 271 |
| `tests/support/tool_bytes.py` | 275 (renamed `tool_schemas.py`, with four importers) |
| `tests/support/tool_loop.py` | 272 |
| `tests/support/trigger_firings.py` | 269 |
| `tests/support/typed_ensemble.py` | 270 |
| `tests/test_public_api.py` | meets the form |

The seven files that meet the form were read in full. Each opens with one whole sentence on one line, cites no history and imports nothing from `_support` or `cli._common`. This exits 0 on them:

```sh
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/conftest.py tests/scripts/test_format_staged.py tests/scripts/test_run_tool_agent.py tests/scripts/test_strip_comments.py tests/scripts/test_wrap_typescript.py tests/support/shell_exclusions.py tests/test_public_api.py
```

## Searches

Run over the 50 files at `049546fe`.

1. `ruff check --config ruff-form.toml --output-format concise`: 11 findings, all `D100`, in `tests/record/support.py`, `test_read_first_envelope.py`, `test_runs_on_a_record.py`, and in `tests/support/` `best_of_n_parts.py`, `host_tools.py`, `model_call_stubs.py`, `pause_resume.py`, `python_home.py`, `tool_argument_suite.py`, `trigger_firings.py`, `typed_ensemble.py`.
2. `grep -nE '_support|cli\._common'`: the import lines quoted in cards 252, 256–266. The other hits are not imports of either module: `substrate.testing_support` and a test name in `test_unsupported_frame_version.py`.
3. An `ast.get_docstring` listing of all 50 files, read by eye for history and for sentences that run over a line. Ruff does not report a sentence that runs over a line; reading found three with no other fault: `test_damaged_record.py`, `test_main_module.py`, `tests/support/tool_loop.py`.
4. `git grep -lE "support(\.| import .*)<module>"` for each module of `tests/support/`: the importers each card's `pytest` line names.
5. `grep -nE` over the 50 files for the 30 error class names in the form's "Errors" section: one import from a module other than `_support`, `ReplayError` from `substrate.record.replay` at `tests/record/test_replay.py` line 21. Card 263 moves it to `substrate.record.exceptions`. Every error class imported from `_support` already goes to its home in cards 257–260, 262–264 and 266.
6. `grep -n "E402"` over the 50 files: four `noqa` comments. Three are in `tests/record/test_inspect.py` (lines 241, 242, 277); card 260 moves those imports to the module top and drops the comments. The fourth, `tests/scripts/test_wrap_typescript.py` line 14, follows a `sys.path` insert, and the form keeps it.
7. `git grep -nE "record[./]support|tool_bytes|manifest_field"` over the repository: the seven importers in card 274, the four in card 275, and no importer of `manifest_field.py`. substrate-ui names none of the three modules.

Every line the cards write was read against rules 11 to 21 of `standards/python-form.md`. They are docstrings, imports and one call; the one fault was the alias `time as _time` in card 260 (rule 17), now `time`.

Tests before any change: `pytest tests/record tests/command_line tests/conformance tests/scripts tests/test_public_api.py` gave 258 passed, 1 skipped (the throughput floor, off without `SUBSTRATE_PERF_GATE`). The 36 test files that name `tests.support` gave 376 passed.

## Prerequisites

| Card | Needs |
| --- | --- |
| 252 | 101 |
| 256 | 019, 028 |
| 257, 259 | 004, 005 |
| 258 | 004, 005, 007, 008 |
| 260, 262 | 004 |
| 261 | 012 |
| 263 | 005, 006, 012, 013, 019 |
| 264 | 004, 012, 019, 028 |
| 265 | 012, 013 |
| 266 | 004, 005, 012, 020 |
| 274 | 256, 259, 260, 264, 266 |
| 275 | 313, 317 |
| 251, 253–255, 267–273 | none |

Each card says what its prerequisite creates.

## Cross-package

- `tests/record/test_damage_inside_a_record.py` line 27 imports `tests.kernel.test_append_at_rest`, and line 28 `tests.support.pause_resume`. The closing card that moves `tests/kernel/` changes line 27.
- `scripts/gen_fixture_records.py` line 17 imports `tests.record.support`; card 274 changes it with the rename. No other card changes that file.
- Card 275 changes four files of `tests/agents/tools/` that cards 313 and 317 finish.
- `process/WORKING_AGREEMENT.md` names `tests/support/tool_bytes.py` at line 110 and `tests/record/support.py` at line 112. The closing card 467 changes both.
- Cards 257, 258 and 262 keep tests that patch `SEGMENT_MAX_BYTES` on `record.record_writer` and `FRAME_MAX_BYTES` on `record.framing`. They hold only while those modules read the constants as their own globals, which is where the form puts them.

## Points for the supervisor

- Card 020 still puts `INITIAL_TRIGGER_ID` in `record/read_model.py`, and so does the paragraph that opens "Imports of `_support` outside the library" in the form. Card 266 needs it in `runtime/lifecycle_events.py`, its home in the form's placement table.

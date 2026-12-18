# Deck: tests-agents (58 files, cards 291–318)

Pass 1, run 2. Written against branch `pass1-run2` at `049546fe`. The group is the 58 files of `tests/agents/` in `CHUNKS.md`. 28 cards finish 56 files; 2 files meet the form. Numbers 319–330 are unused.

## What the pass asks of these files

- Docstrings: each module opens with one plain sentence that says what it does, with no history (form, "Docstrings (rule 8)"; `WRITER.md`).
- `_support/`: each import of it moves to the home the form gives the name (form, "Imports of `_support` outside the library").
- `__init__.py` files outside the library that hold only a header or a docstring go. `tests/agents/` has none.
- Test files stay in place; the `close` cards move the folders.

## Searches

Each ran from the repository root on 2026-12-17.

| Search | Output |
| --- | --- |
| `git ls-files tests/agents` | 58 files, none named `__init__.py` |
| `git grep -nE "substrate\._support\|cli\._common" -- tests/agents` | `models/test_command_line_responder_errors.py:12` (`describe_error`), `tool_loop/test_tool_output_caps.py:6` (`canonical_bytes`) |
| `ruff check` and `ruff format --check` on the 58 files | both clean |
| `ruff check --config ruff-form.toml` on the 58 files | 16 findings: 15 `D100` (no docstring), 1 `D400` (`models/test_respond_seam.py`) |
| `ast.get_docstring` of each file, matched against `HISTORY` of `tests/test_structure.py`, with its line count | 15 have none; 35 match the history pattern; 6 run past one sentence without a match, among them `models/test_metadata_probes.py`, which cites "Card 402", missed by the pattern `card [A-Z]?[0-9]` because of its capital C; 2 hold one plain sentence |
| the same scan for class and function docstrings | none |
| `pytest -q tests/agents` | 477 passed, 3 skipped, exit 0, 461 s, of which 430 s is `test_walkthrough_ensemble_closes_the_loop` against local models; the 3 skips are the live harness runs of `test_stream_parsers.py` |

All 58 files were read in full. The reading found one thing the searches did not: `test_bash_arguments.py`, `test_edit_and_write_arguments.py` and `test_fetch_and_calculator_arguments.py` open with the same text, which names nine tools though each file tests two to four of them. Cards 315 and 317 give each its own sentence.

## Cards

Every card is of kind `finish` and changes two files.

| Card | Files under `tests/agents/` | Change | Prerequisites |
| --- | --- | --- | --- |
| 291 | `models/test_capability_protocols.py`, `models/test_metadata_probes.py` | docstrings | none |
| 292 | `models/test_command_line_and_ollama_responders.py`, `models/test_command_line_responder_errors.py` | docstrings; `describe_error` from `substrate.utils` | 002 |
| 293 | `models/test_command_line_prompt_on_standard_input.py`, `models/test_command_line_responder_cancel.py` | docstrings | none |
| 294 | `models/test_command_line_responder_working_folder.py`, `models/test_system_channel_requests.py` | docstrings | none |
| 295 | `models/test_ensemble.py`, `models/test_rate_limit.py` | docstrings; `ProviderStatusError`, `ProviderRateLimited` from `substrate.models.exceptions` | 171, 173 |
| 296 | `models/test_metering.py`, `models/test_model_request.py` | docstrings | none |
| 297 | `models/test_respond_seam.py`, `models/test_responder_protocol.py` | docstrings | none |
| 298 | `models/test_ollama_connection.py`, `models/test_ollama_request.py` | docstrings; `ProviderStatusError`, `IntrospectionUnavailable` from `substrate.models.exceptions` | 171, 172 |
| 299 | `models/test_ollama_context_tokens.py`, `models/test_ollama_context_truncation_real_model.py` | docstrings; `ContextLengthUnknown` from `substrate.models.exceptions` | 172 |
| 300 | `models/test_ollama_stream.py`, `models/test_ollama_stream_tools.py` | docstrings | none |
| 301 | `models/test_ollama_reasoning_effort.py`, `models/test_stream_parsers_reasoning.py` | docstrings | none |
| 302 | `models/test_stream_parsers.py`, `test_token_count.py` | docstrings; `HarnessStreamError` from `substrate.models.command_line.exceptions` | 175 |
| 303 | `patterns/test_best_of_n.py`, `patterns/test_best_of_n_fragment.py` | docstrings | none |
| 304 | `patterns/test_best_of_n_join.py`, `patterns/test_code_review_join.py` | docstrings | none |
| 305 | `patterns/test_code_review.py`, `patterns/test_code_review_declared.py` | docstrings | none |
| 306 | `patterns/test_code_review_golden_master.py`, `patterns/test_coding_flow_declared.py` | docstrings | none |
| 307 | `patterns/test_coding_flow.py`, `patterns/test_coding_flow_drafter_failure.py` | docstrings | none |
| 308 | `patterns/test_coding_gate_kills_its_group.py`, `patterns/test_coding_gate_python_home.py` | docstrings | none |
| 309 | `tool_loop/test_parse_tool_call.py`, `tool_loop/test_tool_output_caps.py` | docstrings; `canonical_bytes` from `substrate.encoding` | 008 |
| 310 | `tool_loop/test_tool_context.py`, `tool_loop/test_tool_progress.py` | docstrings | none |
| 311 | `tool_loop/test_tool_loop.py`, `tool_loop/test_tool_loop_declared.py` | docstrings | none |
| 312 | `tool_loop/test_tool_runner_write_guard.py`, `tools/test_walking_tools_bounded.py` | docstrings; `ToolCancelled` from `substrate.tools.exceptions` | 113, 115 |
| 313 | `tools/test_argument_decode.py`, `tools/test_read_tool_arguments.py` | docstrings | none |
| 314 | `tools/test_background_commands.py`, `tools/test_background_task_table.py` | docstrings | none |
| 315 | `tools/test_bash_arguments.py`, `tools/test_edit_and_write_arguments.py` | docstrings | none |
| 316 | `tools/test_bash_cut_marker.py`, `tools/test_bash_deadline.py` | docstrings | none |
| 317 | `tools/test_fetch_and_calculator_arguments.py`, `tools/test_tool_schemas.py` | docstrings | none |
| 318 | `tools/test_file_tools.py`, `tools/test_inspect_record.py` | docstrings | none |

Card 002 puts `describe_error` in `utils.py`, 008 creates `encoding.py`, 113 creates `tools/exceptions.py` and 115 finishes `tools/file_tools.py`.

## Files that meet the form

| File | The check that shows it |
| --- | --- |
| `tool_loop/test_model_step_wrap_up.py` | `ruff check --config ruff-form.toml` exits 0; the docstring is one sentence with no history; no `_support` import |
| `tools/test_bash_environment.py` | the same three |

On 2026-12-18 both docstrings were read again for history told in plain words (precursor, the old, used to, next step, former, no longer); neither holds any.

## Cross-package

- No card changes a file outside `tests/agents/`.
- The form of 2026-12-18 renames or moves three things these tests name, and no card here follows yet, because no card that makes the change existed when this was written:
  - `topologies/coding_flow/__init__.py` gives its topology to `coding_flow/topology.py`. `patterns/test_coding_flow.py:208` passes the path `topologies/coding_flow/__init__.py` to `sites_writing_a_repr`; once that file is only a face the test passes without reading the topology, so the path must become `topologies/coding_flow/topology.py`. `patterns/test_coding_flow_drafter_failure.py:16` imports the private `_drafter_body`, and `patterns/test_coding_flow.py:16–20` and `patterns/test_coding_flow_declared.py:13` import `ci_responders`, from the package.
  - `tests/support/tool_bytes.py` becomes `tool_schemas.py`. Four files import `GOLDEN_SCHEMAS` from it: `tools/test_argument_decode.py:20`, `tools/test_fetch_and_calculator_arguments.py:19`, `tools/test_read_tool_arguments.py:27`, `tools/test_tool_schemas.py:17`.
  - `positive_integer`, `as_boolean` and `resolve_path` go to `tools/utils.py`. `tools/test_argument_decode.py:47` and `tools/test_read_tool_arguments.py:39` import them from `tools/tool.py`, which re-exports them until pass 5, so both keep working.
- Five files import an error class the form moves. Cards 295, 298, 299, 302 and 312 change each import to the class's home, as `WRITER.md` asks since `bdc68750`. A `git grep` of every error class in the form over `tests/agents` finds no sixth. Card 171 creates `models/exceptions.py` with `ProviderStatusError` alone. Cards 298 and 299 also wait for 172, which moves `IntrospectionUnavailable` and `ContextLengthUnknown` there, and card 295 also waits for 173, which moves `ProviderRateLimited`; before those cards the new imports fail.
- For the `close` cards that move the folders: six files reach `tests/golden` or `tests/fixtures` by counting parent folders. Four move from `tests/agents/tools/` to `tests/tools/`, one level up, so `parents[2]` must become `parents[1]`: `tools/test_bash_arguments.py:73`, `tools/test_edit_and_write_arguments.py:52`, `tools/test_fetch_and_calculator_arguments.py:60`, `tools/test_read_tool_arguments.py:111`. Two keep their depth and their line: `patterns/test_code_review_declared.py:26` (to `tests/topologies/code_review/`) and `tool_loop/test_tool_loop_declared.py:35` (to `tests/topologies/tool_loop/`).
